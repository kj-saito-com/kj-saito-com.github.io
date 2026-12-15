// 受講者の記号（段2 §3.1 の enrollments_assign_code と同じ形）。DOM を使わない
// 番号 n → 'T' + （100 未満は2桁に0で埋める、それ以上はそのまま）

export function traineeCode(n) {
  if (!Number.isInteger(n) || n < 1) throw new RangeError('番号は1以上の整数です');
  return 'T' + (n < 100 ? String(n).padStart(2, '0') : String(n));
}

// 次に振られる番号（programs.next_trainee_no）から、count 人を登録したときの記号の範囲の文を作る
export function enrollPreview(nextNo, count) {
  if (!Number.isInteger(count) || count < 1) throw new RangeError('登録する人がいません');
  const first = traineeCode(nextNo);
  if (count === 1) return `この人に ${first} を振ります`;
  return `この順で ${first}〜${traineeCode(nextNo + count - 1)} を振ります`;
}
