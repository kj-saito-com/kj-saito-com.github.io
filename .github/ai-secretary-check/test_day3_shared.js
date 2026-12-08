// 第3回の教材用の操作画面で、確定した予定と操作履歴を、タブの間で上書きしないことを確かめる。
// 2つのタブ（createTab を2つ）が、1つの保存先（localStorage の代わり）と、1つの排他（Web Locks の代わり）を共有する。
// 実行：node --test .github/ai-secretary-check/test_day3_shared.js
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const D3 = require(path.join(__dirname, '..', '..', 'ai_secretary', 'assets', 'js', 'day3-shared.js'));

const KEY = 'ai_secretary:sim:day3';

function fakeStorage(initial) {
  const map = new Map(initial ? [[KEY, initial]] : []);
  return {
    failWrites: 0,  // この回数だけ、書き込みに失敗する
    getItem(k) { return map.has(k) ? map.get(k) : null; },
    setItem(k, v) {
      if (this.failWrites > 0) { this.failWrites -= 1; throw new Error('QuotaExceededError'); }
      map.set(k, String(v));
    },
    saved() { return JSON.parse(map.get(KEY)); },
  };
}

// Web Locks の代わり：渡された関数を、1つずつ順番に動かす
function fakeLock() {
  let tail = Promise.resolve();
  return (fn) => {
    const r = tail.then(fn);
    tail = r.catch(() => {});
    return r;
  };
}

function twoTabs(storage) {
  const store = D3.makeStore(storage, KEY);
  const lock = fakeLock();
  return [D3.createTab(store, lock), D3.createTab(store, lock)];
}

test('A で確定した 16:00 を、古い B の「変更案を出す」が 15:00 に戻さない', async () => {
  const storage = fakeStorage();
  const [a, b] = twoTabs(storage);  // どちらも 15:00 で開いた
  assert.equal(b.view().saved, '15:00');
  await a.run('propose');
  await a.run('approve');
  assert.equal(storage.saved().saved, '16:00');

  const res = await b.run('propose');  // B の画面は 15:00 のまま
  assert.match(res.log, /変える必要がありません/);
  assert.equal(storage.saved().saved, '16:00');
  assert.equal(b.view().saved, '16:00');
  // 開き直しても 16:00
  const reopened = D3.createTab(D3.makeStore(storage, KEY), fakeLock());
  assert.equal(reopened.view().saved, '16:00');
});

test('両方のタブで 15:00 の変更案を作り、A が確定したあと、B の取り消しも予定と A の履歴を残す', async () => {
  const storage = fakeStorage();
  const [a, b] = twoTabs(storage);
  await a.run('propose');
  await b.run('propose');
  await a.run('approve');
  await b.run('cancel');
  const s = storage.saved();
  assert.equal(s.saved, '16:00');
  const results = s.ops.map((o) => o.result);
  assert.ok(results.includes('保存成功'), 'A の保存成功の行が残っている');
  assert.ok(results.includes('取り消し。保存していない'));
  assert.equal(s.ops.length, 5);  // A の案・B の案・A の確定（2行）・B の取り消し
});

test('古い変更案を確定すると、競合として保存せず、いまの予定と作り直しの案内を出す', async () => {
  const storage = fakeStorage();
  const [a, b] = twoTabs(storage);
  await a.run('propose');
  await b.run('propose');
  await a.run('approve');
  const revAfterA = storage.saved().rev;
  const res = await b.run('approve');
  assert.equal(res.conflict, true);
  assert.match(res.log, /いまの予定は 16:00/);
  assert.match(res.log, /作り直して/);
  assert.equal(b.tab.proposal.status, '保存しなかった（予定が変わっていた）');
  const s = storage.saved();
  assert.equal(s.saved, '16:00');
  assert.equal(s.rev, revAfterA);
  assert.equal(s.ops.at(-1).result, '保存しなかった：変更案を作ったあとに、確定した予定が変わっていた');
  assert.equal(s.ops.at(-1).saved, '16:00');
});

test('時刻が一度変わって元に戻っても（16:00 で確定 → 演習開始状態の 15:00）、古い案は確定できない', async () => {
  const storage = fakeStorage();
  const [a, b] = twoTabs(storage);
  await b.run('propose');  // 15:00 のときの案
  await a.run('propose');
  await a.run('approve');  // 16:00
  await a.run('reset');    // 15:00 に戻る（版は新しい）
  assert.equal(storage.saved().saved, '15:00');
  const res = await b.run('approve');
  assert.equal(res.conflict, true);
  assert.equal(storage.saved().saved, '15:00');
});

test('ほぼ同時に確定しても、保存成功は一方だけで、もう一方は競合になる', async () => {
  const storage = fakeStorage();
  const [a, b] = twoTabs(storage);
  await a.run('propose');
  await b.run('propose');
  const [ra, rb] = await Promise.all([a.run('approve'), b.run('approve')]);
  assert.equal([ra, rb].filter((r) => r.saved).length, 1);
  assert.equal([ra, rb].filter((r) => r.conflict).length, 1);
  const s = storage.saved();
  assert.equal(s.saved, '16:00');
  assert.equal(s.ops.filter((o) => o.result === '保存成功').length, 1);
  assert.equal(s.ops.length, 6);  // 2つの案・2つの確定（各2行）。どちらの履歴も消えていない
});

test('Web Locks が使えないときは、確定を保存しない（成功と表示しない）', async () => {
  const storage = fakeStorage();
  const tab = D3.createTab(D3.makeStore(storage, KEY), null);
  await tab.run('propose');
  const res = await tab.run('approve');
  assert.notEqual(res.saved, true);
  assert.match(res.log, /保存しませんでした/);
  assert.equal(storage.saved().saved, '15:00');
});

test('1つのタブで、ふつうに確定すると 16:00 が残る', async () => {
  const storage = fakeStorage();
  const tab = D3.createTab(D3.makeStore(storage, KEY), fakeLock());
  await tab.run('propose');
  const res = await tab.run('approve');
  assert.equal(res.saved, true);
  assert.equal(tab.tab.proposal.status, '保存成功');
  const reopened = D3.createTab(D3.makeStore(storage, KEY), fakeLock());
  assert.equal(reopened.view().saved, '16:00');
  assert.equal(reopened.view().ops.at(-1).saved, '16:00');
});

test('確定のときだけ保存に失敗 → 書けるようになって別の操作 → 開き直す、で 15:00 と履歴がそろう', async () => {
  const storage = fakeStorage();
  const tab = D3.createTab(D3.makeStore(storage, KEY), fakeLock());
  await tab.run('propose');
  storage.failWrites = 1;
  const res = await tab.run('approve');
  assert.match(res.log, /保存に失敗しました/);
  assert.equal(tab.tab.proposal.status, '保存失敗');
  assert.equal(tab.view().saved, '15:00');
  assert.equal(tab.view().ops.at(-1).result, '保存失敗（このブラウザの保存先に書き込めなかった）');
  assert.equal(tab.view().ops.at(-1).saved, '15:00');

  await tab.run('propose');  // 書けるようになってから、別の操作
  const reopened = D3.createTab(D3.makeStore(storage, KEY), fakeLock());
  const v = reopened.view();
  assert.equal(v.saved, '15:00');
  assert.deepEqual(v.ops.map((o) => o.result), [
    '確認待ち。保存していない',
    '確定の操作を受け付けた',
    '保存失敗（このブラウザの保存先に書き込めなかった）',
    '確認待ち。保存していない',
  ]);
  assert.ok(v.ops.every((o) => o.saved === '15:00'));
  assert.deepEqual(v.ops.map((o) => o.at), ['金曜 22:15', '金曜 22:16', '金曜 22:17', '金曜 22:18']);
});

test('前の版で保存したデータ（変更案も保存先に置いていた形）を読める', async () => {
  const old = JSON.stringify({
    saved: '15:00',
    proposal: { before: '15:00', after: '16:00', status: '確認待ち' },
    ops: [{ at: '金曜 22:15', actor: '秘書（モデル）', action: '変更案を出す（集合 15:00 → 16:00）', result: '確認待ち。保存していない', saved: '15:00' }],
    minute: 16,
    unsaved: true,
  });
  const storage = fakeStorage(old);
  const tab = D3.createTab(D3.makeStore(storage, KEY), fakeLock());
  assert.equal(tab.view().saved, '15:00');
  assert.equal(tab.view().ops.length, 1);
  assert.equal(tab.tab.proposal.status, '確認待ち');
  const res = await tab.run('approve');  // 前の版で作った案も、予定が変わっていなければ確定できる
  assert.equal(res.saved, true);
  const s = storage.saved();
  assert.equal(s.v, 2);
  assert.equal(s.saved, '16:00');
  assert.equal(s.proposal, undefined);  // 変更案は、もう保存先に置かない
  assert.equal(s.ops.length, 3);
  assert.equal(s.ops[1].at, '金曜 22:16');
});

test('壊れたデータや、データがないときは、演習開始状態から始める', () => {
  for (const raw of [null, '{', '"x"', 'null']) {
    const tab = D3.createTab(D3.makeStore(fakeStorage(raw), KEY), fakeLock());
    assert.equal(tab.view().saved, '15:00');
    assert.deepEqual(tab.view().ops, []);
  }
});
