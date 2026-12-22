// 問題の索引の読み込み /progress/admin/problems/（仕様/段3b_診断と提出.md §6・§7。形は教材索引の画面と同じ）
// problems.json をファイルで選ぶ → SHA-256 を計算する → 今の DB と比べた差分を見せる → 確かめてから import_problems で読み込む
import { initAdminPage, el, clear, selectAll, latestOnly, handleError, showNotice, confirmBox, nameOf } from '../common.js';
import { diffProblems } from '../lib/problems-diff.js';
import { checkProblems } from '../lib/problems-check.js';
import { isEmptyDiff, sha256Hex } from '../lib/curriculum-diff.js';

const SECTIONS = [['added', '追加'], ['changed', '中身の変更'], ['correction', '訂正の文'], ['retired', '廃止'], ['reordered', '並び順の変更'],
  ['kept', '残すもの（診断で使ったため、索引から外しても消えません）']];

function describe(section, x) {
  switch (section) {
    case 'changed': return `${x.id} の${x.label}`;
    case 'correction': return `${x.id}：「${x.before ?? 'なし'}」→「${x.after ?? 'なし'}」`;
    case 'reordered': return `${x.id}：${x.before} → ${x.after}`;
    default: return `${x.id}：${x.label}`;
  }
}

const ctx = await initAdminPage();
if (ctx) {
  const file = el('input', { type: 'file', id: 'file', accept: '.json,application/json' });
  const diffArea = el('div', { id: 'diff' });
  const confirmArea = el('div', { id: 'confirm-area' });
  const history = el('div', { id: 'imports' });
  ctx.main.append(
    el('p', { className: 'rule', text: '診断で一度使った問題の中身（問題文・答えなど）は変えられません。意味が変わる直しは新しい番号の問題にし、誤字は訂正の文を足してください。'
      + '診断の回が開いている間は読み込めません。先に教材索引（単元）を読み込んでおきます。' }),
    el('label', {}, 'problems.json', file), diffArea, confirmArea, el('h2', { text: 'これまでの読み込み' }), history);

  async function renderHistory() {
    clear(history);
    const [rows, profiles] = await Promise.all([
      selectAll(ctx.client, 'problem_imports', 'id, imported_at, imported_by, file_sha256, problem_count', (q) => q.order('id', { ascending: false })),
      selectAll(ctx.client, 'profiles', 'id, code, display_name'),
    ]);
    if (rows.length === 0) { history.append(el('p', { text: 'まだありません' })); return; }
    history.append(el('table', {},
      el('thead', {}, el('tr', {}, ...['日時', '読み込んだ人', 'ファイルの SHA-256', '問題'].map((h) => el('th', { text: h })))),
      el('tbody', {}, ...rows.map((r) => el('tr', {},
        el('td', { text: new Date(r.imported_at).toLocaleString('ja-JP') }), el('td', { text: nameOf(profiles.find((p) => p.id === r.imported_by)) }),
        el('td', { className: 'mono', text: r.file_sha256 }), el('td', { text: String(r.problem_count) }))))));
  }

  const nextLoad = latestOnly();
  file.addEventListener('change', async () => {
    const isLatest = nextLoad();
    clear(diffArea);
    clear(confirmArea);
    const f = file.files[0];
    if (!f) return;
    const bytes = await f.arrayBuffer();
    const hash = await sha256Hex(bytes);
    if (!isLatest()) return;
    let data;
    try {
      data = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes));
    } catch {
      showNotice(ctx.notice, { title: 'JSON として読めませんでした', kind: 'error' });
      return;
    }
    const bad = checkProblems(data);
    if (bad) { showNotice(ctx.notice, { title: '問題の索引の形ではありません', message: bad, kind: 'error' }); return; }
    try {
      const [problems, keys, intros, rules, board] = await Promise.all([
        selectAll(ctx.client, 'problems', '*'), selectAll(ctx.client, 'problem_keys', '*', undefined, 'problem_id'),
        selectAll(ctx.client, 'problem_intros', '*', (q) => q.order('set_no'), 'unit_id'), selectAll(ctx.client, 'problem_rules', '*', undefined, 'course_id'),
        selectAll(ctx.client, 'diagnosis_board', 'round_id, enrollment_id, problem_id', (q) => q.order('round_id').order('enrollment_id'), 'problem_id'),
      ]);
      if (!isLatest()) return;   // 読んでいる間にファイルを選び直した
      const diff = diffProblems(data, { problems, keys, intros, rules, used: new Set(board.map((b) => b.problem_id)) });
      diffArea.append(el('p', {}, 'ファイル：', f.name, '（SHA-256 ', el('span', { className: 'mono', id: 'file-sha256', text: hash }), '）'));
      if (isEmptyDiff({ ...diff, kept: [] })) diffArea.append(el('p', { id: 'no-diff', text: '今の DB と違うところはありません' }));
      for (const [key, title] of SECTIONS) {
        const items = diff[key];
        diffArea.append(el('section', { className: 'diff-section', 'data-section': key }, el('h3', { text: `${title}（${items.length}）` }),
          items.length ? el('ul', {}, ...items.map((x) => el('li', {}, describe(key, x), x.wasRetired ? el('span', { className: 'badge', text: '以前は廃止' }) : null))) : null));
      }
      const go = el('button', { type: 'button', className: 'primary', id: 'import', text: 'この内容で読み込む' });
      go.addEventListener('click', () => confirmBox(confirmArea, `${f.name}（SHA-256 ${hash.slice(0, 12)}…）を読み込みます。よろしいですか`, async () => {
        const { error } = await ctx.rpc('import_problems', { p_data: data, p_file_sha256: hash });
        if (error) { await handleError(ctx, error); return; }
        showNotice(ctx.notice, { title: `${f.name} を読み込みました` });
        clear(diffArea);
        file.value = '';
        await renderHistory();
      }));
      diffArea.append(go);
    } catch (e) {
      await handleError(ctx, e);
    }
  });

  await renderHistory().catch((e) => handleError(ctx, e));
}
