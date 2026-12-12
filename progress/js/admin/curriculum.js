// 教材索引の読み込み /progress/admin/curriculum/（#32）
// curriculum.json をファイルで選ぶ → バイト列の SHA-256 を計算する（確定の後の決定2）→ 今の DB と比べて5つの区分の差分を見せる →
// 確かめてから import_curriculum(p_data, p_file_sha256) で読み込む。これまでの読み込みの記録（curriculum_imports）を見せる。
// 今の DB はページに分けて全件読む（Codex の指摘 P2-1 の後の決定1）。ファイルを選び直したら古い読み込みは捨てる（決定2）。
// 確認に出したファイル（名前とハッシュ）の中身をそのまま送る（決定3）
import { initAdminPage, el, clear, selectAll, latestOnly, handleError, showNotice, confirmBox, nameOf } from '../common.js';
import { checkShape, diffCurriculum, isEmptyDiff, sha256Hex } from '../lib/curriculum-diff.js';

const SECTIONS = [
  ['added', '追加'], ['textChanged', '文面の変更'], ['requiredChanged', '必須の変更'], ['retired', '廃止'], ['reordered', '並び順の変更'],
];
const KIND = { course: '課程', unit: '課題', dod: 'DoD' };
const FIELD = { title: '名前', label: '文面', site_path: 'パス' };

function describe(section, x) {
  const head = `${KIND[x.kind]} ${x.id}`;
  switch (section) {
    case 'added': return `${head}：${x.label}${x.kind === 'dod' ? (x.required ? '（必須）' : '（任意）') : ''}`;
    case 'textChanged': return `${head} の${FIELD[x.field]}：「${x.before ?? 'なし'}」→「${x.after ?? 'なし'}」`;
    case 'requiredChanged': return `${head}：${x.before ? '必須' : '任意'} → ${x.after ? '必須' : '任意'}（${x.label}）`;
    case 'retired': return `${head}：${x.label}`;
    default: return `${head}：${x.before} → ${x.after}`;
  }
}

const ctx = await initAdminPage();
if (ctx) {
  const file = el('input', { type: 'file', id: 'file', accept: '.json,application/json' });
  const diffArea = el('div', { id: 'diff' });
  const confirmArea = el('div', { id: 'confirm-area' });
  const history = el('div', { id: 'imports' });
  ctx.main.append(
    el('p', { className: 'rule', text: '改訂の決まり：DoD や課題の意味を変えるときは、新しい key を足し、古い key は廃止にする。'
      + '同じ key の文面を直すのは、意味が変わらない言い換えだけ。DB はこれを判別できないので、差分を見て確かめてください。' }),
    el('label', {}, 'curriculum.json', file), diffArea, confirmArea, el('h2', { text: 'これまでの読み込み' }), history);

  async function renderHistory() {
    clear(history);
    const [rows, profiles] = await Promise.all([
      selectAll(ctx.client, 'curriculum_imports', 'id, imported_at, imported_by, file_sha256, course_count, unit_count, dod_item_count',
        (q) => q.order('id', { ascending: false })),
      selectAll(ctx.client, 'profiles', 'id, code, display_name'),
    ]);
    if (rows.length === 0) { history.append(el('p', { text: 'まだありません' })); return; }
    history.append(el('table', {},
      el('thead', {}, el('tr', {}, ...['日時', '読み込んだ人', 'ファイルの SHA-256', '課程', '課題', 'DoD'].map((h) => el('th', { text: h })))),
      el('tbody', {}, ...rows.map((r) => el('tr', {},
        el('td', { text: new Date(r.imported_at).toLocaleString('ja-JP') }),
        el('td', { text: nameOf(profiles.find((p) => p.id === r.imported_by)) }),
        el('td', { className: 'mono', text: r.file_sha256 }),
        el('td', { text: String(r.course_count) }), el('td', { text: String(r.unit_count) }), el('td', { text: String(r.dod_item_count) }))))));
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
    const bad = checkShape(data);
    if (bad) { showNotice(ctx.notice, { title: '教材索引の形ではありません', message: bad, kind: 'error' }); return; }
    try {
      const [courses, units, dodItems] = await Promise.all([
        selectAll(ctx.client, 'courses', 'id, title, site_path, sort_order'),
        selectAll(ctx.client, 'units', 'id, course_id, code, title, site_path, sort_order, retired'),
        selectAll(ctx.client, 'dod_items', 'id, unit_id, key, label, required, sort_order, retired'),
      ]);
      if (!isLatest()) return;   // 読んでいる間にファイルを選び直した
      const diff = diffCurriculum(data, { courses, units, dod_items: dodItems });
      diffArea.append(el('p', {}, 'ファイル：', f.name, '（SHA-256 ', el('span', { className: 'mono', id: 'file-sha256', text: hash }), '）'));
      if (isEmptyDiff(diff)) diffArea.append(el('p', { id: 'no-diff', text: '今の DB と違うところはありません' }));
      for (const [key, title] of SECTIONS) {
        const items = diff[key];
        diffArea.append(el('section', { className: 'diff-section', 'data-section': key },
          el('h3', { text: `${title}（${items.length}）` }),
          items.length ? el('ul', {}, ...items.map((x) => el('li', {}, describe(key, x),
            x.wasRetired ? el('span', { className: 'badge', text: '以前は廃止' }) : null))) : null));
      }
      const go = el('button', { type: 'button', className: 'primary', id: 'import', text: 'この内容で読み込む' });
      go.addEventListener('click', () => confirmBox(confirmArea, `${f.name}（SHA-256 ${hash.slice(0, 12)}…）を読み込みます。よろしいですか`, async () => {
        const { error } = await ctx.client.rpc('import_curriculum', { p_data: data, p_file_sha256: hash });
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
