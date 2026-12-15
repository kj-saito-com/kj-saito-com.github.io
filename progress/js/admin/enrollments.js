// 在籍 /progress/admin/enrollments/
// 研修期ごとの在籍の一覧（記号・氏名・状態・現在課題）、離脱・修了・復帰（set_enrollment_status。メモ付き、確認してから）、
// 出来事の履歴、#36：現在課題が廃止済みの進行中の在籍に印を付け、その場で現在課題を選び直す（set_current_unit。決定16・確定の後の決定4）
// 拒否のメッセージには、対象の在籍の記号を前に付ける（§8.3）。
// 研修期を選び替えたら古い応答は捨てる（Codex の指摘 P2-2 の後の決定2）。操作はすべて確認を出し、確認に出した値をそのまま送る（決定3）
import { initAdminPage, el, clear, selectAll, latestOnly, handleError, showNotice, confirmBox, nameOf } from '../common.js';
import { enrollmentLabel } from '../lib/errors.js';

const STATUS = { active: '進行中', withdrawn: '離脱', completed: '修了' };
const EVENT = { withdrawn: '離脱', completed: '修了', resumed: '復帰' };
export const RETIRED_MARK = '現在課題が廃止済み';

const ctx = await initAdminPage();
if (ctx) {
  const programSelect = el('select', { id: 'program', name: 'program' });
  const confirmArea = el('div', { id: 'confirm-area' });
  const list = el('div', { id: 'enrollment-list' });
  ctx.main.append(el('label', {}, '研修期', programSelect), confirmArea, list);

  const programs = await selectAll(ctx.client, 'programs', 'id, title, kind, is_current', (q) => q.order('kind').order('id', { ascending: false }));
  programSelect.append(el('option', { value: '', text: '選んでください' }),
    ...programs.map((p) => el('option', { value: p.id, text: `${p.title}（${p.id}）${p.is_current && p.kind === 'training' ? '・今年度' : ''}` })));

  const nextLoad = latestOnly();

  async function rpc(enrollment, name, args, done) {
    const { error } = await ctx.client.rpc(name, args);
    if (error) { await handleError(ctx, error, enrollmentLabel(enrollment)); return; }
    showNotice(ctx.notice, { title: done });
    await render();
  }

  async function render() {
    const isLatest = nextLoad();
    clear(confirmArea);
    const programId = programSelect.value;
    if (!programId) { clear(list); return; }
    const program = programs.find((p) => p.id === programId);
    const [enrollments, profiles, units] = await Promise.all([
      selectAll(ctx.client, 'enrollments', 'id, code, student_id, status, current_unit_id, started_on, ended_on',
        (q) => q.eq('program_id', programId).order('code').order('id')),
      selectAll(ctx.client, 'profiles', 'id, code, display_name'),
      selectAll(ctx.client, 'units', 'id, title, retired, sort_order, course_id', (q) => q.order('course_id').order('sort_order')),
    ]);
    const events = enrollments.length
      ? await selectAll(ctx.client, 'enrollment_events', 'id, enrollment_id, event, occurred_on, note',
        (q) => q.in('enrollment_id', enrollments.map((e) => e.id)).order('id'))
      : [];
    if (!isLatest()) return;   // 選び替えた後に返ってきた古い応答
    clear(list);
    const unitById = new Map(units.map((u) => [u.id, u]));
    const flagged = enrollments.filter((e) => e.status === 'active' && unitById.get(e.current_unit_id)?.retired);
    if (flagged.length) {
      list.append(el('p', { className: 'notice notice-warn', id: 'retired-count',
        text: `${RETIRED_MARK}の進行中の在籍が ${flagged.length} 件あります（印の付いた行）。現在課題を選び直してください` }));
    }
    if (enrollments.length === 0) { list.append(el('p', { text: '在籍はありません' })); return; }

    const tbody = el('tbody');
    for (const e of enrollments) {
      const unit = unitById.get(e.current_unit_id);
      const isFlagged = flagged.includes(e);
      const label = enrollmentLabel(e);
      const actions = el('td', { className: 'actions' });
      const note = el('input', { type: 'text', placeholder: 'メモ（任意）', 'aria-label': `${label} のメモ` });
      const statusButtons = e.status === 'active'
        ? [['withdrawn', '離脱にする'], ['completed', '修了にする']]
        : [['active', '復帰させる']];
      if (program.kind === 'training') {
        actions.append(note);
        for (const [st, text] of statusButtons) {
          const b = el('button', { type: 'button', text, 'data-status': st });
          b.addEventListener('click', () => {
            const memo = note.value || null;   // 確認に出したメモを送る
            confirmBox(confirmArea, `${label} を「${STATUS[st]}」にします（メモ：${memo ?? 'なし'}）。よろしいですか`,
              () => rpc(e, 'set_enrollment_status', { p_enrollment_id: e.id, p_status: st, p_note: memo },
                `${label} を${STATUS[st]}にしました`));
          });
          actions.append(b);
        }
      }
      // 現在課題の選び直し（進行中の在籍だけ。選べるのは廃止されていない課題）
      const unitCell = el('td', {}, unit ? `${unit.title}（${unit.id}）` : '—');
      if (unit?.retired) unitCell.append(' ', el('span', { className: 'badge', text: '廃止済み' }));
      if (e.status === 'active') {
        const sel = el('select', { 'aria-label': `${label} の現在課題` },
          el('option', { value: '', text: '選び直す…' }),
          ...units.filter((u) => !u.retired).map((u) => el('option', { value: u.id, text: `${u.title}（${u.id}）` })));
        const set = el('button', { type: 'button', text: '設定', className: 'set-unit' });
        set.addEventListener('click', () => {
          const unitId = sel.value;   // 確認に出した課題を送る
          if (!unitId) return;
          const u = unitById.get(unitId);
          confirmBox(confirmArea, `${label} の現在課題を「${u.title}」（${unitId}）にします。よろしいですか`,
            () => rpc(e, 'set_current_unit', { p_enrollment_id: e.id, p_unit_id: unitId }, `${label} の現在課題を ${unitId} にしました`));
        });
        unitCell.append(el('div', { className: 'inline' }, sel, set));
      }
      const history = events.filter((x) => x.enrollment_id === e.id);
      const historyCell = el('td', {}, history.length
        ? el('details', {}, el('summary', { text: `${history.length} 件` }),
          el('ul', { className: 'plain' }, ...history.map((h) => el('li', { text: `${h.occurred_on} ${EVENT[h.event] ?? h.event}${h.note ? `：${h.note}` : ''}` }))))
        : '');
      tbody.append(el('tr', { 'data-enrollment': e.id, className: isFlagged ? 'flagged' : null },
        el('td', {}, label, isFlagged ? el('span', { className: 'badge warn', text: RETIRED_MARK }) : null),
        el('td', { text: nameOf(profiles.find((p) => p.id === e.student_id)) }),
        el('td', { text: STATUS[e.status] ?? e.status }),
        unitCell, historyCell, actions));
    }
    list.append(el('table', {},
      el('thead', {}, el('tr', {}, ...['記号', '氏名', '状態', '現在課題', '出来事', '操作'].map((h) => el('th', { text: h })))),
      tbody));
  }

  programSelect.addEventListener('change', () => render().catch((e) => handleError(ctx, e)));
}
