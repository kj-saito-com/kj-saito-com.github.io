// 問題の索引の差分（仕様/段3b_診断と提出.md §7.1。#38）。DOM を使わない
// 選んだ problems.json と、今の DB の problems・problem_keys・problem_intros・problem_rules を比べる
const PROBLEM_FIELDS = {
  unit_id: '単元', kind: '種類', title: '題名', set_no: '組', is_spare: '予備', body: '問題文', answer_parts: '答えの欄', setup_sql: '用意の SQL',
};
const KEY_FIELDS = {
  answer: '答え', ignore_comma_space: '比べ方', teacher_notes: '模範・判定の基準', setup_sql_2: '2つ目のデータ', check_sql: '確かめる SQL',
  expected_1: '期待する結果1', expected_2: '期待する結果2', ordered: '行の順番を見るか',
};

// jsonb はキーの順が変わるので、並べ直してから比べる
export function canonical(v) {
  if (Array.isArray(v)) return `[${v.map(canonical).join(',')}]`;
  if (v && typeof v === 'object') return `{${Object.keys(v).sort().map((k) => `${JSON.stringify(k)}:${canonical(v[k])}`).join(',')}}`;
  return JSON.stringify(v ?? null);
}
const same = (a, b) => canonical(a) === canonical(b);

// 戻り値：{ added, changed, correction, retired, reordered, kept }。要素は { id, label, ... }
// db.used：診断で使った問題の ID。使った「表とデータ」は、索引から外しても DB に残るので、廃止ではなく kept に出す（Codex の指摘 P3-3）
export function diffProblems(data, db) {
  const result = { added: [], changed: [], correction: [], retired: [], reordered: [], kept: [] };
  const before = new Map(db.problems.map((p) => [p.id, p]));
  const keysBefore = new Map(db.keys.map((k) => [k.problem_id, k]));
  const keysAfter = new Map(data.keys.map((k) => [k.problem_id, k]));
  for (const p of data.problems) {
    const x = before.get(p.id);
    if (!x || x.retired) result.added.push({ id: p.id, label: p.title, wasRetired: Boolean(x) });
    if (!x) continue;
    for (const [f, name] of Object.entries(PROBLEM_FIELDS)) if (!same(x[f], p[f])) result.changed.push({ id: p.id, label: name });
    for (const [f, name] of Object.entries(KEY_FIELDS)) {
      if (!same(keysBefore.get(p.id)?.[f], keysAfter.get(p.id)?.[f])) result.changed.push({ id: p.id, label: name });
    }
    if (!same(x.correction, p.correction)) result.correction.push({ id: p.id, before: x.correction, after: p.correction ?? null });
    if (x.sort_order !== p.sort_order) result.reordered.push({ id: p.id, before: x.sort_order, after: p.sort_order });
  }
  const after = new Set(data.problems.map((p) => p.id));
  for (const x of db.problems) if (!x.retired && !after.has(x.id)) result.retired.push({ id: x.id, label: x.title });

  const usedIntros = new Set(db.problems.filter((p) => db.used?.has(p.id)).map((p) => `${p.unit_id} ${p.set_no}`));
  const isKept = (x) => x.set_no !== undefined && usedIntros.has(`${x.unit_id} ${x.set_no}`);
  const compare = (olds, news, idOf, what) => {
    const oldMap = new Map(olds.map((x) => [idOf(x), x]));
    const newMap = new Map(news.map((x) => [idOf(x), x]));
    for (const [id, x] of newMap) {
      if (!oldMap.has(id)) result.added.push({ id, label: what, wasRetired: false });
      else if (!same(oldMap.get(id).body, x.body)) result.changed.push({ id, label: what });
    }
    for (const [id, x] of oldMap) if (!newMap.has(id)) result[isKept(x) ? 'kept' : 'retired'].push({ id, label: what });
  };
  compare(db.intros, data.intros, (x) => `${x.unit_id} の${x.set_no}組目`, '表とデータ・答え方');
  compare(db.rules, data.rules, (x) => x.course_id, '決まり');
  return result;
}
