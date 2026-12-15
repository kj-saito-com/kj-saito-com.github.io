// 教材索引の差分（仕様/段4a_土台と管理画面.md §9.2。#32）。DOM を使わない
// 選んだ curriculum.json と、今の DB の courses・units・dod_items の全行（廃止済みを含む）を比べ、5つの区分に分ける：
//   追加・文面の変更・必須の変更・廃止・並び順の変更
// 段4a の確定の後の決定3：廃止した行が JSON に戻るときは「追加」に入れ、wasRetired（以前は廃止）の印を付ける。
// Codex の指摘 P2-1 の後の決定1：課程の変更（追加・名前・site_path・並び順）も出す。読み込みが書き換えるものはすべて出す：
//   課程：追加 → 追加、名前・site_path → 文面の変更、sort_order → 並び順の変更
//   課題：site_path も文面の変更に出す（読み込みが書き換えるため）
//   課程は読み込みで廃止にならない（courses に retired の列が無く、JSON に無い課程は変えない）ので、課程の廃止は出ない
// 読み込み（private.import_curriculum_data）と同じ決まりで比べる：
//   - 対象は JSON の courses にある課程と、その課程の課題と、その課題の DoD の項目
//   - 課程の sort_order が無い・null なら 0。site_path が無いなら null
//   - JSON の DoD の required が無い・null なら true、sort_order が無い・null なら 0
//   - JSON に無い課題・項目（廃止されていないもの）は廃止になる

function requiredOf(d) {
  return d.required === undefined || d.required === null ? true : d.required;
}
function sortOf(d) {
  return d.sort_order === undefined || d.sort_order === null ? 0 : d.sort_order;
}
function pathOf(x) {
  return x.site_path === undefined ? null : x.site_path;
}

// 読み込む前の形の確かめ（読めない JSON で差分を出さない。細かい検査は DB が行う）
export function checkShape(data) {
  if (!data || typeof data !== 'object' || Array.isArray(data)) return 'JSON のオブジェクトではありません';
  for (const k of ['courses', 'units', 'dod_items']) {
    if (!Array.isArray(data[k])) return `${k} の配列がありません`;
  }
  if (data.courses.length === 0) return 'courses が空です';
  return null;
}

// data：curriculum.json。db：{ courses, units, dod_items }（DB の全行。units・dod_items は retired を含む）
// 戻り値：{ added, textChanged, requiredChanged, retired, reordered }。各要素は
//   { kind: 'course' | 'unit' | 'dod', id, ... }（before・after・wasRetired など。文面の変更は field が title・label・site_path）
export function diffCurriculum(data, db) {
  const result = { added: [], textChanged: [], requiredChanged: [], retired: [], reordered: [] };
  const courseIds = new Set(data.courses.map((c) => c.id));
  const dbUnits = new Map(db.units.map((u) => [u.id, u]));
  const dbItems = new Map(db.dod_items.map((d) => [d.id, d]));
  const jsonUnitIds = new Set(data.units.map((u) => u.id));
  const jsonItemIds = new Set(data.dod_items.map((d) => d.id));
  const dbCourses = new Map(db.courses.map((c) => [c.id, c]));

  for (const c of data.courses) {
    const x = dbCourses.get(c.id);
    if (!x) {
      result.added.push({ kind: 'course', id: c.id, label: c.title, wasRetired: false });
      continue;
    }
    if (x.title !== c.title) result.textChanged.push({ kind: 'course', id: c.id, field: 'title', before: x.title, after: c.title });
    if (x.site_path !== pathOf(c)) result.textChanged.push({ kind: 'course', id: c.id, field: 'site_path', before: x.site_path, after: pathOf(c) });
    if (x.sort_order !== sortOf(c)) result.reordered.push({ kind: 'course', id: c.id, before: x.sort_order, after: sortOf(c) });
  }
  for (const u of data.units) {
    const x = dbUnits.get(u.id);
    if (!x || x.retired) {
      result.added.push({ kind: 'unit', id: u.id, label: u.title, wasRetired: Boolean(x) });
      continue;
    }
    if (x.title !== u.title) result.textChanged.push({ kind: 'unit', id: u.id, field: 'title', before: x.title, after: u.title });
    if (x.site_path !== pathOf(u)) result.textChanged.push({ kind: 'unit', id: u.id, field: 'site_path', before: x.site_path, after: pathOf(u) });
    if (x.sort_order !== u.sort_order) result.reordered.push({ kind: 'unit', id: u.id, before: x.sort_order, after: u.sort_order });
  }
  for (const d of data.dod_items) {
    const x = dbItems.get(d.id);
    if (!x || x.retired) {
      result.added.push({ kind: 'dod', id: d.id, label: d.label, required: requiredOf(d), wasRetired: Boolean(x) });
      continue;
    }
    if (x.label !== d.label) result.textChanged.push({ kind: 'dod', id: d.id, field: 'label', before: x.label, after: d.label });
    if (x.required !== requiredOf(d)) result.requiredChanged.push({ kind: 'dod', id: d.id, label: d.label, before: x.required, after: requiredOf(d) });
    if (x.sort_order !== sortOf(d)) result.reordered.push({ kind: 'dod', id: d.id, before: x.sort_order, after: sortOf(d) });
  }
  // 廃止：JSON の課程の、廃止されていない課題で JSON に無いもの。その課程の課題の、廃止されていない項目で JSON に無いもの
  const unitsInCourses = new Set(db.units.filter((u) => courseIds.has(u.course_id)).map((u) => u.id));
  for (const x of db.units) {
    if (courseIds.has(x.course_id) && !x.retired && !jsonUnitIds.has(x.id)) {
      result.retired.push({ kind: 'unit', id: x.id, label: x.title });
    }
  }
  for (const x of db.dod_items) {
    if (unitsInCourses.has(x.unit_id) && !x.retired && !jsonItemIds.has(x.id)) {
      result.retired.push({ kind: 'dod', id: x.id, label: x.label });
    }
  }
  return result;
}

export function isEmptyDiff(diff) {
  return Object.values(diff).every((list) => list.length === 0);
}

// ファイルのバイト列の SHA-256（小文字の16進64桁。sha256sum と同じ値）。段4a の確定の後の決定2
export async function sha256Hex(bytes, subtle = globalThis.crypto.subtle) {
  const digest = await subtle.digest('SHA-256', bytes);
  return Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, '0')).join('');
}
