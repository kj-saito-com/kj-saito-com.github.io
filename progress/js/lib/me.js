// 受講者の画面 /progress/me/ の計算（仕様/段4c_受講者の画面.md §2）。DOM を使わない（node --test で確かめる）
import { BALL_NAME, ENROLLMENT_STATUS_NAME, SELFSTUDY, UNSET, statusMap, unitStatusText, personUnits, parseEnrollmentId } from './board.js';

export { parseEnrollmentId };
export const NOT_MINE = 'この在籍は表示できません';
export const NO_ENROLLMENT = '在籍がありません';
export const NO_UNIT = '講師と相談して決めます';
export const NO_REQUIRED_DOD = '必須の DoD はありません';
export const STAGE_NOTE = '暫定。DoD のチェックから計算した値です';
export const READ_ONLY = { completed: 'この在籍は修了しています（読むだけです）', withdrawn: 'この在籍は離脱しています（読むだけです）' };
// 本人に見せるボールの誰（段4b の文言の主語を「あなた」にした。§5.3）
export const MY_OWNER_NAME = { student: 'あなたの番', teacher: '講師の番' };

const isTraining = (e) => e.program_kind !== SELFSTUDY;

// 在籍の並べ順（§2.1。置いた）：進行中を先。その中は研修を先にして研修期の開始日の新しい順、自習は後。最後は在籍の ID の新しい順
export function sortEnrollments(list) {
  return [...list].sort((a, b) => {
    const act = Number(b.status === 'active') - Number(a.status === 'active');
    if (act) return act;
    const tr = Number(isTraining(b)) - Number(isTraining(a));
    if (tr) return tr;
    const sa = a.program_starts_on ?? '';
    const sb = b.program_starts_on ?? '';
    if (sa !== sb) return sa < sb ? 1 : -1;
    return b.id - a.id;
  });
}

// ?id= が無いときの既定：進行中の研修の在籍。無ければ自習の在籍（進行中を先）。どちらも無ければ並べ順の先頭（置いた）。在籍が無ければ null
export function defaultEnrollment(list) {
  const sorted = sortEnrollments(list);
  return sorted.find((e) => e.status === 'active' && isTraining(e))
    ?? sorted.find((e) => e.status === 'active' && !isTraining(e))
    ?? sorted.find((e) => !isTraining(e))
    ?? sorted[0] ?? null;
}

// どの在籍を出すか。{ kind: 'none' | 'default' | 'chosen' | 'not_mine', enrollment }
//  none：在籍が無い。default：?id= が無いので既定を選んだ（URL を置き換える）。chosen：?id= が自分の在籍。
//  not_mine：?id= が数でない・自分の在籍でない（その在籍は読まない）
export function pickEnrollment(list, search) {
  const raw = new URLSearchParams(search).get('id');
  if (raw === null) {
    const e = defaultEnrollment(list);
    return e ? { kind: 'default', enrollment: e } : { kind: 'none', enrollment: null };
  }
  const id = parseEnrollmentId(search);
  const e = id === null ? null : list.find((x) => x.id === id) ?? null;
  return e ? { kind: 'chosen', enrollment: e } : { kind: 'not_mine', enrollment: null };
}

// 在籍の選び方の欄の表示：研修期の名前（自習は「自習」）と状態
export function enrollmentLabel(e) {
  const name = isTraining(e) ? (e.program_title ?? e.program_id) : '自習';
  return `${name}（${ENROLLMENT_STATUS_NAME[e.status] ?? e.status}）`;
}

// ボールの文（§2.2）。ボールなしは空
export function myBallText(ball) {
  if (!ball || !ball.ball_owner) return '';
  return `いまは ${MY_OWNER_NAME[ball.ball_owner] ?? ball.ball_owner}：${BALL_NAME[ball.ball_kind] ?? ball.ball_kind}`;
}
// レビュー待ちは件数だけ。0件は空
export function reviewCountText(ball) {
  const n = ball?.open_review_requests ?? 0;
  return n > 0 ? `講師のレビュー待ち：${n}件` : '';
}

// 今の課題の DoD（§2.2）：廃止は出さない。まだチェックが付いていない項目を先に、その中は並び順
export function dodRows(items, checks, unitId) {
  const byItem = new Map(checks.map((c) => [c.dod_item_id, c]));
  return items.filter((d) => d.unit_id === unitId && !d.retired)
    .map((d) => ({ ...d, checked: byItem.get(d.id)?.checked === true, checked_at: byItem.get(d.id)?.checked ? byItem.get(d.id).checked_at ?? null : null }))
    .sort((a, b) => Number(a.checked) - Number(b.checked) || a.sort_order - b.sort_order);
}

// 次にやること（§2.2）：終わっていないものを古い順（created_at、id）、終わったものは終えた日の新しい順で後
export function splitSteps(steps) {
  const byCreated = (a, b) => (a.created_at < b.created_at ? -1 : a.created_at > b.created_at ? 1 : a.id - b.id);
  const open = steps.filter((s) => !s.done).sort(byCreated);
  const done = steps.filter((s) => s.done).sort((a, b) => ((b.done_at ?? '') < (a.done_at ?? '') ? -1 : (b.done_at ?? '') > (a.done_at ?? '') ? 1 : b.id - a.id));
  return { open, done };
}

// 確認状況（§2.2）：課程ごとに単元を並べる（廃止済みは行があるものだけ）。行の無い単元は「未確認」
export function statusRows(units, courses, unitStatus, enrollmentId) {
  const mine = unitStatus.filter((s) => s.enrollment_id === enrollmentId);
  const map = statusMap(mine);
  const decided = new Map(mine.map((s) => [s.unit_id, s.decided_at ?? null]));
  const courseTitle = new Map(courses.map((c) => [c.id, c.title]));
  return personUnits(units, courses, mine).map((u) => ({
    unit: u, course: courseTitle.get(u.course_id) ?? u.course_id, status: unitStatusText(map, enrollmentId, u.id), decided_at: decided.get(u.id) ?? null,
  }));
}

// 到達段階：研修の在籍だけ。課題1〜6の済み・未
export function stageRows(stage) {
  return [1, 2, 3, 4, 5, 6].map((n) => ({ task: `課題${n}`, done: stage?.[`t${n}`] === true }));
}
export function stageValue(stage) {
  return stage?.provisional_stage ?? UNSET;
}

// 初回通知を出すか：役割が受講者の人だけ
export function showsNotice(role) {
  return role === 'student';
}
