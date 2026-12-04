// ブラウザに配るファイルを作る（ビルド）
//
// 使い方（演習のフォルダで）：node web/build.mjs
//
// web/src の JavaScript を読み、process.env.名前 と書いてあるところを、
// 「いまの環境変数の値」に置き換えて、web/dist に書き出す。
// 実際のビルドの道具も、ブラウザ向けのファイルの中の環境変数を、このように値で置き換えるものが多い。
import { mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';

const src = new URL('./src/', import.meta.url);
const dist = new URL('./dist/', import.meta.url);
rmSync(dist, { recursive: true, force: true });
mkdirSync(dist);

for (const name of readdirSync(src)) {
  const used = [];
  const code = readFileSync(new URL(name, src), 'utf8').replace(/process\.env\.(\w+)/g, (_, key) => {
    used.push(key);
    return JSON.stringify(process.env[key] ?? '');
  });
  writeFileSync(new URL(name, dist), code);
  console.log(`web/dist/${name} を作りました（値に置き換えた環境変数：${[...new Set(used)].join('、') || 'なし'}）`);
}
