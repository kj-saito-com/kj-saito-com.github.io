// ブラウザに配るファイルを作る（ビルド）
//
// 使い方（演習のフォルダで）：
//   node web/build.mjs     帯のファイルだけを作る
//   node web/build.mjs a   帯のファイルと、品名の候補の案Aを作る
//   node web/build.mjs b   帯のファイルと、品名の候補の案Bを作る
//
// 前に作った web/dist を消してから、web/src の JavaScript を読み、process.env.名前 と書いてあるところを、
// 「いまの環境変数の値」に置き換えて、web/dist に書き出す。
// 実際のビルドの道具にも、ブラウザ向けのファイルの中の環境変数を、このように値で置き換えるものがある。
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';

const plan = process.argv[2];
if (![undefined, 'a', 'b'].includes(plan)) {
  console.error('使い方：node web/build.mjs のあとに、何も付けないか、a か b を付けます');
  process.exit(1);
}
const names = ['env-label.js', ...(plan ? [`suggest-${plan}.js`] : [])];

const src = new URL('./src/', import.meta.url);
const dist = new URL('./dist/', import.meta.url);
rmSync(dist, { recursive: true, force: true });
mkdirSync(dist);

for (const name of names) {
  const used = [];
  const code = readFileSync(new URL(name, src), 'utf8').replace(/process\.env\.(\w+)/g, (_, key) => {
    used.push(key);
    return JSON.stringify(process.env[key] ?? '');
  });
  writeFileSync(new URL(name, dist), code);
  console.log(`web/dist/${name} を作りました（値に置き換えた環境変数：${used.join('、') || 'なし'}）`);
}
