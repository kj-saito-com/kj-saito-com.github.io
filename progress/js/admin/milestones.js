// 節目日 /progress/admin/milestones/（set_milestone_days。一覧のとおりに置き換える。段3 §8 の2）
// レビューのある節目日には印を付ける（消すと DB が拒否する）
// 研修期を選び替えたら古い応答は捨てる。保存は、画面に表示している研修期の ID を送る（Codex の指摘 P2-2 の後の決定2）。
// 保存は確認を出し、確認に出した一覧をそのまま送る（決定3）
import { initAdminPage, el, clear, selectAll, latestOnly, handleError, showNotice, confirmBox } from '../common.js';

const ctx = await initAdminPage();
if (ctx) {
  const programSelect = el('select', { id: 'program', name: 'program' });
  const editor = el('div', { id: 'milestone-editor' });
  const confirmArea = el('div', { id: 'confirm-area' });
  ctx.main.append(el('label', {}, '研修期', programSelect), editor, confirmArea);

  const programs = await selectAll(ctx.client, 'programs', 'id, title, kind', (q) => q.eq('kind', 'training').order('id', { ascending: false }));
  programSelect.append(el('option', { value: '', text: '選んでください' }),
    ...programs.map((p) => el('option', { value: p.id, text: `${p.title}（${p.id}）` })));
  const nextLoad = latestOnly();

  function row(day = { milestone_on: '', name: '' }, reviewed = false) {
    const del = el('button', { type: 'button', text: '行を消す', className: 'delete-row' });
    const tr = el('tr', {},
      el('td', {}, el('input', { type: 'date', value: day.milestone_on, 'aria-label': '日付', className: 'day' })),
      el('td', {}, el('input', { type: 'text', value: day.name, 'aria-label': '名前', className: 'name' })),
      el('td', {}, reviewed ? el('span', { className: 'badge warn', text: 'レビューあり（消せません）' }) : ''),
      el('td', {}, del));
    del.addEventListener('click', () => tr.remove());
    return tr;
  }

  async function render() {
    const isLatest = nextLoad();
    clear(confirmArea);
    const programId = programSelect.value;
    if (!programId) { clear(editor); return; }
    const program = programs.find((p) => p.id === programId);
    const days = await selectAll(ctx.client, 'milestone_days', 'id, milestone_on, name', (q) => q.eq('program_id', programId).order('milestone_on'));
    const reviews = days.length
      ? await selectAll(ctx.client, 'milestone_reviews', 'milestone_day_id', (q) => q.in('milestone_day_id', days.map((d) => d.id)))
      : [];
    if (!isLatest()) return;   // 選び替えた後に返ってきた古い応答
    clear(editor);
    const reviewed = new Set(reviews.map((r) => r.milestone_day_id));
    const tbody = el('tbody', {}, ...days.map((d) => row(d, reviewed.has(d.id))));
    const add = el('button', { type: 'button', text: '行を足す', id: 'add-row' });
    add.addEventListener('click', () => tbody.append(row()));
    const save = el('button', { type: 'button', text: 'この一覧のとおりに保存する', className: 'primary', id: 'save' });
    save.addEventListener('click', () => {
      const list = [...tbody.querySelectorAll('tr')].map((tr) => ({
        milestone_on: tr.querySelector('.day').value, name: tr.querySelector('.name').value,
      }));
      const kept = new Set(list.map((d) => d.milestone_on));
      const removed = days.filter((d) => !kept.has(d.milestone_on)).map((d) => d.milestone_on);
      confirmBox(confirmArea, `「${program.title}」（${programId}）の節目日を、この一覧の ${list.length} 件に置き換えます`
        + `（消える節目日：${removed.length ? removed.join('、') : 'なし'}）。よろしいですか`, async () => {
        const { error } = await ctx.client.rpc('set_milestone_days', { p_program_id: programId, p_days: list });
        if (error) { await handleError(ctx, error); return; }   // 入力はそのまま残す
        showNotice(ctx.notice, { title: `${programId} の節目日を保存しました（${list.length} 件）` });
        await render();
      });
    });
    editor.append(el('h2', { id: 'editing', 'data-program': programId, text: `${program.title}（${programId}）の節目日` }),
      el('table', {},
        el('thead', {}, el('tr', {}, ...['日付', '名前', '', ''].map((h) => el('th', { text: h })))), tbody), add, ' ', save);
  }

  programSelect.addEventListener('change', () => render().catch((e) => handleError(ctx, e)));
}
