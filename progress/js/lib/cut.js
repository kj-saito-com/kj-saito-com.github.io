// 文字の切り詰め（仕様/段3b_診断と提出.md §5.3・§5.4）。DOM を使わない。Worker と画面の両方で使う
// 文字（コードポイント）の数で切る。絵文字の途中で切ると、不正な文字列になって DB に記録できない（Codex の指摘 P2-7）
export function cut(v, limit) {
  if (typeof v !== 'string' || v.length <= limit) return v;
  const head = Array.from(v.slice(0, limit * 2 + 2));   // 長い値の全部は開かない。limit 文字より長いかは、これで分かる
  return head.length > limit ? `${head.slice(0, limit).join('')}…` : v;
}
