// 受講者の登録 /progress/admin/enroll/（enroll_trainees）
// 研修期を選ぶ → 登録できる人（role が student、active、その研修期に未在籍）から選ぶ → 並べ替える →
// 次に振られる番号を DB から読み直して確認を出す（決定15）→ 登録。戻り値の (profile_id, code) を正として表で見せる。
// 研修期を選び替えたら、古い応答は捨てる（Codex の指摘 P2-2 の後の決定2）。確認に出した研修期と人をそのまま送る（決定3）
import { initAdminPage, el, clear, selectAll, latestOnly, handleError, showNotice, confirmBox, nameOf } from '../common.js';
import { enrollPreview } from '../lib/codes.js';

const ctx = await initAdminPage();
if (ctx) {
  const programSelect = el('select', { id: 'program', name: 'program' });
  const candidates = el('div', { id: 'candidates' });
  const chosenArea = el('div', { id: 'chosen' });
  const confirmArea = el('div', { id: 'confirm-area' });
  const resultArea = el('div', { id: 'result' });
  const confirmButton = el('button', { type: 'button', id: 'confirm-enroll', className: 'primary', text: '確認する', disabled: true });
  ctx.main.append(el('label', {}, '研修期', programSelect), candidates,
    el('h2', { text: '登録する順' }), chosenArea, confirmButton, confirmArea, resultArea);

  let profiles = [];
  let chosen = [];   // 選んだ人の ID（この順に記号を振る）
  const nextLoad = latestOnly();

  const programs = await selectAll(ctx.client, 'programs', 'id, title, kind, is_current',
    (q) => q.eq('kind', 'training').order('id', { ascending: false }));
  programSelect.append(el('option', { value: '', text: '選んでください' }),
    ...programs.map((p) => el('option', { value: p.id, text: `${p.title}（${p.id}）${p.is_current ? '・今年度' : ''}` })));

  function renderChosen() {
    clear(chosenArea);
    const ol = el('ol');
    chosen.forEach((id, i) => {
      const p = profiles.find((x) => x.id === id);
      const up = el('button', { type: 'button', text: '↑', 'aria-label': '上へ', disabled: i === 0 });
      const down = el('button', { type: 'button', text: '↓', 'aria-label': '下へ', disabled: i === chosen.length - 1 });
      up.addEventListener('click', () => { [chosen[i - 1], chosen[i]] = [chosen[i], chosen[i - 1]]; renderChosen(); });
      down.addEventListener('click', () => { [chosen[i + 1], chosen[i]] = [chosen[i], chosen[i + 1]]; renderChosen(); });
      ol.append(el('li', { 'data-profile': id }, nameOf(p), ' ', up, down));
    });
    chosenArea.append(chosen.length ? ol : el('p', { text: 'まだ選んでいません' }));
    confirmButton.disabled = chosen.length === 0;
    clear(confirmArea);
  }

  async function renderCandidates() {
    const isLatest = nextLoad();
    clear(candidates);
    clear(resultArea);
    chosen = [];
    renderChosen();
    const programId = programSelect.value;
    if (!programId) return;
    const [allProfiles, rows] = await Promise.all([
      selectAll(ctx.client, 'profiles', 'id, code, display_name, role, active', (q) => q.order('code')),
      selectAll(ctx.client, 'enrollments', 'student_id', (q) => q.eq('program_id', programId)),
    ]);
    if (!isLatest()) return;   // 選び替えた後に返ってきた古い応答
    profiles = allProfiles;
    const enrolled = new Set(rows.map((e) => e.student_id));
    const can = profiles.filter((p) => p.role === 'student' && p.active && !enrolled.has(p.id));
    if (can.length === 0) { candidates.append(el('p', { text: '登録できる人はいません' })); return; }
    const ul = el('ul', { className: 'plain' });
    for (const p of can) {
      const box = el('input', { type: 'checkbox', value: p.id });
      box.addEventListener('change', () => {
        chosen = box.checked ? [...chosen, p.id] : chosen.filter((x) => x !== p.id);
        renderChosen();
      });
      ul.append(el('li', {}, el('label', {}, box, ' ', nameOf(p))));
    }
    candidates.append(el('h2', { text: '登録できる人' }), ul);
  }

  confirmButton.addEventListener('click', async () => {
    const programId = programSelect.value;
    const ids = [...chosen];
    // 次に振られる番号を DB から読み直す（決定15）
    const rows = await selectAll(ctx.client, 'programs', 'next_trainee_no', (q) => q.eq('id', programId));
    if (programSelect.value !== programId) return;   // 読み直している間に研修期を選び替えた
    if (rows.length !== 1) { showNotice(ctx.notice, { title: '研修期が見つかりません', kind: 'error' }); return; }
    confirmBox(confirmArea, `${enrollPreview(rows[0].next_trainee_no, ids.length)}（${programId}）。よろしいですか`, async () => {
      const { data, error } = await ctx.client.rpc('enroll_trainees', { p_program_id: programId, p_profile_ids: ids });
      if (error) { await handleError(ctx, error); return; }
      showNotice(ctx.notice, { title: `${data.length} 人を登録しました` });
      const tbody = el('tbody');
      for (const r of data) {
        tbody.append(el('tr', {}, el('td', { text: r.code }), el('td', { text: nameOf(profiles.find((x) => x.id === r.profile_id)) })));
      }
      const table = el('table', { id: 'enrolled' }, el('thead', {}, el('tr', {}, el('th', { text: '記号' }), el('th', { text: '氏名' }))), tbody);
      await renderCandidates();
      resultArea.append(el('h2', { text: '登録した人（振られた記号）' }), table);
    });
  });

  programSelect.addEventListener('change', () => renderCandidates().catch((e) => handleError(ctx, e)));
}
