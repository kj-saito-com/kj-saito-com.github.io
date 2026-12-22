// SQL の問題を動かす Worker（仕様/段3b_診断と提出.md §5.2〜§5.4）。PGlite の読み込みと SQL の実行だけをする。
// 受け取ってよいのは、用意の SQL・実行する SQL・行の上限・確かめる SQL だけ。
// トークン・模範の解答・期待する結果・人の情報は受け取らない（検査は check_site.py と e2e）。1つの Worker は1回だけ使う
import { PGlite, protocol, parse } from './vendor/pglite/index.js';
import { cut } from './lib/cut.js';

const SHOW_VALUE = 200;          // 受講者に見せるとき、1つの値の文字数の上限（仕様 §5.3）
const COMPARE_VALUE = 10000;     // 講師が比べるとき、1つの値の文字数の上限（§5.4）
const RESULT_BYTES = 5_000_000;  // 1回の実行で PostgreSQL から受け取る量の上限（§5.4）。超えたら、そこで受け取るのをやめる
// どの型も、PostgreSQL が返した文字のまま受け取る
const raw = new Proxy({}, { get: () => (v) => v, has: () => true });
const OPTIONS = { rowMode: 'array', parsers: raw };
const { serialize, Parser } = protocol;

class TooLarge extends Error {}

// 1文だけ（PGlite の query と同じ形。2文あると 42601）
function single(sql) {
  const messages = [serialize.parse({ text: sql }), serialize.bind(), serialize.describe({ type: 'P' }), serialize.execute(), serialize.sync()];
  const all = new Uint8Array(messages.reduce((n, m) => n + m.length, 0));
  let at = 0;
  for (const m of messages) { all.set(m, at); at += m.length; }
  return all;
}

// 結果を全部ためてから数えるとメモリを使い切るので、届いた分から数えて、上限を超えたら止める（Codex の指摘 P1-3）
async function run(db, message) {
  const chunks = [];
  let bytes = 0;
  const onRawData = (c) => {
    bytes += c.length;
    if (bytes > RESULT_BYTES) throw new TooLarge();   // 実行を止めるため。PGlite の中で消えて「0行」に見えるので、下でもう一度見る
    chunks.push(c.slice());
  };
  try {
    await db.execProtocolRawStream(message, { onRawData });
  } finally {
    if (bytes > RESULT_BYTES) throw new TooLarge();
  }
  const messages = [];
  const parser = new Parser();
  for (const c of chunks) parser.parse(c, (m) => messages.push(m));
  const error = messages.find((m) => m.name === 'error');
  if (error) throw error;
  return parse.parseResults(messages, {}, OPTIONS);
}

// 上限を超えた行は渡さず、数だけを返す。比べるときは、長すぎる値があれば比べない
function pack(result, maxRows, show, name = null) {
  let rows = result.rows.slice(0, maxRows);
  if (show) rows = rows.map((r) => r.map((v) => cut(v, SHOW_VALUE)));
  else if (rows.some((r) => r.some((v) => v !== null && v.length > COMPARE_VALUE))) throw new TooLarge();
  return {
    name,
    columns: result.fields.map((f) => cut(f.name, SHOW_VALUE)),
    types: result.fields.map((f) => f.dataTypeID),
    rows,
    total: result.rows.length,
  };
}

self.addEventListener('message', async ({ data }) => {
  const { mode, setup, sql, check, maxRows } = data;
  try {
    const db = await PGlite.create();
    await db.exec(setup);
    self.postMessage({ type: 'ready' });   // 実行の時間切れは、ここから数える
    const show = mode !== 'compare';
    // run：読むの問題（複数の文でもよい）。answer・compare：書く・直す（1文だけ）
    const results = await run(db, mode === 'run' ? serialize.query(sql) : single(sql));
    const out = check ? await run(db, single(check)) : results;
    const tables = [];
    if (show && results.some((r) => r.fields.length === 0 || r.affectedRows > 0)) {
      // 更新系：実行した後の表の中身
      const [names] = await run(db, single("select quote_ident(tablename) from pg_tables where schemaname = 'public' order by 1"));
      for (const [name] of names.rows) tables.push(pack((await run(db, single(`select * from ${name} order by 1`)))[0], maxRows, show, name));
    }
    self.postMessage({
      type: 'done',
      results: out.filter((r) => r.fields.length > 0).map((r) => pack(r, maxRows, show)),
      tables,
    });
  } catch (e) {
    if (e instanceof TooLarge) self.postMessage({ type: 'too_large' });
    else self.postMessage({ type: 'error', code: String(e?.code ?? ''), message: cut(String(e?.message ?? e), 500) });
  }
});
