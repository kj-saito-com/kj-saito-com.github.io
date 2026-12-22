// 問題の索引（problems.json）の形の検査（仕様/段3b_診断と提出.md §7.3。Codex の指摘 P2-4・P2-5）。DOM を使わない
// DB の import_problems（private.parts_ok・expected_ok・is_sql_write）と同じ決まり。読み込む前に、どの問題のどこかを出す
const blank = (v) => typeof v !== 'string' || /^[\p{C}\p{Z}\s]*$/u.test(v);
const none = (v) => v === null || v === undefined;
const isObject = (v) => Boolean(v) && typeof v === 'object' && !Array.isArray(v);

export const SQL_COURSE = 'sql_basics';
// SQL の書く・直す（実行し直しと自動の「可」の対象）か。講師の画面も同じ条件を使う
export function isSqlWrite(problem) {
  return problem.unit_id.split(':')[0] === SQL_COURSE && ['write', 'fix'].includes(problem.kind);
}

function inlineOk(xs) {
  return Array.isArray(xs) && xs.every((x) => typeof x === 'string'
    || (isObject(x) && Object.keys(x).length === 1 && typeof (x.code ?? x.strong) === 'string'));
}

export function partsOk(parts) {
  return Array.isArray(parts) && parts.every((p) => {
    if (!isObject(p)) return false;
    switch (p.t) {
      case 'p':
      case 'h': return inlineOk(p.x);
      case 'code': return typeof p.lang === 'string' && typeof p.text === 'string';
      case 'quote': return partsOk(p.blocks);
      case 'ul':
      case 'ol': return Array.isArray(p.items) && p.items.every(partsOk);
      case 'table': return Array.isArray(p.head) && Array.isArray(p.rows)
        && [p.head, ...p.rows].every((r) => Array.isArray(r) && r.length === p.head.length && r.every(inlineOk));
      default: return false;
    }
  });
}

// 期待する結果（2つのデータの分）。0行のときの列の数はもう一方から決めるので、両方とも0行は受け付けない
export function expectedOk(one, two) {
  if (!Array.isArray(one) || !Array.isArray(two)) return false;
  const rows = [...one, ...two];
  return rows.length > 0 && rows.every((r) => Array.isArray(r) && r.length > 0 && r.length === rows[0].length
    && r.every((v) => v === null || typeof v === 'string'));
}

function problemError(p) {
  if (!isObject(p) || typeof p.id !== 'string' || typeof p.unit_id !== 'string') return 'ID か単元がありません';
  const sql = p.unit_id.split(':')[0] === SQL_COURSE;
  if (!partsOk(p.body)) return '問題文の部品の形が正しくありません';
  if (!Array.isArray(p.answer_parts) || p.answer_parts.length === 0 || p.answer_parts.some(blank)
    || new Set(p.answer_parts).size !== p.answer_parts.length) return '答えの欄の名前が無いか、空か、重なっています';
  if ((['read', 'explain'].includes(p.kind) || sql) && p.answer_parts.length !== 1) return '答えの欄は1つだけです';
  if (sql && p.kind !== 'explain') return blank(p.setup_sql) ? '用意の SQL がありません' : null;
  return none(p.setup_sql) ? null : '用意の SQL は、SQL の読む・書く・直すにだけ置けます';
}

function keyError(k, p) {
  if (!partsOk(k.teacher_notes)) return '模範・判定の基準の部品の形が正しくありません';
  if (!none(k.answer) && typeof k.answer !== 'string') return '答えの形が正しくありません';
  if ((p.kind === 'read') === blank(k.answer)) return '答えは、読むにだけ要ります';
  if (k.ignore_comma_space !== (p.unit_id.split(':')[0] === SQL_COURSE && p.kind === 'read')) return 'カンマの前後の空白を無視するのは、SQL の読むだけです';
  if (typeof k.ordered !== 'boolean') return '行の順番を見るかがありません';
  if (!isSqlWrite(p)) {
    return [k.setup_sql_2, k.check_sql, k.expected_1, k.expected_2].every(none) ? null : '2つ目のデータ・確かめる SQL・期待する結果は、SQL の書く・直すにだけ置けます';
  }
  if (blank(k.setup_sql_2)) return '2つ目のデータがありません';
  if (!none(k.check_sql) && blank(k.check_sql)) return '確かめる SQL が空です';
  return expectedOk(k.expected_1, k.expected_2) ? null : '期待する結果の形が正しくありません（行の配列が2つ。値は文字か null。列の数は同じ。両方とも0行にはしない）';
}

// 正しければ null、違えば「どの問題：何が」の文
export function checkProblems(data) {
  if (!isObject(data)) return 'JSON のオブジェクトではありません';
  for (const k of ['problems', 'keys', 'intros', 'rules']) if (!Array.isArray(data[k])) return `${k} の配列がありません`;
  if (data.problems.length === 0) return 'problems が空です';
  const problems = new Map();
  for (const p of data.problems) {
    const bad = problemError(p);
    if (bad) return `${p?.id ?? '?'}：${bad}`;
    problems.set(p.id, p);
  }
  for (const k of data.keys) {
    const p = problems.get(k?.problem_id);
    const bad = p ? keyError(k, p) : '問題がありません';
    if (bad) return `${k?.problem_id ?? '?'}：${bad}`;
  }
  for (const i of data.intros) if (!partsOk(i?.body)) return `${i?.unit_id ?? '?'} の${i?.set_no ?? '?'}組目の「表とデータ・答え方」：部品の形が正しくありません`;
  for (const r of data.rules) if (!partsOk(r?.body)) return `${r?.course_id ?? '?'} の決まり：部品の形が正しくありません`;
  return null;
}
