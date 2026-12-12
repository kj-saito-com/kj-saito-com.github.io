// 読み込みの補助（DOM を使わない。node --test で確かめる）

// PostgREST が1回に返す行の数には上限がある（手元の config.toml の max_rows は 1000）。
// 全件を、ページに分けて読む（Codex の指摘 P2-1 の後の決定1）。並びが決まるように、最後に key（既定は id）で並べる。
// 1ページの行が上限より少なく返っても、count（全件の数）に届くまで読み進める
export const PAGE = 1000;

export async function selectAll(client, table, columns, build = (q) => q, key = 'id') {
  const rows = [];
  let total = null;
  for (;;) {
    const q = build(client.from(table).select(columns, { count: 'exact' })).order(key).range(rows.length, rows.length + PAGE - 1);
    const { data, error, count } = await q;
    if (error) throw error;
    if (typeof count === 'number') total = count;
    rows.push(...data);
    if (data.length === 0 || total === null || rows.length >= total) return rows;
  }
}

// 最後に始めた読み込みだけを画面に出す（古い応答は捨てる。Codex の指摘 P2-2 の後の決定2）。
//   const next = latestOnly();
//   async function render() { const isLatest = next(); const rows = await ...; if (!isLatest()) return; ... }
export function latestOnly() {
  let n = 0;
  return () => {
    const mine = ++n;
    return () => mine === n;
  };
}
