// 受講者の画面 /progress/me/?id=<在籍の ID>（仕様/段4c_受講者の画面.md §2・§4）
// 在籍のある人なら誰でも見られる。自分の在籍は api.enrollments を student_id = 自分 で絞って読み、
// その一覧に無い ?id= は「この在籍は表示できません」と出して、その在籍のほかのものを読まない。
// 講師だけのビュー（評価・レビュー・レビュー待ち・根拠・DoD の講師の書き込みなど）は読まない。
// 書き込み（次にやることを終える、初回通知の確認）は確認を出し、確認に出した値をそのまま送る。ctx.rpc を通す
// Codex 段4c の指摘の直し：
//  P2-1 送るのが通った後の読み直しだけが失敗したら「記録しました。ただし…」と出し、読み直すまで書く操作を止める（段4b の個人の画面と同じ形）
//  P2-3 読むたびに自分のプロフィールを読み直し、今の役割で初回通知を出すかを決める（停止・プロフィールが無くなったら「利用できません」）
//  P3-2 自分の在籍でない ?id= のときは、通知の記録も読まない
import { initPage, el, clear, selectAll, latestOnly, handleError, showNotice, confirmBox, whileBusy, loadMe, showUnavailable, ENTRY } from './common.js';
import { withEnrollment, enrollmentLabel as errLabel } from './lib/errors.js';
import { ENROLLMENT_STATUS_NAME, SELFSTUDY } from './lib/board.js';
import {
  NOT_MINE, NO_ENROLLMENT, NO_UNIT, NO_REQUIRED_DOD, STAGE_NOTE, READ_ONLY, pickEnrollment, sortEnrollments, enrollmentLabel,
  myBallText, reviewCountText, dodRows, splitSteps, statusRows, stageRows, stageValue, showsNotice,
} from './lib/me.js';
import { NOTICE_KEY, NOTICE_TITLE, NOTICE_SECTIONS } from './lib/notice.js';

const ctx = await initPage(['student', 'teacher', 'admin']);
if (ctx) {
  const c = ctx.client;
  const me = { id: ctx.profile.id };   // 人の ID は開いたときのまま（人が変われば initPage の見張りが入口に戻す）。役割は読むたびに読み直す（P2-3）
  let stale = false;   // 送るのは通ったが、読み直せていない（P2-1）。読み直すまで書く操作を止める
  const confirmArea = el('div', { id: 'confirm-area', className: 'confirm-lines' });
  const content = el('div', { id: 'me' });
  ctx.main.append(confirmArea, content);
  const nextLoad = latestOnly();
  const when = (t) => (t ? new Date(t).toLocaleString('ja-JP') : '');
  const day = (t) => (t ? new Date(t).toLocaleDateString('ja-JP') : '');
  const button = (text, onClick, props = {}) => {
    const b = el('button', { type: 'button', text, ...props });
    b.addEventListener('click', onClick);
    return b;
  };
  const one = (r) => { if (r.error) throw r.error; return r.data; };

  // 自分の在籍の一覧（研修期の名前・種類・開始日を付ける）
  async function loadEnrollments() {
    const [rows, programs] = await Promise.all([
      selectAll(c, 'enrollments', 'id, student_id, program_id, status, current_unit_id, code, started_on, ended_on', (q) => q.eq('student_id', me.id)),
      selectAll(c, 'programs', 'id, title, kind, starts_on'),
    ]);
    const prog = new Map(programs.map((p) => [p.id, p]));
    return sortEnrollments(rows.filter((r) => r.student_id === me.id).map((r) => ({
      ...r, program_title: prog.get(r.program_id)?.title ?? null, program_kind: prog.get(r.program_id)?.kind ?? null, program_starts_on: prog.get(r.program_id)?.starts_on ?? null,
    })));
  }
  async function loadAck(role) {
    if (!showsNotice(role)) return null;
    const rows = await selectAll(c, 'notice_acks', 'profile_id, notice_key, acked_at', (q) => q.eq('profile_id', me.id).eq('notice_key', NOTICE_KEY), 'notice_key');
    return rows.find((r) => r.profile_id === me.id && r.notice_key === NOTICE_KEY) ?? { acked_at: null };
  }
  // 選んだ在籍の分（自分の在籍と確かめた ID だけで読む）
  async function loadEnrollment(e) {
    const inEnr = (q) => q.eq('enrollment_id', e.id);
    const training = e.program_kind !== SELFSTUDY;
    const [balls, units, courses, dodItems, checks, steps, us, stage] = await Promise.all([
      ctx.rpc('my_ball', {}).then(one),
      selectAll(c, 'units', 'id, course_id, code, title, sort_order, retired'),
      selectAll(c, 'courses', 'id, title, sort_order'),
      e.current_unit_id ? selectAll(c, 'dod_items', 'id, unit_id, label, required, sort_order, retired', (q) => q.eq('unit_id', e.current_unit_id)) : [],
      selectAll(c, 'dod_checks', 'enrollment_id, dod_item_id, checked, checked_at', inEnr, 'dod_item_id'),
      selectAll(c, 'next_steps', 'id, enrollment_id, body, done, created_at, done_at', inEnr),
      selectAll(c, 'unit_status', 'enrollment_id, unit_id, status, decided_at', inEnr, 'unit_id'),
      training ? c.from('attainment_stage').select('enrollment_id, provisional_stage, t1, t2, t3, t4, t5, t6').eq('enrollment_id', e.id).maybeSingle().then(one) : null,
    ]);
    return {
      ball: (balls ?? []).find((b) => b.enrollment_id === e.id) ?? null, units, unitMap: new Map(units.map((u) => [u.id, u])), courses, dodItems, checks, steps, us, stage, training,
    };
  }

  // ── 書く（P2-1）。送る → 読み直す → お知らせ。読み直しだけが失敗したら、記録したことと読み直せなかったことを出し、書く操作を止める
  const stopWrites = () => {
    content.classList.add('reload-needed');
    for (const b of content.querySelectorAll('button')) if (b.id !== 'reload') b.disabled = true;
  };
  const act = (text, rpcName, args, done, enrollment = null) => {
    if (stale) return;
    const label = (m) => (enrollment ? withEnrollment(enrollment, m) : m);
    confirmBox(confirmArea, text, async () => {
      clear(ctx.notice);
      try {
        const { error } = await ctx.rpc(rpcName, args);
        if (error) throw error;
      } catch (e) {
        await handleError(ctx, e, enrollment ? errLabel(enrollment) : '');
        return;
      }
      let shown;
      try {
        shown = await render();
      } catch {
        if (!ctx.alive()) return;
        stale = true;   // 書く操作を止めるのは確認が閉じた後（送っている間に止めた操作は、閉じるときに戻るため）
        showNotice(ctx.notice, { title: label(`${done}。ただし、最新の状態を読み直せませんでした`),
          message: 'もう一度記録する必要はありません。「読み直す」を押してください', kind: 'warn' });
        return;
      }
      if (shown && ctx.alive()) showNotice(ctx.notice, { title: label(done) });
    }, () => { if (stale) stopWrites(); });
  };

  // ── 区画
  function chooser(list, currentId) {
    if (list.length === 0) return null;
    const sel = el('select', { id: 'enrollment-select', 'aria-label': '在籍を選ぶ' },
      ...(currentId === null ? [el('option', { value: '', text: '在籍を選ぶ…', selected: true })] : []),
      ...list.map((e) => el('option', { value: String(e.id), text: enrollmentLabel(e), selected: e.id === currentId })));
    sel.addEventListener('change', () => {
      const target = list.find((x) => String(x.id) === sel.value);   // 一覧にある自分の在籍の ID だけで移る
      if (target) location.assign(`/progress/me/?id=${target.id}`);
    });
    return el('p', { className: 'inline' }, el('label', { for: 'enrollment-select', text: '在籍：' }), sel);
  }

  function noticeBox(ack, top) {
    const box = el('section', { id: top ? 'first-notice' : 'notice-text', className: top ? 'first-notice' : 'notice-text' }, el('h2', { text: NOTICE_TITLE }));
    for (const s of NOTICE_SECTIONS) box.append(el('h3', { text: s.heading }), el('ul', {}, ...s.lines.map((t) => el('li', { text: t }))));
    if (top) {
      box.append(button('確認しました', () => {
        const key = NOTICE_KEY;   // 確認に出した通知の key を送る
        act('初回通知の内容を確認したことを記録します。よろしいですか', 'ack_notice', { p_notice_key: key }, '確認したことを記録しました');   // 文言は P3-5
      }, { id: 'ack-notice', className: 'primary' }));
    } else {
      box.append(el('p', { id: 'acked-at', className: 'hint', text: `${day(ack.acked_at)} に確認しました` }));
    }
    return box;
  }

  function enrollmentSection(e, s) {
    const sec = el('section', { id: 'enrollment' });
    const name = e.program_kind === SELFSTUDY ? '自習' : (e.program_title ?? e.program_id);
    sec.append(el('p', { id: 'meta' }, `${name}${e.program_kind === SELFSTUDY ? '' : `・${e.code ?? ''}`}・${ENROLLMENT_STATUS_NAME[e.status] ?? e.status}`));
    if (READ_ONLY[e.status]) sec.append(el('p', { id: 'read-only', className: 'notice notice-warn', text: READ_ONLY[e.status] }));
    const ballText = myBallText(s.ball);
    if (ballText) sec.append(el('p', { id: 'ball', className: `ball ball-${s.ball.ball_owner}` }, ballText));
    const count = reviewCountText(s.ball);
    if (count) sec.append(el('p', { id: 'review-count', text: count }));
    const u = e.current_unit_id ? s.unitMap.get(e.current_unit_id) : null;
    const unitP = el('p', { id: 'current-unit' }, '今の課題：', e.current_unit_id ? (u ? u.title : e.current_unit_id) : NO_UNIT);
    if (u?.retired) unitP.append(el('span', { className: 'badge', text: '廃止' }));
    sec.append(unitP);
    return sec;
  }

  function dodSection(e, s) {
    const sec = el('section', { id: 'dod' }, el('h2', { text: '今の課題の DoD' }));
    if (!e.current_unit_id) { sec.append(el('p', { text: NO_UNIT })); return sec; }
    const rows = dodRows(s.dodItems, s.checks, e.current_unit_id);
    if (!rows.some((d) => d.required)) sec.append(el('p', { text: NO_REQUIRED_DOD }));
    if (rows.length) {
      sec.append(el('ul', { className: 'plain' }, ...rows.map((d) => el('li', { 'data-item': d.id, className: d.checked ? 'checked' : 'unchecked' },
        `${d.checked ? '☑' : '☐'} ${d.label}`, el('span', { className: 'badge', text: d.required ? '必須' : '任意' }),
        d.checked ? el('span', { className: 'hint', text: `（${day(d.checked_at)} にチェック）` }) : null))));
    }
    return sec;
  }

  function stepSection(e, s) {
    const active = e.status === 'active';
    const sec = el('section', { id: 'next-steps' }, el('h2', { text: '次にやること' }));
    const { open, done } = splitSteps(s.steps);
    if (open.length === 0) sec.append(el('p', { text: '次にやることはありません' }));
    const ul = el('ul', { className: 'plain' });
    for (const st of open) {
      const li = el('li', { 'data-step': st.id }, el('span', { className: 'step-body', text: st.body }), ' ', el('span', { className: 'hint', text: `（${day(st.created_at)}）` }));
      if (active) {
        li.append(' ', button('終えた', () => {
          const stepId = st.id;   // 確認に出した次にやることを送る
          act(`「${st.body}」を終えたにします。取り消せません。よろしいですか`, 'finish_next_step', { p_next_step_id: stepId },
            '次にやることを終えたにしました', { id: e.id, code: e.code });
        }, { className: 'finish-step' }));
      }
      ul.append(li);
    }
    for (const st of done) {
      ul.append(el('li', { 'data-step': st.id, className: 'done' }, el('span', { className: 'step-body', text: st.body }), ' ',
        el('span', { className: 'hint', text: st.done_at ? `（${day(st.done_at)} に終わった）` : '（終わった）' })));
    }
    sec.append(ul);
    return sec;
  }

  function statusSection(e, s) {
    const sec = el('section', { id: 'unit-status' }, el('h2', { text: '確認状況' }));
    const tbody = el('tbody');
    for (const r of statusRows(s.units, s.courses, s.us, e.id)) {
      tbody.append(el('tr', { 'data-unit': r.unit.id },
        el('td', { text: r.course }),
        el('td', {}, r.unit.title, r.unit.retired ? el('span', { className: 'badge', text: '廃止' }) : null),
        el('td', { text: r.status }),
        el('td', { text: day(r.decided_at) })));
    }
    sec.append(el('table', {}, el('thead', {}, el('tr', {}, ...['課程', '単元', '状況', '決めた日'].map((t) => el('th', { text: t })))), tbody));
    return sec;
  }

  function stageSection(s) {
    const sec = el('section', { id: 'attainment' }, el('h2', { text: '到達段階' }),
      el('p', { id: 'stage' }, `到達段階：${stageValue(s.stage)}`), el('p', { id: 'stage-note', className: 'hint', text: STAGE_NOTE }));
    sec.append(el('ul', { className: 'plain inline-list' }, ...stageRows(s.stage).map((t) => el('li', { text: `${t.task}：${t.done ? '済み' : '未'}` }))));
    return sec;
  }

  // 失敗したら例外（呼ぶ側で分ける。P2-1）
  async function render() {
    const isLatest = nextLoad();
    const [{ session, profile }, list] = await Promise.all([loadMe(c), loadEnrollments()]);   // 自分のプロフィールも読み直す（P2-3）
    if (!isLatest() || !ctx.alive()) return false;
    if (!session) { location.replace(ENTRY); return false; }
    if (!profile) { showUnavailable(document.querySelector('main'), c); return false; }   // 停止・プロフィールが無くなった
    const pick = pickEnrollment(list, location.search);
    // 自分の在籍でない ?id= なら、在籍の中身も通知の記録も読まない（P3-2）
    const [ack, data] = pick.kind === 'not_mine' ? [null, null]
      : await Promise.all([loadAck(profile.role), pick.enrollment ? loadEnrollment(pick.enrollment) : null]);
    if (!isLatest() || !ctx.alive()) return false;
    if (pick.kind === 'default') history.replaceState(null, '', `?id=${pick.enrollment.id}`);
    stale = false;
    content.classList.remove('reload-needed');
    clear(content);
    clear(confirmArea);
    const needAck = ack && !ack.acked_at;
    if (needAck) content.append(noticeBox(ack, true));
    content.append(el('p', {}, button('読み直す', () => { clear(ctx.notice); refresh(); }, { id: 'reload' }), ' ',
      el('span', { className: 'hint', text: `（${when(new Date())} に読み込み）` })));
    const ch = chooser(list, pick.enrollment?.id ?? null);
    if (ch) content.append(ch);
    if (pick.kind === 'none') content.append(el('p', { id: 'no-enrollment', className: 'notice notice-warn', text: NO_ENROLLMENT }));
    else if (pick.kind === 'not_mine') content.append(el('p', { id: 'not-mine', className: 'notice notice-warn', text: NOT_MINE }));
    else {
      const e = pick.enrollment;
      content.append(enrollmentSection(e, data), dodSection(e, data), stepSection(e, data), statusSection(e, data));
      if (data.training) content.append(stageSection(data));
    }
    content.append(el('section', { id: 'diagnosis-link' }, el('h2', { text: '診断' }), el('p', {}, el('a', { href: '/progress/diagnosis/', text: '診断の画面を開く' }))));
    if (ack && ack.acked_at) content.append(noticeBox(ack, false));
    return true;
  }
  const refresh = () => whileBusy(ctx.main, render).catch((e) => handleError(ctx, e));   // 読むだけの失敗（書いた後の読み直しは act で分ける）
  await refresh();
}
