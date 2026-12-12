// 役割と停止 /progress/admin/profiles/（set_profile_role・set_profile_active。確認してから）
// 最後の管理者の降格・停止は DB が拒否する（22023）。確認に出した値をそのまま送る（Codex の指摘 P2-3 の後の決定3）
import { initAdminPage, el, clear, selectAll, handleError, showNotice, confirmBox, nameOf } from '../common.js';

const ROLE = { admin: '管理者', teacher: '講師', student: '受講者' };

const ctx = await initAdminPage();
if (ctx) {
  const confirmArea = el('div', { id: 'confirm-area' });
  const list = el('div', { id: 'profile-list' });
  ctx.main.append(confirmArea, list);

  async function rpc(name, args, done) {
    const { error } = await ctx.client.rpc(name, args);
    if (error) { await handleError(ctx, error); return; }
    showNotice(ctx.notice, { title: done });
    await render();
  }

  async function render() {
    clear(list);
    const profiles = await selectAll(ctx.client, 'profiles', 'id, code, display_name, role, active', (q) => q.order('code'));
    const tbody = el('tbody');
    for (const p of profiles) {
      const name = nameOf(p);
      const sel = el('select', { 'aria-label': `${name} の役割` },
        ...Object.entries(ROLE).map(([v, t]) => el('option', { value: v, text: t, selected: v === p.role })));
      const setRole = el('button', { type: 'button', text: '役割を変える', className: 'set-role' });
      setRole.addEventListener('click', () => {
        const role = sel.value;   // 確認に出した値を送る（確認の後に欄を変えても変わらない。決定3）
        if (role === p.role) return;
        confirmBox(confirmArea, `${name} の役割を「${ROLE[role]}」に変えます。よろしいですか`,
          () => rpc('set_profile_role', { p_profile_id: p.id, p_role: role }, `${name} を${ROLE[role]}にしました`));
      });
      const toggle = el('button', { type: 'button', className: 'set-active', text: p.active ? '停止する' : '停止を解除する' });
      const nextActive = !p.active;
      toggle.addEventListener('click', () => confirmBox(confirmArea,
        `${name} を${nextActive ? '停止の解除' : '停止'}にします。よろしいですか`,
        () => rpc('set_profile_active', { p_profile_id: p.id, p_active: nextActive }, `${name} を${nextActive ? '停止の解除にしました' : '停止しました'}`)));
      tbody.append(el('tr', { 'data-profile': p.id, className: p.active ? null : 'inactive' },
        el('td', { text: p.code }), el('td', { text: p.display_name ?? '' }),
        el('td', { text: ROLE[p.role] ?? p.role }), el('td', { text: p.active ? '' : '停止中' }),
        el('td', { className: 'actions' }, sel, setRole, toggle)));
    }
    list.append(el('table', {},
      el('thead', {}, el('tr', {}, ...['記号', '氏名', '役割', '停止', '操作'].map((h) => el('th', { text: h })))),
      tbody));
  }

  await render().catch((e) => handleError(ctx, e));
}
