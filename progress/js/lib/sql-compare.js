// SQL の結果を期待する結果と比べる（仕様/診断の問題の形_SQLとテスト基礎.md §1.4「比べ方」）。DOM を使わない。講師の画面の本体で使う
// 値は PostgreSQL が返した文字のまま（NULL は null）。列の名前は比べない
import { cut } from './cut.js';

const DECIMAL_TYPES = new Set([700, 701, 1700]);   // float4・float8・numeric
const DETAIL_ROWS = 5;
const DETAIL_VALUE = 200;

// 小数は数として比べる（80 と 80.0 は同じ）。形をそろえられないものは文字のまま
function normalize(v, type) {
  if (v === null || !DECIMAL_TYPES.has(type) || !/^-?\d+(\.\d+)?$/.test(v)) return v;
  const s = v.includes('.') ? v.replace(/0+$/, '').replace(/\.$/, '') : v;
  return s === '-0' ? '0' : s;
}

const cutRow = (r) => r.map((v) => cut(v, DETAIL_VALUE));

// 期待する列の数。0行のときは、もう一方のデータの期待する結果から決める（同じ SQL なので列は同じ）
export function expectedColumns(key) {
  return (key.expected_1[0] ?? key.expected_2[0])?.length ?? null;
}

// result：Worker の結果1つ（{ rows, types, total }）。expected：行の配列。ordered：行の順番も見るか。columns：期待する列の数
// 戻り値：合えば null、違えば { reason, missing, extra, ... }（missing＝期待にだけある行、extra＝結果にだけある行。5行まで）
export function compareResult(result, expected, ordered, columns = expected[0]?.length ?? null) {
  if (result.total > result.rows.length) return { reason: 'too_many', actual_rows: result.total, expected_rows: expected.length };
  if (columns !== null && result.types.length !== columns) return { reason: 'columns', actual_columns: result.types.length, expected_columns: columns };
  const key = (row) => JSON.stringify(row.map((v, i) => normalize(v, result.types[i])));
  const a = result.rows.map(key);
  const e = expected.map(key);
  const left = new Map();
  for (const k of e) left.set(k, (left.get(k) ?? 0) + 1);
  const extra = [];
  a.forEach((k, i) => {
    if (left.get(k) > 0) left.set(k, left.get(k) - 1);
    else extra.push(cutRow(result.rows[i]));
  });
  const missing = [];
  e.forEach((k, i) => {
    if (left.get(k) > 0) { left.set(k, left.get(k) - 1); missing.push(cutRow(expected[i])); }
  });
  if (extra.length || missing.length) {
    return {
      reason: 'rows', actual_rows: a.length, expected_rows: e.length,
      missing: missing.slice(0, DETAIL_ROWS), extra: extra.slice(0, DETAIL_ROWS),
    };
  }
  if (ordered && a.some((k, i) => k !== e[i])) return { reason: 'order', actual: result.rows.slice(0, DETAIL_ROWS).map(cutRow) };
  return null;
}

// Worker の答え（sql-runner.js の runSql の戻り値）を、記録する形（result と detail）にする
export function judgeRun(run, expected, ordered, columns) {
  if (run.type === 'timeout') return { result: 'timeout', detail: { reason: 'timeout' } };
  if (run.type === 'too_large') return { result: 'mismatch', detail: { reason: 'too_large' } };   // 比べていない。自動の「可」にせず、講師が見る
  if (run.type === 'error') return { result: 'error', detail: { reason: 'error', code: run.code, message: cut(run.message, DETAIL_VALUE) } };
  if (run.results.length !== 1) return { result: 'mismatch', detail: { reason: 'no_rows_returned' } };
  const diff = compareResult(run.results[0], expected, ordered, columns);
  return diff ? { result: 'mismatch', detail: diff } : { result: 'match', detail: null };
}
