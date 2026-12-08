// 第3回の教材用の操作画面で、演習の状態をタブごとに保存し、同じタブで再読み込みすると戻ることを確かめる。
// タブ1つに、sessionStorage の代わり（fakeStorage）を1つ渡す。再読み込みは、同じ保存先で createSim を作り直すこと。
// 実行：node --test .github/ai-secretary-check/test_day3_sim.js
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const D3 = require(path.join(__dirname, '..', '..', 'ai_secretary', 'assets', 'js', 'day3-sim.js'));

const KEY = 'ai_secretary:sim:day3';

function fakeStorage(initial) {
  const map = new Map(initial ? [[KEY, initial]] : []);
  return {
    broken: false,  // true の間は、書き込みに失敗する（保存先がいっぱい、など）
    getItem(k) { return map.has(k) ? map.get(k) : null; },
    setItem(k, v) {
      if (this.broken) throw new Error('QuotaExceededError');
      map.set(k, String(v));
    },
    removeItem(k) { map.delete(k); },
    saved() { return JSON.parse(map.get(KEY)); },
  };
}

const open = (storage) => D3.createSim(storage, KEY);
const results = (v) => v.ops.map((o) => o.result);

test('ふつうに確定して、同じタブで再読み込みすると、予定・変更案・操作履歴が 16:00 の確定と一致する', () => {
  const storage = fakeStorage();
  const tab = open(storage);
  assert.equal(tab.view().saved, '15:00');
  tab.run('propose');
  const res = tab.run('approve');
  assert.equal(res.written, true);
  const reloaded = open(storage).view();
  assert.equal(reloaded.saved, '16:00');
  assert.deepEqual(reloaded.proposal, { before: '15:00', after: '16:00', status: '保存成功' });
  assert.deepEqual(results(reloaded), ['確認待ち。保存していない', '確定の操作を受け付けた', '保存成功']);
  assert.equal(reloaded.ops[2].saved, '16:00');
  assert.deepEqual(reloaded, tab.view());
});

test('教材用の保存失敗を再現して確定すると、予定は 15:00 のままで、変更案と履歴に失敗が出る', () => {
  const storage = fakeStorage();
  const tab = open(storage);
  tab.run('propose');
  tab.run('approve', { fail: true });
  const v = open(storage).view();
  assert.equal(v.saved, '15:00');
  assert.equal(v.proposal.status, '保存失敗');
  assert.match(v.ops[2].result, /保存失敗（教材用の再現/);
});

test('確定のときだけ保存先に書き込めないと保存失敗になり、書けるようになって別の操作をしても 16:00 は保存されない', () => {
  const storage = fakeStorage();
  const tab = open(storage);
  tab.run('propose');
  storage.broken = true;
  const res = tab.run('approve');
  assert.equal(res.written, false);
  assert.match(res.log, /保存に失敗しました/);
  let v = tab.view();
  assert.equal(v.saved, '15:00');
  assert.equal(v.proposal.status, '保存失敗');
  assert.equal(v.ops[2].result, '保存失敗（このブラウザの保存先に書き込めなかった）');
  assert.equal(v.ops[2].saved, '15:00');

  storage.broken = false;  // 保存を再開して、別の操作（もう一度、変更案を出してもらう）
  assert.equal(tab.run('propose').written, true);
  v = open(storage).view();
  assert.equal(v.saved, '15:00');
  assert.equal(v.proposal.status, '確認待ち');
  assert.deepEqual(results(v), ['確認待ち。保存していない', '確定の操作を受け付けた',
    '保存失敗（このブラウザの保存先に書き込めなかった）', '確認待ち。保存していない']);
  assert.ok(v.ops.every((o) => o.saved === '15:00'));
});

test('2つのタブは別々：片方で確定・リセットしても、もう片方の予定・変更案・履歴は変わらない', () => {
  const sa = fakeStorage(), sb = fakeStorage();  // sessionStorage はタブごとに別
  const a = open(sa), b = open(sb);
  b.run('propose');
  const before = b.view();
  a.run('propose');
  a.run('approve');
  assert.equal(open(sa).view().saved, '16:00');
  assert.deepEqual(open(sb).view(), before);
  assert.deepEqual(b.view(), before);
  a.run('reset');
  assert.deepEqual(open(sa).view(), D3.initial());
  assert.deepEqual(open(sb).view(), before);
  // B は自分の変更案を、そのまま確定できる
  b.run('approve');
  assert.equal(open(sb).view().saved, '16:00');
  assert.deepEqual(open(sa).view(), D3.initial());
});

test('リセットすると、そのタブは演習開始状態になり、再読み込みしても同じ', () => {
  const storage = fakeStorage();
  const tab = open(storage);
  tab.run('propose');
  tab.run('approve');
  tab.run('reset');
  assert.deepEqual(open(storage).view(), D3.initial());
});

test('取り消しても、予定は変わらない。確認待ちがないときの確定・取り消しは、何も保存しない', () => {
  const storage = fakeStorage();
  const tab = open(storage);
  assert.equal(tab.run('approve').written, null);
  assert.equal(tab.run('cancel').written, null);
  assert.equal(storage.getItem(KEY), null);
  tab.run('propose');
  tab.run('cancel');
  const v = open(storage).view();
  assert.equal(v.saved, '15:00');
  assert.equal(v.proposal.status, '取り消し');
});

test('ブラウザの保存機能が使えないと、保存できないと分かり、確定は保存失敗になる', () => {
  const blocked = {
    getItem() { throw new Error('SecurityError'); },
    setItem() { throw new Error('SecurityError'); },
    removeItem() { throw new Error('SecurityError'); },
  };
  for (const storage of [null, blocked]) {
    const tab = open(storage);
    assert.equal(tab.available(), false);
    assert.doesNotMatch(tab.run('propose').log, /最後に保存できた状態/);
    assert.match(tab.run('approve').log, /保存に失敗しました/);
    assert.equal(tab.view().saved, '15:00');
    assert.equal(tab.view().proposal.status, '保存失敗');
    // 教材用の保存失敗の再現も試せる
    tab.run('propose');
    tab.run('approve', { fail: true });
    assert.match(tab.view().ops.at(-1).result, /教材用の再現/);
  }
});

test('リセットを保存できなかったときは何も戻さず、そのあとの確定・取り消しも保存先の 16:00 と食い違わない', () => {
  const storage = fakeStorage();
  const tab = open(storage);
  tab.run('propose');
  tab.run('approve');
  const before = tab.view();
  storage.broken = true;
  const res = tab.run('reset');
  assert.equal(res.written, false);
  assert.equal(res.kept, true);
  assert.match(res.log, /演習開始状態に戻しませんでした/);
  assert.deepEqual(tab.view(), before);  // 画面・変更案・操作履歴は 16:00 の確定のまま
  // 書けないまま、もう一度頼む：16:00 なので変更案は出ない（15:00 だと伝えない）
  assert.match(tab.run('propose').log, /変える必要がありません/);
  storage.broken = false;
  assert.equal(tab.run('cancel').written, null);
  const v = open(storage).view();
  assert.equal(v.saved, '16:00');
  assert.deepEqual(v, tab.view());
  assert.ok(v.ops.every((o) => o.saved === '15:00' || o.result === '保存成功'));
});

test('開いたときだけ書けず、そのあと書けるようになったら、保存できるものとして扱い、リセットの失敗で 15:00 を保存しない', () => {
  const storage = fakeStorage();
  storage.broken = true;  // 開いたときの試し書きだけ失敗する
  const tab = open(storage);
  assert.equal(tab.available(), false);
  storage.broken = false;
  tab.run('propose');
  assert.equal(tab.run('approve').written, true);
  assert.equal(tab.available(), true);
  storage.broken = true;
  const res = tab.run('reset');
  assert.equal(res.kept, true);
  assert.equal(tab.view().saved, '16:00');
  storage.broken = false;
  tab.run('propose');  // 次の書き込み（16:00 なので変更案は出ず、書かない）
  tab.run('cancel');
  assert.equal(open(storage).view().saved, '16:00');
  assert.deepEqual(open(storage).view(), tab.view());
});

test('保存機能が使えないブラウザでは、リセットはこの画面の中で戻す', () => {
  const tab = open(null);
  tab.run('propose');
  tab.run('approve', { fail: true });
  const res = tab.run('reset');
  assert.equal(res.kept, undefined);
  assert.deepEqual(tab.view(), D3.initial());
});

test('壊れた保存内容は、演習開始状態として読む', () => {
  for (const raw of ['{', 'null', '{"saved":"16:00"}', '[]']) {
    assert.deepEqual(open(fakeStorage(raw)).view(), D3.initial());
  }
});
