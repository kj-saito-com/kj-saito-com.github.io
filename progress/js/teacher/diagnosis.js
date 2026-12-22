// 講師の診断 /progress/teacher/diagnosis/（仕様/段3b_診断と提出.md §2・§4.2・§5.4・§6）
// 回を始める・閉じる・開き直す（管理者だけ）、遅れた人への割り当て、提出の進み具合、SQL の実行し直し、判定とひと言、予備、単元を決める、聞き取りのメモ
import { initPage, el, clear, selectAll, latestOnly, handleError, showNotice, confirmBox, whileBusy } from '../common.js';
import { SET_NAME, KIND_NAME, STATUS_NAME, RESULT_NAME, when, body, sortUnits, answersView, rowsTable } from '../diagnosis-common.js';
import { guideline, outcomeOf } from '../lib/guideline.js';
import { judgeRun, expectedColumns } from '../lib/sql-compare.js';
import { isSqlWrite } from '../lib/problems-check.js';
import { classifyError } from '../lib/errors.js';
import { runSql, stopAllSql, ENGINE } from '../sql-runner.js';

const COMMENT_NOTE = '本人に見えます。模範の解答や期待する結果は書かないでください（2,000文字まで）';
const REASON = {
  rows: '行が違います', order: '行の順番が違います', columns: '列の数が違います', too_many: '行が多すぎます（比べていません）', too_large: '結果が大きすぎます（比べていません）', no_rows_returned: '結果の行を返さない SQL です',
  error: 'エラーになりました', timeout: '5秒で終わりませんでした',
};

const ctx = await initPage(['teacher', 'admin']);
if (ctx) {
  ctx.onLeave.push(stopAllSql);
  const programSelect = el('select', { id: 'program' });
  const setSelect = el('select', { id: 'set' }, ...[1, 2].map((n) => el('option', { value: n, text: SET_NAME[n] })));
  const reload = el('button', { type: 'button', id: 'reload', text: '読み直す' });
  const roundArea = el('div', { id: 'round' });
  const confirmArea = el('div', { id: 'confirm-area' });
  const boardArea = el('div', { id: 'board' });
  const personArea = el('div', { id: 'person' });
  ctx.main.append(el('div', { className: 'inline' }, el('label', {}, '研修期', programSelect), el('label', {}, '回', setSelect), reload), roundArea, confirmArea, boardArea, personArea);

  let state = null;      // 読み込んだもの
  let personId = null;   // 見ている在籍
  const typed = new Map();   // まだ記録していない入力（読み直しても残す）
  const nextLoad = latestOnly();

  const rpc = async (name, args) => {
    const { data, error } = await ctx.rpc(name, args);
    if (error) throw error;
    return data;
  };
  // 送る → 読み直す。失敗したら理由を出す（入力は typed に残る）
  const act = async (fn, title) => {
    clear(ctx.notice);
    try {
      const message = await fn();
      await render();
      showNotice(ctx.notice, { title, message: message ?? '' });
    } catch (e) {
      await handleError(ctx, e);
    }
  };
  const ask = (text, fn, title) => confirmBox(confirmArea, text, () => act(fn, title));
  const button = (text, onClick, props = {}) => {
    const b = el('button', { type: 'button', text, ...props });
    b.addEventListener('click', onClick);
    return b;
  };
  // 書きかけを覚える欄
  const memo = (tag, key, saved, props) => {
    const node = el(tag, props);
    node.value = typed.get(key) ?? saved ?? '';
    node.addEventListener('input', () => typed.set(key, node.value));
    return node;
  };

  async function load(programId, setNo) {
    const c = ctx.client;
    const rounds = await selectAll(c, 'diagnosis_rounds', 'id, program_id, set_no, opened_at, closed_at, reopened_at', (q) => q.eq('program_id', programId));
    const ids = rounds.map((r) => r.id);
    const inRounds = (q) => q.in('round_id', ids.length ? ids : [0]);
    const [enrollments, profiles, units, courses, problems, keys, intros, board, unitResults, unitNotes, interviews] = await Promise.all([
      selectAll(c, 'enrollments', 'id, code, status, student_id', (q) => q.eq('program_id', programId)),
      selectAll(c, 'profiles', 'id, code, display_name'),
      selectAll(c, 'units', 'id, course_id, title, sort_order'),
      selectAll(c, 'courses', 'id, title, sort_order'),
      selectAll(c, 'problems', '*'),
      selectAll(c, 'problem_keys', '*', undefined, 'problem_id'),
      selectAll(c, 'problem_intros', '*', (q) => q.order('set_no'), 'unit_id'),
      selectAll(c, 'diagnosis_board', '*', (q) => inRounds(q).order('round_id').order('enrollment_id'), 'problem_id'),
      selectAll(c, 'diagnosis_unit_results', '*', (q) => inRounds(q).order('round_id').order('enrollment_id'), 'unit_id'),
      selectAll(c, 'diagnosis_unit_notes', '*', (q) => inRounds(q).order('round_id').order('enrollment_id'), 'unit_id'),
      selectAll(c, 'interview_notes', '*', (q) => inRounds(q).order('round_id'), 'enrollment_id'),
    ]);
    const round = rounds.find((r) => r.set_no === setNo) ?? null;
    return {
      programId, setNo, round, enrollments: enrollments.sort((a, b) => (a.code ?? '').localeCompare(b.code ?? '')),
      profiles: new Map(profiles.map((p) => [p.id, p])), units: sortUnits(units, courses),
      problems: new Map(problems.map((p) => [p.id, p])), keys: new Map(keys.map((k) => [k.problem_id, k])), intros,
      allRows: board, rows: round ? board.filter((b) => b.round_id === round.id) : [], unitResults, unitNotes, interviews, at: new Date(),
    };
  }

  const label = (enrollmentId) => {
    const e = state.enrollments.find((x) => x.id === enrollmentId);
    return `${e?.code ?? ''} ${state.profiles.get(e?.student_id)?.display_name ?? ''}`.trim();
  };
  const isOpen = () => Boolean(state.round && !state.round.closed_at);
  const needsLook = (r) => r.submission_id !== null && isSqlWrite(r) && r.result_1 !== null && !(r.result_1 === 'match' && r.result_2 === 'match');

  // ── 回
  function renderRound() {
    clear(roundArea);
    const { round, programId, setNo } = state;
    if (!round) {
      const n = state.enrollments.filter((e) => e.status === 'active').length;
      roundArea.append(el('p', { text: `${SET_NAME[setNo]}は、まだ始めていません` }),
        button(`${SET_NAME[setNo]}を始める`, () => ask(`${programId} の${SET_NAME[setNo]}を始めます。進行中の在籍 ${n} 人に問題が見えるようになります。よろしいですか`,
          async () => { await rpc('start_diagnosis_round', { p_program_id: programId, p_set_no: setNo }); }, `${SET_NAME[setNo]}を始めました`), { id: 'start', className: 'primary' }));
      return;
    }
    roundArea.append(el('p', { id: 'round-state', text: isOpen() ? `受け付けています（${when(round.reopened_at ?? round.opened_at)} から）` : `閉じています（${when(round.closed_at)}）` }));
    if (isOpen()) {
      const undecided = new Set(state.rows.filter((r) => !r.unit_status).map((r) => `${r.enrollment_id} ${r.unit_id}`)).size;
      roundArea.append(button('SQL をまとめて実行し直す', () => whileBusy(ctx.main, runAll), { id: 'run-sql' }), ' ',
        button('回を閉じる', () => ask(`${programId} の${SET_NAME[setNo]}を閉じます。決まっていない単元が ${undecided} 件あります（未確認のままになります）。閉じた後は、提出も判定もできません。よろしいですか`,
          async () => `決まらなかった単元：${await rpc('close_diagnosis_round', { p_round_id: round.id })} 件`, `${SET_NAME[setNo]}を閉じました`), { id: 'close' }),
        el('p', { id: 'sql-progress', role: 'status' }));
      const assigned = new Set(state.rows.map((r) => r.enrollment_id));
      const late = state.enrollments.filter((e) => e.status === 'active' && !assigned.has(e.id));
      if (late.length) {
        roundArea.append(el('div', { id: 'late' }, el('h3', { text: '割り当ての無い進行中の在籍' }), el('ul', { className: 'plain' }, ...late.map((e) => el('li', {}, label(e.id), ' ',
          button('割り当てる', () => ask(`${programId} の ${label(e.id)} に${SET_NAME[setNo]}を割り当てます。よろしいですか`,
            async () => { await rpc('assign_diagnosis', { p_round_id: round.id, p_enrollment_id: e.id }); }, `${label(e.id)} に割り当てました`)))))));
      }
    } else if (ctx.profile.role === 'admin') {
      roundArea.append(button('回を開き直す', () => ask(`${programId} の${SET_NAME[setNo]}を開き直します。受講者がまた提出できるようになります。よろしいですか`,
        async () => { await rpc('reopen_diagnosis_round', { p_round_id: round.id }); }, `${SET_NAME[setNo]}を開き直しました`), { id: 'reopen' }));
    }
  }

  // ── SQL の実行し直し（§5.4）。提出1件・データ1つごとに新しい Worker。比べるのは画面の本体。
  //    1件終わるごとに記録する。1件が動かせなくても、ほかは続ける（続けて3件だめなら、PGlite を読めないか回が閉じたとみて止める）
  async function runAll() {
    clear(ctx.notice);
    const { round } = state;
    const progress = document.getElementById('sql-progress');
    const started = performance.now();
    try {
      state = await load(state.programId, state.setNo);   // 最新の提出を読み直してから動かす
      const targets = state.rows.filter((r) => isSqlWrite(r) && r.submission_id !== null && !r.unit_status);
      const results = [];
      const failed = [];
      let skipped = 0;
      let inARow = 0;
      let reason = '';
      for (const [i, r] of targets.entries()) {
        progress.textContent = `実行しています（${i + 1} / ${targets.length}）`;
        const key = state.keys.get(r.problem_id);
        const one = async (setup, expected) => judgeRun(
          await runSql({ mode: 'compare', setup, sql: r.answers[0], check: key.check_sql }), expected, key.ordered, expectedColumns(key));
        try {
          const first = await one(state.problems.get(r.problem_id).setup_sql, key.expected_1);
          const second = await one(key.setup_sql_2, key.expected_2);
          const x = { submission_id: r.submission_id, result_1: first.result, result_2: second.result, detail: { data_1: first.detail, data_2: second.detail }, engine: ENGINE };
          skipped += (await rpc('record_sql_checks', { p_round_id: round.id, p_results: [x] })).length;
          results.push(x);
          inARow = 0;
        } catch (e) {
          const c = classifyError(e);
          if (['session', 'forbidden'].includes(c.kind)) throw e;
          failed.push(`${label(r.enrollment_id)} ${r.code}`);
          reason = e.code ? c.message : e.message;
          inARow += 1;
          if (inARow === 3) break;
        }
      }
      await render();
      const left = targets.length - results.length - failed.length;
      const look = results.filter((x) => !(x.result_1 === 'match' && x.result_2 === 'match')).length;
      showNotice(ctx.notice, {
        title: `SQL ${results.length} 件を実行し直しました（${((performance.now() - started) / 1000).toFixed(1)} 秒）`,
        message: `合ったもの ${results.length - look} 件、講師が見るもの ${look} 件。${skipped ? `実行している間に出し直されたか決まった ${skipped} 件は記録していません。` : ''}`
          + (failed.length ? `実行か記録ができなかったもの ${failed.length} 件（${failed.join('、')}）：${reason}。` : '') + (left ? `続けてできなかったので、残りの ${left} 件は実行していません` : ''),
        kind: failed.length ? 'error' : 'ok',
      });
    } catch (e) {
      progress.textContent = '';
      await handleError(ctx, e);
    }
  }

  // ── 一覧
  const show = (enrollmentId, unitId = null) => {
    personId = enrollmentId;
    renderPerson();
    (unitId ? personArea.querySelector(`[data-unit="${unitId}"]`) : personArea).scrollIntoView();
  };
  function renderBoard() {
    clear(boardArea);
    if (!state.round) return;
    const ids = state.enrollments.map((e) => e.id).filter((id) => state.rows.some((r) => r.enrollment_id === id));
    const units = state.units.filter((u) => state.rows.some((r) => r.unit_id === u.id));
    boardArea.append(el('h2', { text: '提出と判定' }), el('p', { className: 'hint', text: `${when(state.at)} の時点。新しい提出は「読み直す」で出ます` }),
      el('table', { id: 'board-table' },
        el('thead', {}, el('tr', {}, el('th', { text: '受講者' }), ...units.map((u) => el('th', { text: u.title })))),
        el('tbody', {}, ...ids.map((id) => el('tr', { 'data-enrollment': id }, el('td', {}, button(label(id), () => show(id), { className: 'open-person' })),
          ...units.map((u) => {
            const rows = state.rows.filter((r) => r.enrollment_id === id && r.unit_id === u.id);
            if (rows.length === 0) return el('td', { text: '—' });
            const out = rows.map(outcomeOf);
            const judged = out.filter((o) => o === 'not_judged').length;
            return el('td', {}, `提出 ${out.filter((o) => o !== 'not_submitted').length}/${rows.length}`, judged ? el('div', { text: `未判定 ${judged}` }) : null,
              rows.some((r) => r.resubmitted_after_judgement) ? el('div', { className: 'badge warn', text: '出し直しあり' }) : null,
              rows[0].unit_status ? el('div', {}, el('strong', { text: STATUS_NAME[rows[0].unit_status] })) : null);
          }))))));
    const look = state.rows.filter((r) => needsLook(r));
    boardArea.append(el('div', { id: 'sql-look' }, el('h3', { text: `SQL：合わなかったもの（${look.length}）` }),
      el('ul', { className: 'plain' }, ...look.map((r) => el('li', { 'data-problem': r.problem_id }, button(`${label(r.enrollment_id)}　${r.code}`, () => show(r.enrollment_id, r.unit_id)),
        r.verdict ? `　${RESULT_NAME[r.verdict]}` : '　未判定')))));
  }

  // ── 1人分
  function detailView(title, result, detail) {
    if (result === null) return null;
    if (result === 'match') return el('p', { text: `${title}：合っています` });
    const box = el('div', {}, el('p', {}, `${title}：`, el('strong', { text: REASON[detail?.reason] ?? '合っていません' }), detail?.message ? `　${detail.message}（${detail.code}）` : ''));
    if (detail?.actual_columns !== undefined) box.append(el('p', { text: `列の数：結果 ${detail.actual_columns}、期待 ${detail.expected_columns}` }));
    if (detail?.actual_rows !== undefined) box.append(el('p', { text: `行の数：結果 ${detail.actual_rows}、期待 ${detail.expected_rows}` }));
    if (detail?.missing?.length) box.append(el('p', { text: '期待にだけある行（5行まで）' }), rowsTable(null, detail.missing));
    if (detail?.extra?.length) box.append(el('p', { text: '提出の結果にだけある行（5行まで）' }), rowsTable(null, detail.extra));
    if (detail?.actual) box.append(el('p', { text: '提出の結果の初めの行（5行まで）' }), rowsTable(null, detail.actual));
    return box;
  }

  function problemView(r) {
    const p = state.problems.get(r.problem_id);
    const key = state.keys.get(r.problem_id);
    const outcome = outcomeOf(r);
    const box = el('section', { className: 'problem', 'data-problem': r.problem_id },
      el('h4', {}, `${p.code} ${p.title}（${KIND_NAME[p.kind]}）`, p.is_spare ? el('span', { className: 'badge', text: '予備' }) : null, el('span', { className: 'badge outcome', text: RESULT_NAME[outcome] }),
        r.is_auto ? el('span', { className: 'badge', text: '自動' }) : null, r.resubmitted_after_judgement ? el('span', { className: 'badge warn', text: '判定の後に出し直しあり' }) : null),
      el('details', {}, el('summary', { text: '問題' }), ...body(p.body), p.correction ? el('p', { text: `訂正：${p.correction}` }) : null),
      el('details', { className: 'keys' }, el('summary', { text: '模範と判定の基準（受講者には見えません）' }), ...body(key.teacher_notes)));
    if (r.submission_id === null) { box.append(el('p', { text: '答えは出ていません' })); return box; }
    box.append(el('p', { text: `答え（${when(r.submitted_at)}、${r.submission_count}回目）` }), ...answersView(p.answer_parts, r.answers));
    if (r.submission_count > 1) {
      const older = el('details', { className: 'history' }, el('summary', { text: '前の答え' }));
      older.addEventListener('toggle', async () => {
        if (!older.open || older.childElementCount > 1) return;
        try {
          const subs = await selectAll(ctx.client, 'submissions', 'id, answers, submitted_at', (q) => q.eq('round_id', r.round_id).eq('enrollment_id', r.enrollment_id).eq('problem_id', r.problem_id).lt('id', r.submission_id));
          if (older.childElementCount > 1) return;
          for (const s of subs.reverse()) older.append(el('p', { text: when(s.submitted_at) }), ...answersView(p.answer_parts, s.answers));
        } catch (e) { await handleError(ctx, e); }
      });
      box.append(older);
    }
    if (p.kind === 'read') {
      const wrong = r.detail?.wrong_lines ?? [];
      if (wrong.length) box.append(el('p', { text: `違う行：${wrong.join('、')} 行目` }));
      return box;
    }
    if (isSqlWrite(r)) {
      if (r.result_1 === null) box.append(el('p', { text: 'まだ実行し直していません' }));
      else box.append(el('div', { className: 'sql-detail' }, detailView('1つ目のデータ', r.result_1, r.detail?.data_1), detailView('2つ目のデータ', r.result_2, r.detail?.data_2)));
    }
    if (!isOpen()) { if (r.comment) box.append(el('p', { text: `ひと言：${r.comment}` })); return box; }
    const k = `comment ${r.submission_id}`;
    const comment = memo('input', k, r.comment, { type: 'text', className: 'comment', 'aria-label': `${p.code} のひと言` });
    const judge = (verdict) => whileBusy(ctx.main, () => act(async () => {
      await rpc('save_judgement', { p_submission_id: r.submission_id, p_verdict: verdict, p_comment: comment.value.trim() || null });
      typed.delete(k);
      return r.unit_status ? '受講者に見える結果は、単元を決め直すと変わります' : '';
    }, `${label(r.enrollment_id)} の ${p.code} を「${RESULT_NAME[verdict]}」にしました`));
    box.append(el('label', {}, 'ひと言（任意）', comment), el('p', { className: 'hint', text: COMMENT_NOTE }),
      button('可', () => judge('ok'), { className: 'judge-ok' }), ' ', button('不可', () => judge('ng'), { className: 'judge-ng' }));
    return box;
  }

  function unitView(unit, rows) {
    const { round } = state;
    const g = guideline(rows);
    const result = state.unitResults.find((u) => u.round_id === round.id && u.enrollment_id === personId && u.unit_id === unit.id);
    const note = state.unitNotes.find((u) => u.round_id === round.id && u.enrollment_id === personId && u.unit_id === unit.id);
    const intro = state.intros.find((i) => i.unit_id === unit.id && i.set_no === state.setNo);
    const part = (name, t) => (t.total ? `${name} ${t.good}/${t.total}` : null);
    const box = el('section', { className: 'unit', 'data-unit': unit.id }, el('h3', { text: unit.title }),
      intro ? el('details', {}, el('summary', { text: '表とデータ・答え方' }), ...body(intro.body)) : null, ...rows.map(problemView),
      el('p', { className: 'guideline' }, '目安：', el('strong', { text: g.met ? '届いています' : '届いていません' }),
        `（${[part('書く・直すの可', g.write), part('説明するの可', g.explain), part('読むの正', g.read)].filter(Boolean).join('、')}。未提出 ${g.notSubmitted}、未判定 ${g.notJudged}）`),
      result ? el('p', { className: 'decided' }, '決めた結果：', el('strong', { text: STATUS_NAME[result.status] }), `（${when(result.decided_at)}）`) : null);
    if (!isOpen()) { if (note?.note) box.append(el('p', { text: `覚え書き：${note.note}` })); return box; }
    const k = `unit ${round.id} ${personId} ${unit.id}`;
    const noteBox = memo('input', k, note?.note, { type: 'text', className: 'unit-note', 'aria-label': `${unit.title} の覚え書き` });
    const last = rows.reduce((m, r) => (r.submission_id !== null && (m === null || r.submission_id > m) ? r.submission_id : m), null);
    // 見ていた版の番号。ページに分けて読む間に変わったときは小さいほう（古いほう）を渡し、DB に拒否させる
    const version = Math.min(...rows.map((r) => r.unit_version));
    const area = el('div');
    const id = personId;
    const decide = (status) => {
      const text = noteBox.value.trim() || null;
      confirmBox(area, `${label(id)} の「${unit.title}」を「${STATUS_NAME[status]}」に決めます。未提出 ${g.notSubmitted} 件、未判定 ${g.notJudged} 件。決めると結果が本人に見え、この単元は出し直せなくなります。よろしいですか`,
        () => act(async () => {
          await rpc('decide_unit', { p_round_id: round.id, p_enrollment_id: id, p_unit_id: unit.id, p_status: status, p_note: text, p_last_submission_id: last, p_unit_version: version });
          typed.delete(k);
        }, `${label(id)} の「${unit.title}」を「${STATUS_NAME[status]}」に決めました`),
        () => { noteBox.readOnly = false; });
      // 確認の間は覚え書きを書き換えられなくする（送る値と欄の中身を同じに保つ。#48 の1）。
      // 前の確認が閉じたとき（confirmBox の中）に戻されるので、新しい確認を出した後に止める
      noteBox.readOnly = true;
    };
    box.append(el('label', {}, '覚え書き（講師だけが見ます。2,000文字まで）', noteBox),
      el('div', { className: 'inline decide' }, result ? '決め直す：' : 'この単元を決める：', ...Object.keys(STATUS_NAME).map((s) => button(STATUS_NAME[s], () => decide(s), { 'data-status': s }))), area);
    // 予備：この単元の、まだ出していないもの（決めた単元には足せない）
    const used = new Set(state.allRows.filter((r) => r.enrollment_id === id).map((r) => r.problem_id));
    const spares = result ? [] : [...state.problems.values()].filter((p) => p.is_spare && !p.retired && p.unit_id === unit.id && !used.has(p.id));
    if (spares.length) {
      const select = el('select', { 'aria-label': `${unit.title} の予備` }, ...spares.map((p) => el('option', { value: p.id, text: `${p.code} ${p.title}（${KIND_NAME[p.kind]}）` })));
      const spareArea = el('div');
      box.append(el('div', { className: 'inline spare' }, select, button('予備を足す', () => {
        const p = state.problems.get(select.value);
        confirmBox(spareArea, `${label(id)} に予備 ${p.code} を足します。取り消せません。よろしいですか`, () => act(
          async () => { await rpc('add_spare_problem', { p_round_id: round.id, p_enrollment_id: id, p_problem_id: p.id }); }, `${label(id)} に予備 ${p.code} を足しました`));
      })), spareArea);
    }
    return box;
  }

  function renderPerson() {
    clear(personArea);
    const rows = state.rows.filter((r) => r.enrollment_id === personId).sort((a, b) => a.sort_order - b.sort_order);
    if (rows.length === 0) return;
    const ids = state.enrollments.map((e) => e.id).filter((id) => state.rows.some((r) => r.enrollment_id === id));
    const at = ids.indexOf(personId);
    const saved = state.interviews.find((n) => n.round_id === state.round.id && n.enrollment_id === personId);
    const id = personId;
    const k = `interview ${state.round.id} ${id}`;
    const interview = memo('textarea', k, saved?.body, { rows: 4, id: 'interview' });
    personArea.append(el('h2', { text: label(id) }),
      el('div', { className: 'inline' }, at > 0 ? button('前の人', () => show(ids[at - 1])) : null, at < ids.length - 1 ? button('次の人', () => show(ids[at + 1]), { id: 'next-person' }) : null),
      ...state.units.map((u) => [u, rows.filter((r) => r.unit_id === u.id)]).filter(([, r]) => r.length).map(([u, r]) => unitView(u, r)),
      el('section', {}, el('h3', { text: '聞き取りのメモ（講師だけが見ます。判定には使いません。2,000文字まで）' }), interview,
        button('メモを記録する', () => whileBusy(ctx.main, () => act(async () => {
          await rpc('save_interview_note', { p_round_id: state.round.id, p_enrollment_id: id, p_body: interview.value });
          typed.delete(k);
        }, `${label(id)} の聞き取りのメモを記録しました`)), { id: 'save-interview' })));
  }

  async function render() {
    const isLatest = nextLoad();
    if (!programSelect.value) return;
    const s = await load(programSelect.value, Number(setSelect.value));
    if (!isLatest() || !ctx.alive()) return;   // 選び替えた後に返ってきた古い応答、利用者が変わった後の応答
    state = s;
    clear(confirmArea);
    renderRound();
    renderBoard();
    renderPerson();
  }
  const refresh = () => whileBusy(ctx.main, render).catch((e) => handleError(ctx, e));
  reload.addEventListener('click', () => { clear(ctx.notice); refresh(); });
  for (const s of [programSelect, setSelect]) s.addEventListener('change', () => {
    // 前の研修期・回の表示と操作は、読む前に消す（読めなかったときに、選んだものと違う回を操作しないように。Codex の指摘 P2-2）
    personId = null;
    state = null;
    for (const area of [ctx.notice, roundArea, confirmArea, boardArea, personArea]) clear(area);
    refresh();
  });

  try {
    const programs = await selectAll(ctx.client, 'programs', 'id, title, kind, is_current', (q) => q.eq('kind', 'training').order('id', { ascending: false }));
    programSelect.append(...programs.map((p) => el('option', { value: p.id, text: `${p.title}（${p.id}）`, selected: p.is_current })));
    if (programs.length === 0) ctx.main.append(el('p', { text: '研修期がありません' }));
    else await refresh();
  } catch (e) {
    await handleError(ctx, e);
  }
}
