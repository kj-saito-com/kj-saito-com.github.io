// 講師のボードの計算（仕様/段4b_講師のボード.md §2.1・§4・§6）。DOM を使わない（node --test で確かめる）

export const OWNER_NAME = { teacher: '講師', student: '受講者' };
// ボールの「何を」（§4.1 の表の文言）
export const BALL_NAME = {
  diagnosis_solve: '診断を解く',
  diagnosis_decide: '診断を判定する',
  review: 'レビューする',
  choose_next_unit: '次の課題を決める',
  next_step: '次にやること',
  choose_next: '次を決める',
  progress_unit: '今の課題を進める',
};
export const ENROLLMENT_STATUS_NAME = { active: '進行中', completed: '修了', withdrawn: '離脱' };
export const UNIT_STATUS_NAME = { confirmed: '確認済み', needs_study: '要学習', unknown: '未確認' };
export const SELFSTUDY = 'selfstudy';
export const UNSET = '未確認';   // 到達段階が null、確認状況の行が無い

// ボールの文（誰・何を）。ボールなしは空
export function ballText(row) {
  if (!row.ball_owner) return '';
  return `${OWNER_NAME[row.ball_owner] ?? row.ball_owner}：${BALL_NAME[row.ball_kind] ?? row.ball_kind}`;
}

// 記号の欄：研修の在籍は在籍の記号、自習の在籍は「自習」（決定2-12）
export function codeLabel(row) {
  return row.program_kind === SELFSTUDY ? '自習' : (row.code ?? '');
}

export function stageText(stage) {
  return stage ?? UNSET;
}

// DoD の進み（必須のうちチェック済み／必須）。今の課題が無いか廃止済みなら出さない（空）
export function dodText(row) {
  if (row.dod_required === null || row.dod_required === undefined) return '';
  return `${row.dod_checked}/${row.dod_required}`;
}

// 大文字・小文字、全角・半角をそろえる（NFKC にしてから小文字。決定B-3）
export function fold(s) {
  return String(s ?? '').normalize('NFKC').toLowerCase();
}

// 名前か記号で探す（部分一致）。空なら全部
export function matchesSearch(row, query) {
  const q = fold(query).trim();
  if (q === '') return true;
  return fold(row.display_name).includes(q) || fold(codeLabel(row)).includes(q);
}

// 記号を、数の部分は数として比べる（T2 が T10 より先）
const collator = new Intl.Collator('ja', { numeric: true, sensitivity: 'variant' });
export function compareCode(a, b) {
  return collator.compare(a, b);
}

// 並べ順の既定（決定B-2）：講師の番が先、その中は記号の順。記号が同じなら在籍の ID の順
export function defaultOrder(a, b) {
  const ta = a.ball_owner === 'teacher' ? 0 : 1;
  const tb = b.ball_owner === 'teacher' ? 0 : 1;
  return ta - tb || compareCode(codeLabel(a), codeLabel(b)) || a.enrollment_id - b.enrollment_id;
}

// 列の見出しで並べ替える（ふだんの表示）。値が同じなら既定の順
export function sortRows(rows, key = null, dir = 1, value = null) {
  const out = [...rows];
  if (!key) return out.sort(defaultOrder);
  return out.sort((a, b) => {
    const va = value ? value(a, key) : a[key];
    const vb = value ? value(b, key) : b[key];
    const c = va === vb ? 0 : collator.compare(String(va ?? ''), String(vb ?? ''));
    return dir * c || defaultOrder(a, b);
  });
}

// 研修期の新しい順：開始日の新しい順、開始日の無いものは後、同じなら ID の大きい順（§9.3 の3）
export function newestFirst(a, b) {
  if (a.starts_on !== b.starts_on) {
    if (a.starts_on === null) return 1;
    if (b.starts_on === null) return -1;
    return a.starts_on < b.starts_on ? 1 : -1;
  }
  return a.id < b.id ? 1 : a.id > b.id ? -1 : 0;
}

// 研修期の絞り込みの既定（決定B-5）：今年度の研修期 → 最も新しい研修期 →「自習」
export function defaultProgram(programs) {
  const training = programs.filter((p) => p.kind === 'training');
  const current = training.find((p) => p.is_current);
  if (current) return current.id;
  if (training.length === 0) return SELFSTUDY;
  return [...training].sort(newestFirst)[0].id;
}

// 研修期の選び方の並び：研修の研修期（新しい順）と、最後に「自習」。「全部」は置かない（§9.2 の4）
export function programChoices(programs) {
  return [...programs.filter((p) => p.kind === 'training').sort(newestFirst).map((p) => ({ id: p.id, label: `${p.title}（${p.id}）` })),
    { id: SELFSTUDY, label: '自習' }];
}

// 絞り込み（§2.1）。program：研修期の ID か 'selfstudy'。status：在籍の状態。stage：'' は全部、'unset' は未確認、ほかは到達段階の値
export function filterRows(rows, { program, status, stage = '', teacherOnly = false, query = '' }) {
  return rows.filter((r) =>
    (program === SELFSTUDY ? r.program_kind === SELFSTUDY : r.program_id === program)
    && (!status || r.status === status)
    && (stage === '' || (stage === 'unset' ? r.provisional_stage === null : r.provisional_stage === stage))
    && (!teacherOnly || r.ball_owner === 'teacher')
    && matchesSearch(r, query));
}

// 診断の7単元（決定2-7）：問題の索引に問題がある単元。課程の並び → 単元の並びの順
export function diagnosisUnits(problems, units, courses) {
  const ids = new Set(problems.map((p) => p.unit_id));
  const order = new Map(courses.map((c) => [c.id, c.sort_order]));
  return units.filter((u) => ids.has(u.id))
    .sort((a, b) => (order.get(a.course_id) ?? 0) - (order.get(b.course_id) ?? 0) || a.sort_order - b.sort_order);
}

// 確認状況の表（在籍の ID → 単元の ID → 状態）。行の無い単元は「未確認」
export function statusMap(unitStatus) {
  const m = new Map();
  for (const s of unitStatus) {
    if (!m.has(s.enrollment_id)) m.set(s.enrollment_id, new Map());
    m.get(s.enrollment_id).set(s.unit_id, s.status);
  }
  return m;
}
export function unitStatusText(map, enrollmentId, unitId) {
  const s = map.get(enrollmentId)?.get(unitId);
  return s ? UNIT_STATUS_NAME[s] ?? s : UNSET;
}

// 個人の画面の確認状況（決定2-7）：廃止されていない単元すべてと、行のある廃止済みの単元
export function personUnits(units, courses, rowsOfPerson) {
  const has = new Set(rowsOfPerson.map((s) => s.unit_id));
  const order = new Map(courses.map((c) => [c.id, c.sort_order]));
  return units.filter((u) => !u.retired || has.has(u.id))
    .sort((a, b) => (order.get(a.course_id) ?? 0) - (order.get(b.course_id) ?? 0) || a.sort_order - b.sort_order);
}

// 列（§2.1・§6）。映す用は受講者・ボール・今の課題だけ（ほかの列は作らない）
export const NORMAL_COLUMNS = ['code', 'name', 'ball', 'stage', 'unit', 'dod', 'next_steps'];
export const PROJECTOR_COLUMNS = ['code', 'name', 'ball', 'unit'];
export function columnsFor(view, diagnosis) {
  return view === 'projector' ? [...PROJECTOR_COLUMNS] : [...NORMAL_COLUMNS, ...diagnosis.map((u) => `unit:${u.id}`)];
}

// ?id= の値。数でなければ null（何も読まない。決定B-4）
export function parseEnrollmentId(search) {
  const v = new URLSearchParams(search).get('id');
  return v !== null && /^(?!0)\d{1,15}$/.test(v) ? Number(v) : null;
}
