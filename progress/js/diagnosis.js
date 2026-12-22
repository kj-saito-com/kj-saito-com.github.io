// 受講者の診断 /progress/diagnosis/（仕様/段3b_診断と提出.md §5.3・§6）
// 決まり、割り当てられた問題、提出、SQL の実行の欄、出した答えと履歴、決めた単元の結果。
// 正誤・可不可・ひと言は、講師がその単元を決めた後だけ（DB に行ができてから）出る。期待する結果・2つ目のデータはここには来ない
import { initPage, el, clear, selectAll, latestOnly, handleError, showNotice, whileBusy, recheckMe } from './common.js';
import { SET_NAME, KIND_NAME, STATUS_NAME, RESULT_NAME, when, body, sortUnits, answersView, rowsTable } from './diagnosis-common.js';
import { draftKey, readDraft, saveDraft, dropDraft, clearDrafts } from './lib/drafts.js';
import { runSql, stopAllSql, TIMEOUT_MS } from './sql-runner.js';

const LIMIT = { read: 1000, explain: 2000, write: 10000, fix: 10000 };   // DB（submit_answer）と同じ
const MATCH_NOTE = '結果が合っているかは出ません。問題文と見比べてください';

const ctx = await initPage(['student']);
if (ctx) {
  const userId = ctx.profile.id;
  ctx.onLeave.push(stopAllSql);
  const area = el('div', { id: 'diagnosis' });
  const reload = el('button', { type: 'button', id: 'reload', text: '読み直す' });
  ctx.main.append(reload, area);
  const nextLoad = latestOnly();
  // 提出している間は読み直させない（描き直した欄に書き始めた答えが、前の提出の終わりに消えないように。Codex の指摘 P2-1）
  let sendingCount = 0;
  const sendingNow = (n) => {
    sendingCount += n;
    reload.disabled = sendingCount > 0;
  };
  const SUBMISSION = 'id, round_id, problem_id, answers, submitted_at';

  async function load() {
    const c = ctx.client;
    const [assigned, rounds, problems, intros, rules, submissions, unitResults, problemResults, units, courses] = await Promise.all([
      selectAll(c, 'my_diagnosis', 'round_id, set_no, is_open, enrollment_id, problem_id, code, unit_id, kind, sort_order, last_submitted_at, unit_decided', (q) => q.order('round_id'), 'problem_id'),
      selectAll(c, 'diagnosis_rounds', 'id, program_id, set_no, opened_at, closed_at'),
      selectAll(c, 'problems', 'id, unit_id, code, kind, title, body, answer_parts, setup_sql, correction, sort_order'),
      selectAll(c, 'problem_intros', 'unit_id, set_no, body', (q) => q.order('set_no'), 'unit_id'),
      selectAll(c, 'problem_rules', 'course_id, body', undefined, 'course_id'),
      selectAll(c, 'submissions', SUBMISSION),
      selectAll(c, 'diagnosis_unit_results', 'round_id, unit_id, status, decided_at', (q) => q.order('round_id'), 'unit_id'),
      selectAll(c, 'diagnosis_problem_results', 'round_id, problem_id, result, comment', (q) => q.order('round_id'), 'problem_id'),
      selectAll(c, 'units', 'id, course_id, title, sort_order'),
      selectAll(c, 'courses', 'id, title, sort_order'),
    ]);
    return { assigned, rounds, problems, intros, rules, submissions, unitResults, problemResults, units, courses };
  }

  function history(parts, subs) {
    if (subs.length === 0) return null;
    return el('details', { className: 'history' }, el('summary', { text: `出した答えの履歴（${subs.length}回）` }),
      ...[...subs].reverse().map((s) => el('div', {}, el('p', { text: when(s.submitted_at) }), ...answersView(parts, s.answers))));
  }

  // SQL の実行の欄。実行しただけでは何も送らない
  function sqlRunner(problem, getSql) {
    const out = el('div', { className: 'sql-result', role: 'status' });
    const own = problem.kind === 'read' ? el('textarea', { className: 'code', rows: 4, spellcheck: 'false', 'aria-label': '実行する SQL' }) : null;
    const go = el('button', { type: 'button', className: 'run-sql', text: 'SQL を実行する' });
    go.addEventListener('click', async () => {
      const sql = own ? own.value : getSql();
      clear(out);
      if (!sql.trim()) { out.append(el('p', { text: 'SQL が空です' })); return; }
      go.disabled = true;
      out.append(el('p', { text: '実行しています…' }));
      try {
        const r = await runSql({ mode: own ? 'run' : 'answer', setup: problem.setup_sql, sql });
        clear(out);
        if (r.type === 'timeout') out.append(el('p', { className: 'notice notice-error', text: `${TIMEOUT_MS / 1000}秒で終わらなかったので止めました` }));
        else if (r.type === 'too_large') out.append(el('p', { className: 'notice notice-error', text: '結果が大きすぎるので止めました。取り出す行や値を減らしてください' }));
        else if (r.type === 'error') out.append(el('p', { className: 'notice notice-error', text: `エラー：${r.message}${r.code ? `（${r.code}）` : ''}` }));
        else {
          for (const t of r.results) out.append(rowsTable(t.columns, t.rows, t.total));
          for (const t of r.tables) out.append(el('p', { text: `実行した後の ${t.name}` }), rowsTable(t.columns, t.rows, t.total));
          out.append(el('p', { className: 'hint', text: MATCH_NOTE }));
        }
      } catch (e) {
        clear(out);
        out.append(el('p', { className: 'notice notice-error', text: e.message }));
      } finally {
        go.disabled = false;
      }
    });
    return el('div', { className: 'sql-run' },
      el('p', { className: 'hint', text: own ? '確かめたい SQL を書いて実行できます（提出はされません）' : '上の欄の SQL を実行できます（提出はされません）' }), own, go, out);
  }

  // 1問。round が開いていて単元が決まっていなければ、答えの欄を出す
  function problemCard(round, problem, subs, result) {
    const editable = round.is_open && !round.decided;
    const latest = subs.at(-1);
    const card = el('section', { className: 'problem', 'data-problem': problem.id },
      el('h4', { text: `${problem.code} ${problem.title}（${KIND_NAME[problem.kind]}）` }), ...body(problem.body),
      problem.correction ? el('p', { className: 'notice notice-warn correction', text: `訂正：${problem.correction}` }) : null);
    if (!editable) {
      if (result) {
        card.append(el('p', { className: 'result' }, '結果：', el('strong', { text: RESULT_NAME[result.result] })));
        if (result.comment) card.append(el('p', { className: 'comment', text: `講師から：${result.comment}` }));
      }
      card.append(el('p', { text: latest ? `自分の答え（${when(latest.submitted_at)}）` : '答えは出していません' }));
      if (latest) card.append(...answersView(problem.answer_parts, latest.answers));
      card.append(history(problem.answer_parts, subs.slice(0, -1)) ?? '');
      return card;
    }

    const key = draftKey(userId, round.round_id, problem.id);
    const limit = LIMIT[problem.kind];
    const start = readDraft(localStorage, key, problem.answer_parts.length) ?? latest?.answers ?? problem.answer_parts.map(() => '');
    const status = el('p', { className: 'draft-status' });
    const message = el('div', { role: 'status' });
    const boxes = problem.answer_parts.map((name, i) => {
      const box = el('textarea', { className: problem.kind === 'explain' ? '' : 'code', rows: ['write', 'fix'].includes(problem.kind) ? 12 : 4, spellcheck: 'false', 'aria-label': `${problem.code} ${name}` });
      box.value = start[i];
      const count = el('span', { className: 'count' });
      box.addEventListener('input', update);
      return { box, count, name };
    });
    const answers = () => boxes.map((b) => b.box.value);
    const submit = el('button', { type: 'button', className: 'primary submit', text: latest ? '出し直す' : '提出する' });
    // 受け取られたが、出した答えをまだ読み直せていない提出（#48 の2）。読み直すまで「受け取りました」を出し続ける
    let accepted = null;
    function update() {
      let over = false;
      for (const b of boxes) {
        const n = [...b.box.value].length;
        b.count.textContent = `${n} / ${limit} 文字`;
        b.count.classList.toggle('over', n > limit);
        over ||= n > limit;
      }
      submit.disabled = over;
      const last = accepted ?? latest;
      const changed = answers().some((a, i) => a !== (last?.answers[i] ?? ''));
      const saved = saveDraft(localStorage, key, answers(), last?.answers);
      status.textContent = [
        last ? `受け取りました（${when(last.submitted_at)}）` : 'まだ提出していません',
        !changed ? '' : saved ? 'まだ提出していない書きかけがあります（このブラウザにだけ残ります）' : '書きかけをこのブラウザに残せません。早めに提出してください',
      ].filter(Boolean).join('。');
    }
    submit.addEventListener('click', async () => {
      clear(message);
      const sending = answers();
      if (sending.every((a) => !a.trim())) { showNotice(message, { title: '答えが空です', kind: 'error' }); return; }
      await whileBusy(card, async () => {
        try {
          sendingNow(1);
          const { data: at, error } = await ctx.rpc('submit_answer', { p_round_id: round.round_id, p_problem_id: problem.id, p_answers: sending });
          if (error) throw error;
          dropDraft(localStorage, key, sending);   // 出した分は DB から読める（決定2-7）
          // 先に受け取ったことを出す。この後の読み直しだけが失敗しても、提出の失敗に見せない（#48 の2）
          // 状態の文だけを書き換える（update は書きかけを保存し直すので、送っている間に別のタブで書いた書きかけを消してしまう）
          accepted = { answers: sending, submitted_at: at };
          submit.textContent = '出し直す';
          status.textContent = `受け取りました（${when(at)}）`;
          const notReread = () => {
            card.classList.add('reload-needed');
            showNotice(message, { title: `受け取りました（${when(at)}）。ただし、出した答えを読み直せませんでした`, message: '「読み直す」を押してください。出し直す必要はありません' });
          };
          let data;
          try {
            // 履歴が1回に読める行の数を超えても、最新まで読む（Codex の指摘 P2-3）
            data = await selectAll(ctx.client, 'submissions', SUBMISSION, (q) => q.eq('round_id', round.round_id).eq('problem_id', problem.id));
          } catch (e) {
            if (!ctx.alive()) return;
            notReread();
            return;
          }
          if (!ctx.alive()) return;
          // 読み直した履歴に、受け取られた提出が無い（停止された直後の0行など）。まだ出していないカードに置き換えず、
          // 自分のプロフィールを確かめてから、受け取ったことを出したままにする（Codex 段4b の指摘 P2-5）
          if (!data.some((s) => Date.parse(s.submitted_at) === Date.parse(at))) {
            if (await recheckMe(ctx)) notReread();
            return;
          }
          const next = problemCard(round, problem, data, null);
          card.replaceWith(next);
          next.querySelector('.submit').focus();
        } catch (e) {
          await handleError({ ...ctx, notice: message }, e);
        } finally {
          sendingNow(-1);
        }
      });
    });
    card.append(...boxes.map((b) => el('label', {}, el('span', { className: b.name.includes('/') ? 'mono' : '' , text: b.name }), b.box, b.count)));
    if (problem.setup_sql) card.append(sqlRunner(problem, () => boxes[0].box.value));
    card.append(submit, status, message, history(problem.answer_parts, subs) ?? '');
    update();
    return card;
  }

  function roundView(d, round, rows) {
    const problems = new Map(d.problems.map((p) => [p.id, p]));
    const subsOf = (id) => d.submissions.filter((s) => s.round_id === round.id && s.problem_id === id);
    const view = el('section', { className: 'round', 'data-set': round.set_no },
      el('h2', { text: `${SET_NAME[round.set_no]}（${round.closed_at ? '終わりました' : '受け付けています'}）` }));
    for (const unit of sortUnits(d.units, d.courses)) {
      const own = rows.filter((r) => r.unit_id === unit.id && problems.has(r.problem_id)).sort((a, b) => a.sort_order - b.sort_order);
      if (own.length === 0) continue;
      const result = d.unitResults.find((u) => u.round_id === round.id && u.unit_id === unit.id);
      const intro = d.intros.find((i) => i.unit_id === unit.id && i.set_no === round.set_no);
      view.append(el('section', { className: 'unit', 'data-unit': unit.id }, el('h3', { text: unit.title }),
        result ? el('p', { className: 'unit-result' }, '単元の結果：', el('strong', { text: STATUS_NAME[result.status] }), `（${when(result.decided_at)}）`) : null,
        intro ? el('details', { className: 'intro', open: true }, el('summary', { text: '表とデータ・答え方' }), ...body(intro.body)) : null,
        ...own.map((r) => problemCard({ round_id: round.id, is_open: r.is_open, decided: r.unit_decided }, problems.get(r.problem_id), subsOf(r.problem_id),
          d.problemResults.find((x) => x.round_id === round.id && x.problem_id === r.problem_id)))));
    }
    // 決まらないまま閉じた単元：問題文は読めない（番号だけ）。自分の答えは読める
    const closed = rows.filter((r) => !problems.has(r.problem_id));
    if (closed.length) {
      view.append(el('section', { className: 'undecided' }, el('h3', { text: '判定が決まらなかった問題' }),
        ...closed.map((r) => {
          const subs = subsOf(r.problem_id);
          return el('div', {}, el('p', { text: `${r.code}：${subs.length ? '' : '答えは出していません'}` }), history(null, subs));
        })));
    }
    return view;
  }

  async function render() {
    const isLatest = nextLoad();
    const d = await load();
    if (!isLatest() || !ctx.alive()) return;
    clear(area);
    // 決まった単元・閉じた回の書きかけは消す
    clearDrafts(localStorage, userId, new Set(d.assigned.filter((r) => r.is_open && !r.unit_decided).map((r) => draftKey(userId, r.round_id, r.problem_id))));
    const rounds = [...d.rounds].sort((a, b) => Number(Boolean(a.closed_at)) - Number(Boolean(b.closed_at)) || b.id - a.id);
    const shown = rounds.filter((r) => d.assigned.some((a) => a.round_id === r.id));
    if (shown.length === 0) area.append(el('p', { id: 'not-started', text: '診断はまだ始まっていません' }));
    for (const rule of d.rules) {
      area.append(el('details', { className: 'rules', open: shown.length === 0 },
        el('summary', { text: `答え方の決まり（${d.courses.find((c) => c.id === rule.course_id)?.title ?? rule.course_id}）` }), ...body(rule.body)));
    }
    for (const r of shown) area.append(roundView(d, r, d.assigned.filter((a) => a.round_id === r.id)));
  }

  const refresh = () => whileBusy(ctx.main, render).catch((e) => handleError(ctx, e));
  reload.addEventListener('click', () => { clear(ctx.notice); refresh(); });
  await refresh();
}
