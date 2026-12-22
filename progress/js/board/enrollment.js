// 講師のボードの個人の画面 /progress/board/enrollment/?id=<在籍の ID>（仕様/段4b_講師のボード.md §2.2）
// 初めに api.board をその在籍の ID で読む。行が無い（受講者でない人の在籍、無い在籍）か、?id= が数でなければ
// 「ボードの対象ではありません」と出し、ほかに何も読まない（決定B-4）。
// 書き込みは確認を出し、確認に出した値をそのまま送る。書いた後はその在籍を読み直してボールの変化を出す。
// Codex 段4b の指摘の直し：
//  P1-1 送るのが通った後の読み直しだけが失敗したら「記録しました」と出し、読み直すまで書く操作を止める（同じ記録を重ねない）
//  P1-2 確認を出している間は、確認に出した値の欄を止める。描き直しをまたいで、保存していない区画の書きかけを残す（保存した区画の分だけ消す）
//  P2-3 確認には、送る値を全部出す
//  P2-4 対象でなくなったら、氏名・確認・お知らせ・個人の情報をまとめて消す
//  P2-6 DoD は、読んだときの版の番号を送る（変わっていたら断られ、読み直しを求める）
// 段4c：次にやることに「本人が終えた」の印（done_by = 'self'。在籍の持ち主が自分で終えたもの）、受講者が初回通知を確認した日（または未確認）を足した
import { initPage, el, clear, selectAll, latestOnly, handleError, showNotice, confirmBox, whileBusy } from '../common.js';
import { withEnrollment, enrollmentLabel } from '../lib/errors.js';
import { NOTICE_KEY } from '../lib/notice.js';
import {
  OWNER_NAME, BALL_NAME, ENROLLMENT_STATUS_NAME, UNIT_STATUS_NAME, UNSET, codeLabel, stageText, dodText, personUnits, statusMap, unitStatusText,
  parseEnrollmentId,
} from '../lib/board.js';

export const NOT_TARGET = 'ボードの対象ではありません';
const SCORES = [['understanding', '理解', 15], ['implementation', '実装', 25], ['testing', 'テスト', 25], ['debugging', 'デバッグ', 15], ['artifacts', '成果物', 10], ['ai_literacy', 'AI の使い方', 10]];
const FINAL_STAGES = ['minimum', 'basic', 'standard', 'advanced'];
const LIMIT = '2,000文字まで';

const ctx = await initPage(['teacher', 'admin']);
if (ctx) {
  const id = parseEnrollmentId(location.search);
  const title = document.getElementById('title');
  const confirmArea = el('div', { id: 'confirm-area', className: 'confirm-lines' });
  const content = el('div', { id: 'person' });
  ctx.main.append(confirmArea, content);
  const nextLoad = latestOnly();
  const initialTitle = title.textContent;
  let state = null;
  let stale = false;   // 送るのは通ったが、読み直せていない（P1-1）。読み直すまで書く操作を止める
  let pendingDrop = [];   // 送るのは通ったが読み直せなかった区画の書きかけの名前。次に描き直せたときに戻さない（送った値をもう一度送らない）

  // ── 書きかけ（P1-2）。欄に data-keep の名前を付け、描いたときの値を覚えておく。描き直す前に、変えた欄の値を集め、描き直した欄に戻す
  const initial = new WeakMap();
  let drafts = new Map();
  const valueOf = (input) => (input.type === 'checkbox' ? input.checked : input.value);
  const keep = (input, key) => { input.dataset.keep = key; initial.set(input, valueOf(input)); return input; };
  function captureDrafts() {
    const out = new Map();
    for (const input of content.querySelectorAll('[data-keep]')) {
      if (initial.has(input) && valueOf(input) !== initial.get(input)) out.set(input.dataset.keep, valueOf(input));
    }
    return out;
  }
  function restoreDrafts() {
    for (const input of content.querySelectorAll('[data-keep]')) {
      if (!drafts.has(input.dataset.keep)) continue;
      const v = drafts.get(input.dataset.keep);
      if (input.type === 'checkbox') input.checked = v; else input.value = v;
    }
    drafts = new Map();
  }

  const when = (t) => (t ? new Date(t).toLocaleString('ja-JP') : '');
  const button = (text, onClick, props = {}) => {
    const b = el('button', { type: 'button', text, ...props });
    b.addEventListener('click', onClick);
    return b;
  };
  const nameOf = (uid) => {
    const p = state.profiles.get(uid);
    return p ? `${p.display_name ?? ''}（${p.code}）` : '';
  };
  const unitName = (unitId) => {
    const u = state.units.get(unitId);
    return u ? `${u.title}（${u.id}）` : unitId;
  };

  // 送る → 読み直す → お知らせ。拒否は在籍の記号を前に付けて出す（段4a §8.3）。
  // inputs：確認に出した値の欄。確認の間は止め（やめる・別の確認に替わったら戻す）、送るのが通ったらその欄の書きかけを消す（P1-2）
  const lock = (inputs) => {
    const prev = inputs.map((input) => [input, input.readOnly, input.disabled]);
    for (const input of inputs) {
      if (input.tagName === 'SELECT' || input.type === 'checkbox') input.disabled = true; else input.readOnly = true;
    }
    return () => { for (const [input, ro, dis] of prev) { input.readOnly = ro; input.disabled = dis; } };
  };
  const stopWrites = () => {
    content.classList.add('reload-needed');
    for (const c of content.querySelectorAll('button, input, select, textarea')) if (c.id !== 'reload') c.disabled = true;
  };
  const act = (text, rpcName, args, done, inputs = []) => {
    if (stale || !state) return;
    const unlock = lock(inputs);
    const enrollment = { id: state.row.enrollment_id, code: state.row.code };   // 読み直した後の state には頼らない（P2-4）
    confirmBox(confirmArea, text, async () => {
      clear(ctx.notice);
      try {
        const { error } = await ctx.rpc(rpcName, args);
        if (error) throw error;
      } catch (e) {
        await handleError(ctx, e, enrollmentLabel(enrollment));
        return;
      }
      const sent = inputs.map((input) => input.dataset.keep).filter(Boolean);
      try {
        await render(sent);
      } catch {
        if (!ctx.alive()) return;
        stale = true;   // 書く操作を止めるのは確認が閉じた後（送っている間に止めた操作は、閉じるときに戻るため）
        pendingDrop = [...pendingDrop, ...sent];
        showNotice(ctx.notice, { title: withEnrollment(enrollment, `${done}。ただし、最新の状態を読み直せませんでした`),
          message: 'もう一度記録する必要はありません。「読み直す」を押してください', kind: 'warn' });
        return;
      }
      if (!state) return;   // 対象でなくなった（P2-4）。「ボードの対象ではありません」だけを出す
      showNotice(ctx.notice, { title: withEnrollment(enrollment, done) });
    }, () => {
      unlock();
      if (stale) stopWrites();
    });
  };

  async function load() {
    const c = ctx.client;
    // 初めに api.board だけを読む（決定B-4）
    const { data: row, error } = await c.from('board').select('*').eq('enrollment_id', id).maybeSingle();
    if (error) throw error;
    if (!row) return { row: null };
    const inEnr = (q) => q.eq('enrollment_id', id);
    const [ball, units, courses, dodItems, days, reviews, stage, us, usn, checks, checkNotes, steps, evaluations, requests, dodVersions, programs, profiles] = await Promise.all([
      c.from('enrollment_ball').select('*').eq('enrollment_id', id).maybeSingle().then((r) => { if (r.error) throw r.error; return r.data; }),
      selectAll(c, 'units', 'id, course_id, code, title, sort_order, retired'),
      selectAll(c, 'courses', 'id, title, sort_order'),
      selectAll(c, 'dod_items', 'id, unit_id, label, required, sort_order, retired'),
      selectAll(c, 'milestone_days', 'id, program_id, milestone_on, name', (q) => q.eq('program_id', row.program_id)),
      selectAll(c, 'milestone_reviews', '*', inEnr),
      c.from('attainment_stage').select('*').eq('enrollment_id', id).maybeSingle().then((r) => { if (r.error) throw r.error; return r.data; }),
      selectAll(c, 'unit_status', '*', inEnr, 'unit_id'),
      selectAll(c, 'unit_status_notes', '*', inEnr, 'unit_id'),
      selectAll(c, 'dod_checks', '*', inEnr, 'dod_item_id'),
      selectAll(c, 'dod_check_notes', '*', inEnr, 'dod_item_id'),
      selectAll(c, 'next_steps', '*', inEnr),
      selectAll(c, 'evaluations', '*', inEnr, 'enrollment_id'),
      selectAll(c, 'review_requests', '*', inEnr),
      selectAll(c, 'dod_check_versions', '*', inEnr, 'unit_id'),
      selectAll(c, 'programs', 'id, title, kind'),
      selectAll(c, 'profiles', 'id, code, display_name'),
    ]);
    // 段4c：その受講者が初回通知を確認した日
    const acks = await selectAll(c, 'notice_acks', 'profile_id, notice_key, acked_at', (q) => q.eq('profile_id', row.student_id).eq('notice_key', NOTICE_KEY), 'notice_key');
    // 書いた講師（講師だけが読むビュー。決定A）。次にやることの ID で読む
    const authorRows = steps.length
      ? await selectAll(c, 'next_step_authors', '*', (q) => q.in('next_step_id', steps.map((s) => s.id)), 'next_step_id')
      : [];
    return {
      row, ball, stage, days, ack: acks.find((a) => a.profile_id === row.student_id) ?? null, reviews, us, usn, checks, checkNotes, steps, requests, dodVersions, evaluation: evaluations[0] ?? null,
      units: new Map(units.map((u) => [u.id, u])), unitList: units, courses, dodItems,
      authors: new Map(authorRows.map((a) => [a.next_step_id, a.created_by])),
      program: programs.find((p) => p.id === row.program_id) ?? null, profiles: new Map(profiles.map((p) => [p.id, p])), at: new Date(),
    };
  }

  // ── 区画
  function ballSection() {
    const { row, ball } = state;
    const active = row.status === 'active';
    const sec = el('section', { id: 'ball-section' }, el('h2', { text: 'ボールと今の課題' }));
    sec.append(el('p', { id: 'ball', className: ball?.ball_owner ? `ball ball-${ball.ball_owner}` : 'ball' },
      ball?.ball_owner ? [el('span', { className: 'owner', text: OWNER_NAME[ball.ball_owner] }), ' ', BALL_NAME[ball.ball_kind] ?? ball.ball_kind] : 'ボールなし'));
    const unitP = el('p', { id: 'current-unit' }, '今の課題：', row.current_unit_id ? unitName(row.current_unit_id) : 'なし');
    if (row.current_unit_retired) unitP.append(' ', el('span', { className: 'badge', text: '廃止済み' }));
    if (row.current_unit_id && !row.current_unit_retired) unitP.append(`　DoD ${dodText(row)}`);
    sec.append(unitP);
    if (active) {
      const sel = keep(el('select', { id: 'unit-select', 'aria-label': '今の課題を選ぶ' }, el('option', { value: '', text: '選び直す…' }),
        ...personUnits(state.unitList.filter((u) => !u.retired), state.courses, []).map((u) => el('option', { value: u.id, text: `${u.title}（${u.id}）` }))), 'unit-select');
      sec.append(el('div', { className: 'inline' }, sel, button('今の課題にする', () => {
        const unitId = sel.value;   // 確認に出した課題を送る
        if (!unitId) return;
        act(`今の課題を「${unitName(unitId)}」にします。よろしいですか`, 'set_current_unit', { p_enrollment_id: id, p_unit_id: unitId }, `今の課題を ${unitId} にしました`, [sel]);
      }, { id: 'set-unit' })));
    }
    return sec;
  }

  function reviewSection() {
    const active = state.row.status === 'active';
    const sec = el('section', { id: 'reviews' }, el('h2', { text: 'レビュー待ち' }));
    const open = state.requests.filter((r) => !r.reviewed_at && !r.cancelled_at);
    const closed = state.requests.filter((r) => r.reviewed_at || r.cancelled_at);
    const what = (r) => [r.unit_id ? unitName(r.unit_id) : null, r.body].filter(Boolean).join('：');
    if (open.length === 0) sec.append(el('p', { text: '終わっていないレビュー待ちはありません' }));
    for (const r of open) {
      const li = el('div', { className: 'review open', 'data-review': r.id }, el('p', { text: `${what(r)}（${when(r.requested_at)}・${nameOf(r.requested_by)}）` }));
      if (active) {
        const next = keep(el('textarea', { rows: 2, className: 'next-step', 'aria-label': 'レビューの後の次にやること', placeholder: `次にやること（任意。${LIMIT}）` }), `next-step:${r.id}`);
        li.append(next, el('div', { className: 'inline' },
          button('レビューした', () => {
            const text = next.value.trim() === '' ? null : next.value;   // 確認に出した次にやることを送る（空なら null。画面は常に p_next_step を送る）
            act(`「${what(r)}」をレビューしたにします。次にやること：${text ?? 'なし'}。取り消せません。よろしいですか`,
              'mark_reviewed', { p_review_request_id: r.id, p_next_step: text }, 'レビューしたにしました', [next]);
          }, { className: 'mark-reviewed' }),
          button('取り消す', () => act(`「${what(r)}」のレビュー待ちを取り消します。よろしいですか`, 'cancel_review_request', { p_review_request_id: r.id }, 'レビュー待ちを取り消しました'),
            { className: 'cancel-review' })));
      }
      sec.append(li);
    }
    if (closed.length) {
      sec.append(el('details', {}, el('summary', { text: `終わったもの ${closed.length} 件` }), el('ul', { className: 'plain' },
        ...closed.map((r) => el('li', { 'data-review': r.id, text: r.reviewed_at
          ? `${what(r)}：レビューした（${when(r.reviewed_at)}・${nameOf(r.reviewed_by)}）`
          : `${what(r)}：取り消した（${when(r.cancelled_at)}・${nameOf(r.cancelled_by)}）` })))));
    }
    if (active) {
      const unit = keep(el('select', { id: 'review-unit', 'aria-label': 'レビューする課題' }, el('option', { value: '', text: '課題（任意）' }),
        ...state.unitList.filter((u) => !u.retired).map((u) => el('option', { value: u.id, text: `${u.title}（${u.id}）` }))), 'review-unit');
      const body = keep(el('textarea', { id: 'review-body', rows: 2, 'aria-label': 'レビューの中身', placeholder: `何のレビューか（${LIMIT}）` }), 'review-body');
      sec.append(el('h3', { text: 'レビュー待ちを付ける' }), unit, body, button('付ける', () => {
        const unitId = unit.value || null;
        const text = body.value.trim() === '' ? null : body.value;
        act(`レビュー待ちを付けます（課題：${unitId ? unitName(unitId) : 'なし'}、文：${text ?? 'なし'}）。よろしいですか`,
          'add_review_request', { p_enrollment_id: id, p_unit_id: unitId, p_body: text }, 'レビュー待ちを付けました', [unit, body]);
      }, { id: 'add-review' }));
    }
    return sec;
  }

  function stepSection() {
    const active = state.row.status === 'active';
    const sec = el('section', { id: 'next-steps' }, el('h2', { text: '次にやること' }));
    const steps = [...state.steps].sort((a, b) => Number(a.done) - Number(b.done) || (a.created_at < b.created_at ? -1 : a.created_at > b.created_at ? 1 : a.id - b.id));
    if (steps.length === 0) sec.append(el('p', { text: '次にやることはありません' }));
    const ul = el('ul', { className: 'plain' });
    for (const s of steps) {
      const author = state.authors.get(s.id);
      const li = el('li', { 'data-step': s.id, className: s.done ? 'done' : null },
        el('span', { className: 'step-body', text: s.body }), ' ',
        el('span', { className: 'hint', text: `（${when(s.created_at)}${author ? `・${nameOf(author)}` : ''}${s.done ? `・終わった${s.done_at ? ` ${when(s.done_at)}` : ''}` : ''}）` }),
        s.done && s.done_by === 'self' ? el('span', { className: 'badge by-self', text: '本人が終えた' }) : null);   // 段4c
      if (active) {
        li.append(' ', s.done
          ? button('戻す', () => act(`「${s.body}」を終わっていないに戻します。よろしいですか`, 'set_next_step_done', { p_next_step_id: s.id, p_done: false }, '次にやることを戻しました'), { className: 'undo-step' })
          : button('終えた', () => act(`「${s.body}」を終わったにします。よろしいですか`, 'set_next_step_done', { p_next_step_id: s.id, p_done: true }, '次にやることを終わったにしました'), { className: 'done-step' }));
      }
      ul.append(li);
    }
    sec.append(ul);
    if (active) {
      const body = keep(el('textarea', { id: 'step-body', rows: 2, 'aria-label': '次にやること', placeholder: `次にやること（${LIMIT}）` }), 'step-body');
      sec.append(body, button('次にやることを足す', () => {
        const text = body.value;
        act(`次にやることを足します：${text}。よろしいですか`, 'add_next_step', { p_enrollment_id: id, p_body: text }, '次にやることを足しました', [body]);
      }, { id: 'add-step' }));
    }
    return sec;
  }

  function dodSection() {
    const { row } = state;
    const sec = el('section', { id: 'dod' }, el('h2', { text: '今の課題の DoD' }));
    if (!row.current_unit_id || row.current_unit_retired) { sec.append(el('p', { text: '今の課題がありません（廃止済みを含む）' })); return sec; }
    const items = state.dodItems.filter((d) => d.unit_id === row.current_unit_id && !d.retired).sort((a, b) => a.sort_order - b.sort_order);
    if (items.length === 0) { sec.append(el('p', { text: 'この課題に DoD はありません' })); return sec; }
    const checked = new Map(state.checks.map((c) => [c.dod_item_id, c]));
    const notes = new Map(state.checkNotes.map((c) => [c.dod_item_id, c]));
    const boxes = items.map((d) => {
      const box = keep(el('input', { type: 'checkbox', checked: checked.get(d.id)?.checked, disabled: row.status !== 'active', 'data-item': d.id }), `dod-check:${d.id}`);
      const evidence = keep(el('input', { type: 'text', className: 'evidence', 'aria-label': `${d.label} の根拠`, value: notes.get(d.id)?.evidence ?? '', disabled: row.status !== 'active' }), `dod-evidence:${d.id}`);
      sec.append(el('div', { className: 'dod-item' }, el('label', { className: 'check' }, box, ` ${d.label}${d.required ? '' : '（任意）'}`), evidence));
      return { d, box, evidence };
    });
    // 読んだときの版の番号（まだ記録が無ければ null）。送って、変わっていたら断られる（P2-6）
    const version = state.dodVersions.find((v) => v.unit_id === row.current_unit_id)?.version ?? null;
    if (row.status === 'active') {
      sec.append(button('DoD のチェックを記録する', () => {
        const items2 = boxes.map(({ d, box, evidence }) => ({ dod_item_id: d.id, checked: box.checked, evidence: evidence.value.trim() === '' ? null : evidence.value }));
        const n = items2.filter((x) => x.checked).length;
        const lines = boxes.map(({ d }, i) => `・${d.label}：${items2[i].checked ? 'チェック' : 'チェックなし'}（根拠：${items2[i].evidence ?? 'なし'}）`);
        act([`${unitName(row.current_unit_id)} の DoD を記録します（チェック ${n}/${items2.length}）。`, ...lines, 'よろしいですか'].join('\n'), 'save_dod_checks',
          { p_enrollment_id: id, p_unit_id: row.current_unit_id, p_items: items2, p_dod_version: version }, 'DoD のチェックを記録しました',
          boxes.flatMap(({ box, evidence }) => [box, evidence]));
      }, { id: 'save-dod' }));
    }
    return sec;
  }

  function statusSection() {
    const active = state.row.status === 'active';
    const sec = el('section', { id: 'unit-status' }, el('h2', { text: '確認状況' }), el('p', { text: `到達段階：${stageText(state.stage?.provisional_stage ?? null)}` }));
    const map = statusMap(state.us);
    const notes = new Map(state.usn.map((n) => [n.unit_id, n]));
    const tbody = el('tbody');
    for (const u of personUnits(state.unitList, state.courses, state.us)) {
      const tr = el('tr', { 'data-unit': u.id },
        el('td', {}, `${u.title}（${u.id}）`, u.retired ? el('span', { className: 'badge', text: '廃止済み' }) : null),
        el('td', { text: unitStatusText(map, id, u.id) }),
        el('td', { text: notes.get(u.id)?.evidence ?? '' }));
      if (active && !u.retired) {
        const sel = keep(el('select', { 'aria-label': `${u.title} の確認状況` }, ...Object.entries(UNIT_STATUS_NAME).map(([v, t]) => el('option', { value: v, text: t, selected: v === (map.get(id)?.get(u.id) ?? 'unknown') }))), `us-status:${u.id}`);
        const ev = keep(el('input', { type: 'text', 'aria-label': `${u.title} の根拠`, placeholder: '根拠' }), `us-evidence:${u.id}`);
        tr.append(el('td', {}, el('div', { className: 'inline' }, sel, ev, button('記録', () => {
          const st = sel.value;
          const evidence = ev.value.trim() === '' ? null : ev.value;
          act(`${u.title} を「${UNIT_STATUS_NAME[st]}」にします（根拠：${evidence ?? 'なし'}）。よろしいですか`, 'set_unit_status',
            { p_enrollment_id: id, p_unit_id: u.id, p_status: st, p_evidence: evidence }, `${u.title} の確認状況を記録しました`, [sel, ev]);
        }))));
      } else tr.append(el('td'));
      tbody.append(tr);
    }
    sec.append(el('table', {}, el('thead', {}, el('tr', {}, ...['単元', '状況', '根拠', ''].map((t) => el('th', { text: t })))), tbody));
    return sec;
  }

  function milestoneSection() {
    const active = state.row.status === 'active';
    const sec = el('section', { id: 'milestones' }, el('h2', { text: '課題完了のレビュー・節目のレビュー' }));
    const day = new Map(state.days.map((d) => [d.id, d]));
    if (state.reviews.length === 0) sec.append(el('p', { text: '記録はありません' }));
    else {
      sec.append(el('ul', { className: 'plain' }, ...state.reviews.map((r) => el('li', { 'data-milestone-review': r.id, text:
        `${r.milestone_day_id ? `節目 ${day.get(r.milestone_day_id)?.milestone_on ?? ''} ${day.get(r.milestone_day_id)?.name ?? ''}` : `課題 ${unitName(r.unit_id)}`}`
        + `（${when(r.reviewed_at)}・${nameOf(r.reviewed_by)}）分かった：${r.understood ?? ''}／詰まった：${r.blocked ?? ''}／残り：${r.remaining ?? ''}／支え：${r.support ?? ''}` }))));
    }
    if (!active) return sec;
    const target = keep(el('select', { id: 'milestone-target', 'aria-label': '何のレビューか' },
      ...state.days.map((d) => el('option', { value: `day:${d.milestone_on}`, text: `節目 ${d.milestone_on} ${d.name ?? ''}` })),
      ...state.unitList.filter((u) => !u.retired).map((u) => el('option', { value: `unit:${u.id}`, text: `課題 ${u.title}（${u.id}）`, selected: u.id === state.row.current_unit_id }))), 'milestone-target');
    const f = Object.fromEntries(['understood', 'blocked', 'remaining', 'support', 'next_step'].map((k) => [k, keep(el('textarea', { rows: 2, 'data-field': k }), `milestone:${k}`)]));
    const label = { understood: '分かったこと', blocked: '詰まったこと', remaining: '残り', support: '必要な支え', next_step: `次にやること（任意。${LIMIT}）` };
    sec.append(el('h3', { text: 'レビューを記録する' }), target, ...Object.entries(f).map(([k, t]) => el('label', {}, label[k], t)), button('レビューを記録する', () => {
      const [kind, ...rest] = target.value.split(':');
      const v = rest.join(':');
      const val = (k) => (f[k].value.trim() === '' ? null : f[k].value);
      const args = { p_enrollment_id: id, p_milestone_on: kind === 'day' ? v : null, p_unit_id: kind === 'unit' ? v : null,
        p_understood: val('understood'), p_blocked: val('blocked'), p_remaining: val('remaining'), p_support: val('support'), p_next_step: val('next_step') };
      act([`${kind === 'day' ? `節目 ${v}` : `課題 ${unitName(v)}`} のレビューを記録します。`,
        `分かったこと：${args.p_understood ?? 'なし'}`, `詰まったこと：${args.p_blocked ?? 'なし'}`, `残り：${args.p_remaining ?? 'なし'}`,
        `必要な支え：${args.p_support ?? 'なし'}`, `次にやること：${args.p_next_step ?? 'なし'}`, '取り消せません。よろしいですか'].join('\n'),
        'record_milestone_review', args, 'レビューを記録しました', [target, ...Object.values(f)]);
    }, { id: 'save-milestone' }));
    return sec;
  }

  function evaluationSection() {
    const ev = state.evaluation;
    const writable = state.row.status !== 'withdrawn';   // 評価は修了も受け付ける（段3 E-1）
    const sec = el('section', { id: 'evaluation' }, el('h2', { text: '評価' }));
    if (ev) sec.append(el('p', { className: 'hint', text: `最後の記録：${when(ev.evaluated_at)}・${nameOf(ev.evaluated_by)}` }));
    const nums = SCORES.map(([k, t, max]) => [k, keep(el('input', { type: 'number', min: 0, max, step: 1, value: ev?.[k] ?? '', 'aria-label': t, disabled: !writable }), `evaluation:${k}`), t, max]);
    const stageSel = keep(el('select', { 'aria-label': '最終の到達段階', disabled: !writable }, el('option', { value: '', text: '未定' }),
      ...FINAL_STAGES.map((s) => el('option', { value: s, text: s, selected: ev?.final_stage === s }))), 'evaluation:final_stage');
    const rubric = keep(el('input', { type: 'text', 'aria-label': '評価基準の版', value: ev?.rubric_version ?? '', disabled: !writable }), 'evaluation:rubric_version');
    const commit = keep(el('input', { type: 'text', 'aria-label': '判断したコミット', value: ev?.decided_commit ?? '', disabled: !writable }), 'evaluation:decided_commit');
    const gates = keep(el('input', { type: 'checkbox', checked: ev?.gates_passed, disabled: !writable, 'aria-label': '関門を通った' }), 'evaluation:gates_passed');
    const completed = keep(el('input', { type: 'checkbox', checked: ev?.completed, disabled: !writable, 'aria-label': '修了の判断' }), 'evaluation:completed');
    const comment = el('textarea', { rows: 3, 'aria-label': '講評', disabled: !writable });
    comment.value = ev?.comment ?? '';
    keep(comment, 'evaluation:comment');
    sec.append(el('div', { className: 'scores' }, ...nums.map(([, input, t, max]) => el('label', {}, `${t}（0〜${max}）`, input))),
      el('label', {}, '最終の到達段階', stageSel), el('label', {}, '評価基準の版', rubric), el('label', {}, '判断したコミット', commit),
      el('label', { className: 'check' }, gates, ' 関門を通った'), el('label', { className: 'check' }, completed, ' 修了の判断'), el('label', {}, '講評', comment));
    if (writable) {
      sec.append(button('評価を記録する', () => {
        const num = (input) => (input.value === '' ? null : Number(input.value));
        const text = (input) => (input.value.trim() === '' ? null : input.value);
        const args = { p_enrollment_id: id };
        for (const [k, input] of nums) args[`p_${k}`] = num(input);
        Object.assign(args, { p_final_stage: stageSel.value || null, p_rubric_version: text(rubric), p_decided_commit: text(commit),
          p_gates_passed: gates.checked, p_completed: completed.checked, p_comment: text(comment) });
        act([`評価を記録します（${SCORES.map(([k, t]) => `${t} ${args[`p_${k}`] ?? '—'}`).join('・')}、最終 ${args.p_final_stage ?? '未定'}）。`,
          `評価基準の版：${args.p_rubric_version ?? 'なし'}`, `判断したコミット：${args.p_decided_commit ?? 'なし'}`,
          `関門：${args.p_gates_passed ? '通った' : '通っていない'}`, `修了の判断：${args.p_completed ? '修了とする' : '修了としない'}`,
          `講評：${args.p_comment ?? 'なし'}`, 'よろしいですか'].join('\n'),
          'save_evaluation', args, '評価を記録しました', [...nums.map(([, input]) => input), stageSel, rubric, commit, gates, completed, comment]);
      }, { id: 'save-evaluation' }));
    }
    return sec;
  }

  function renderAll() {
    clear(content);
    clear(confirmArea);
    content.classList.remove('reload-needed');
    stale = false;
    const { row } = state;
    const statusText = ENROLLMENT_STATUS_NAME[row.status] ?? row.status;
    title.textContent = `${codeLabel(row)} ${row.display_name ?? ''}`;
    content.append(
      el('p', { id: 'meta' }, `${state.program?.title ?? row.program_id}・${statusText}`, row.profile_active ? null : el('span', { className: 'badge warn', text: '停止中' }),
        `　到達段階：${stageText(row.provisional_stage)}`, el('span', { className: 'hint', text: `（${state.at.toLocaleString('ja-JP')} に読み込み）` })),
      el('p', { id: 'notice-ack' }, `初回通知：${state.ack?.acked_at ? `${new Date(state.ack.acked_at).toLocaleDateString('ja-JP')} に確認` : '未確認'}`),   // 段4c
      el('p', {}, button('読み直す', () => { clear(ctx.notice); refresh(); }, { id: 'reload' })),
      ballSection(), reviewSection(), stepSection(), dodSection(), statusSection(), milestoneSection(), evaluationSection(),
      el('section', { id: 'diagnosis-link' }, el('h2', { text: '診断の結果' }), el('p', {}, el('a', { href: '/progress/teacher/diagnosis/', text: '講師の診断の画面を開く' }))));
    restoreDrafts();
  }

  // drop：送るのが通った区画の書きかけの名前（描き直した後に戻さない）
  async function render(drop = []) {
    const isLatest = nextLoad();
    const kept = captureDrafts();
    for (const k of [...drop, ...pendingDrop]) kept.delete(k);
    const s = await load();
    if (!isLatest() || !ctx.alive()) return;
    if (!s.row) {
      // 対象でなくなった（役割が変わったなど）。氏名・確認・お知らせ・個人の情報をまとめて消す（P2-4）
      state = null;
      drafts = new Map();
      pendingDrop = [];
      stale = false;
      title.textContent = initialTitle;
      clear(confirmArea);
      clear(ctx.notice);
      clear(content);
      content.classList.remove('reload-needed');
      content.append(el('p', { id: 'not-target', className: 'notice notice-warn', text: NOT_TARGET }));
      return;
    }
    state = s;
    drafts = kept;
    pendingDrop = [];
    renderAll();
  }
  const refresh = () => whileBusy(ctx.main, render).catch((e) => handleError(ctx, e));

  if (id === null) {
    content.append(el('p', { id: 'not-target', className: 'notice notice-warn', text: NOT_TARGET }));   // 何も読まない
  } else {
    await refresh();
  }
}
