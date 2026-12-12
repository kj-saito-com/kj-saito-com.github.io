// 研修期 /progress/admin/programs/：一覧、作成（create_program）、今年度の切り替え（set_current_program）。
// どちらも確認を出し、確認に出した値をそのまま送る（Codex の指摘 P2-3 の後の決定3）
import { initAdminPage, el, clear, selectAll, handleError, showNotice, confirmBox } from '../common.js';

const ctx = await initAdminPage();
if (ctx) {
  const list = el('div', { id: 'program-list' });
  const confirmArea = el('div', { id: 'confirm-area' });
  const form = el('form', { id: 'create-program', className: 'stack' },
    el('h2', { text: '研修期を作る' }),
    el('label', {}, 'ID（例：2028）', el('input', { name: 'id', required: true, autocomplete: 'off' })),
    el('label', {}, '名前（例：2028年度）', el('input', { name: 'title', required: true, autocomplete: 'off' })),
    el('label', {}, '開始日', el('input', { name: 'starts_on', type: 'date' })),
    el('label', {}, '終了日', el('input', { name: 'ends_on', type: 'date' })),
    el('button', { type: 'submit', className: 'primary', text: '作る' }));
  ctx.main.append(confirmArea, list, form);

  async function render() {
    const programs = await selectAll(ctx.client, 'programs', 'id, kind, title, starts_on, ends_on, is_current, next_trainee_no',
      (q) => q.order('kind').order('id', { ascending: false }));
    clear(list);
    const tbody = el('tbody');
    for (const p of programs) {
      const cell = el('td');
      if (p.kind === 'training' && !p.is_current) {
        const b = el('button', { type: 'button', text: '今年度にする', 'data-program': p.id });
        const id = p.id;
        b.addEventListener('click', () => confirmBox(confirmArea, `今年度の研修を「${p.title}」（${id}）に切り替えます。よろしいですか`, async () => {
          const { error } = await ctx.client.rpc('set_current_program', { p_program_id: id });
          if (error) { await handleError(ctx, error); return; }
          showNotice(ctx.notice, { title: `今年度の研修を ${p.id} にしました` });
          await render();
        }));
        cell.append(b);
      }
      tbody.append(el('tr', { 'data-program': p.id },
        el('td', { text: p.id }), el('td', { text: p.title }),
        el('td', { text: p.kind === 'training' ? '研修' : '自習' }),
        el('td', { text: p.starts_on ?? '' }), el('td', { text: p.ends_on ?? '' }),
        el('td', { text: p.kind === 'training' && p.is_current ? '今年度' : '' }),
        cell));
    }
    list.append(el('table', {},
      el('thead', {}, el('tr', {}, ...['ID', '名前', '種類', '開始日', '終了日', '', ''].map((h) => el('th', { text: h })))),
      tbody));
  }

  form.addEventListener('submit', (ev) => {
    ev.preventDefault();
    const f = new FormData(form);
    const args = {
      p_id: f.get('id'), p_title: f.get('title'),
      p_starts_on: f.get('starts_on') || null, p_ends_on: f.get('ends_on') || null,
    };
    confirmBox(confirmArea, `研修期を作ります：ID「${args.p_id}」、名前「${args.p_title}」、`
      + `開始日 ${args.p_starts_on ?? 'なし'}、終了日 ${args.p_ends_on ?? 'なし'}。よろしいですか`, async () => {
      const { error } = await ctx.client.rpc('create_program', args);
      if (error) { await handleError(ctx, error); return; }   // 入力欄はそのまま残す
      showNotice(ctx.notice, { title: `研修期 ${args.p_id} を作りました` });
      form.reset();
      await render();
    });
  });

  await render().catch((e) => handleError(ctx, e));
}
