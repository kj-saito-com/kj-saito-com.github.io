// 講師のボード /progress/board/（仕様/段4b_講師のボード.md §2.1・§6）
// 一覧は読むだけ（記録は個人の画面で行う）。名前か記号で探す欄の文字は、ブラウザの中だけで使い、Supabase への要求に入れない（§2.1）
import { initPage, el, clear, selectAll, latestOnly, handleError, whileBusy } from '../common.js';
import {
  ENROLLMENT_STATUS_NAME, OWNER_NAME, BALL_NAME, UNSET, ballText, codeLabel, stageText, dodText, filterRows, sortRows,
  defaultProgram, programChoices, diagnosisUnits, statusMap, unitStatusText, columnsFor,
} from '../lib/board.js';

const STAGES = ['minimum', 'basic', 'standard'];
const HEAD = { code: '記号', name: '氏名', ball: 'ボール', stage: '到達段階', unit: '今の課題', dod: 'DoD', next_steps: '次にやること' };

const ctx = await initPage(['teacher', 'admin']);
if (ctx) {
  const programSelect = el('select', { id: 'program' });
  const statusSelect = el('select', { id: 'status' },
    ...Object.entries(ENROLLMENT_STATUS_NAME).map(([v, t]) => el('option', { value: v, text: t, selected: v === 'active' })));
  const stageSelect = el('select', { id: 'stage' }, el('option', { value: '', text: 'すべて' }), el('option', { value: 'unset', text: UNSET }),
    ...STAGES.map((s) => el('option', { value: s, text: s })));
  const teacherOnly = el('input', { type: 'checkbox', id: 'teacher-only' });
  const search = el('input', { type: 'search', id: 'search', 'aria-label': '名前か記号で探す', placeholder: '名前か記号' });
  const viewNormal = el('input', { type: 'radio', name: 'view', id: 'view-normal', value: 'normal', checked: true });
  const viewProjector = el('input', { type: 'radio', name: 'view', id: 'view-projector', value: 'projector' });
  const reload = el('button', { type: 'button', id: 'reload', text: '読み直す' });
  const summary = el('p', { id: 'summary' });
  const listArea = el('div', { id: 'board' });
  ctx.main.append(
    el('div', { className: 'filters' },
      el('label', {}, '研修期 ', programSelect), el('label', {}, '在籍の状態 ', statusSelect), el('label', {}, '到達段階 ', stageSelect),
      el('label', { className: 'check' }, teacherOnly, ' 講師の番だけ'), el('label', {}, '探す ', search)),
    el('div', { className: 'filters', role: 'radiogroup', 'aria-label': '表示' },
      el('label', { className: 'check' }, viewNormal, ' ふだん'), el('label', { className: 'check' }, viewProjector, ' 映す用'), reload),
    summary, listArea);

  let data = null;       // 読み込んだもの（研修期ごと）
  let sortKey = null;    // 列の見出しで選んだ並べ替え（ふだんの表示）。null は既定の順
  let sortDir = 1;
  const nextLoad = latestOnly();

  async function load(programId) {
    const c = ctx.client;
    const [rows, units, courses, problems] = await Promise.all([
      selectAll(c, 'board', '*', (q) => q.eq('program_id', programId), 'enrollment_id'),
      selectAll(c, 'units', 'id, course_id, title, sort_order, retired'),
      selectAll(c, 'courses', 'id, title, sort_order'),
      selectAll(c, 'problems', 'id, unit_id'),
    ]);
    const diagnosis = diagnosisUnits(problems, units, courses);
    const status = diagnosis.length
      ? await selectAll(c, 'unit_status', 'enrollment_id, unit_id, status', (q) => q.in('unit_id', diagnosis.map((u) => u.id)).order('enrollment_id'), 'unit_id')
      : [];
    return { programId, rows, diagnosis, status: statusMap(status), at: new Date() };
  }

  const view = () => (viewProjector.checked ? 'projector' : 'normal');

  function cell(key, r) {
    switch (key) {
      case 'code': return el('td', { text: codeLabel(r) });
      case 'name': {
        const td = el('td', {}, el('a', { href: `/progress/board/enrollment/?id=${r.enrollment_id}`, text: r.display_name ?? '' }));
        if (!r.profile_active) td.append(' ', el('span', { className: 'badge warn', text: '停止中' }));
        return td;
      }
      case 'ball': return r.ball_owner
        ? el('td', { className: `ball ball-${r.ball_owner}` }, el('span', { className: 'owner', text: OWNER_NAME[r.ball_owner] }), ' ', BALL_NAME[r.ball_kind] ?? r.ball_kind)
        : el('td', { className: 'ball' });
      case 'stage': return el('td', { text: stageText(r.provisional_stage) });
      case 'unit': {
        if (!r.current_unit_id) return el('td', { text: 'なし' });
        const td = el('td', { text: r.current_unit_title ?? r.current_unit_id });
        if (r.current_unit_retired) td.append(' ', el('span', { className: 'badge', text: '廃止済み' }));
        return td;
      }
      case 'dod': return el('td', { text: dodText(r) });
      case 'next_steps': return el('td', { text: String(r.open_next_steps) });
      default: return el('td', { text: unitStatusText(data.status, r.enrollment_id, key.slice('unit:'.length)) });
    }
  }
  // 並べ替えに使う値（画面に出す文字と同じ）
  function value(r, key) {
    switch (key) {
      case 'code': return codeLabel(r);
      case 'name': return r.display_name;
      case 'ball': return ballText(r);
      case 'stage': return stageText(r.provisional_stage);
      case 'unit': return r.current_unit_title ?? '';
      case 'dod': return r.dod_required === null ? '' : `${String(r.dod_checked).padStart(4, '0')}/${String(r.dod_required).padStart(4, '0')}`;
      case 'next_steps': return String(r.open_next_steps).padStart(6, '0');
      default: return unitStatusText(data.status, r.enrollment_id, key.slice('unit:'.length));
    }
  }

  function renderList() {
    clear(listArea);
    clear(summary);
    if (!data) return;
    const v = view();
    const rows = sortRows(filterRows(data.rows, {
      program: data.programId, status: statusSelect.value, stage: stageSelect.value, teacherOnly: teacherOnly.checked, query: search.value,
    }), v === 'normal' ? sortKey : null, sortDir, value);
    summary.append(`${rows.length} 人（${data.at.toLocaleString('ja-JP')} に読み込み）`);
    if (rows.length === 0) { listArea.append(el('p', { text: '該当する在籍はありません' })); return; }
    const cols = columnsFor(v, data.diagnosis);
    const unitTitle = new Map(data.diagnosis.map((u) => [`unit:${u.id}`, u.title]));
    const th = (key) => {
      const text = HEAD[key] ?? unitTitle.get(key) ?? key;
      if (v !== 'normal') return el('th', { scope: 'col', text });
      const mark = sortKey === key ? (sortDir === 1 ? ' ▲' : ' ▼') : '';
      const b = el('button', { type: 'button', className: 'sort', 'data-key': key, text: text + mark });
      b.addEventListener('click', () => {
        if (sortKey === key) sortDir = -sortDir; else { sortKey = key; sortDir = 1; }
        renderList();
      });
      return el('th', { scope: 'col' }, b);
    };
    listArea.append(el('table', { className: v === 'projector' ? 'board projector' : 'board' },
      el('thead', {}, el('tr', {}, ...cols.map(th))),
      el('tbody', {}, ...rows.map((r) => el('tr', { 'data-enrollment': r.enrollment_id, className: r.profile_active ? null : 'inactive' }, ...cols.map((k) => cell(k, r)))))));
  }

  async function render() {
    const isLatest = nextLoad();
    const d = await load(programSelect.value);
    if (!isLatest() || !ctx.alive()) return;
    data = d;
    renderList();
  }
  const refresh = () => whileBusy(ctx.main, render).catch((e) => handleError(ctx, e));
  reload.addEventListener('click', () => { clear(ctx.notice); refresh(); });
  programSelect.addEventListener('change', () => { data = null; renderList(); refresh(); });
  for (const c of [statusSelect, stageSelect, teacherOnly, viewNormal, viewProjector]) c.addEventListener('change', renderList);
  search.addEventListener('input', renderList);

  try {
    const programs = await selectAll(ctx.client, 'programs', 'id, title, kind, is_current, starts_on');
    const chosen = defaultProgram(programs);
    programSelect.append(...programChoices(programs).map((p) => el('option', { value: p.id, text: p.label })));
    // 既定は値で選ぶ（ブラウザが先頭を選ぶことに頼らない。既定が決まらなければ何も選ばれず、テストで分かる。斎藤の決定6）
    programSelect.value = chosen;
    await refresh();
  } catch (e) {
    await handleError(ctx, e);
  }
}
