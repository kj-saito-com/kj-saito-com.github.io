/* 第3回の教材用の操作画面：確定した予定と操作履歴を、同じブラウザのタブの間で共有する部分。
   - 保存先（localStorage）には、確定した予定・その版（rev）・操作履歴だけを置く。変更案は、タブごとに持つ
   - 操作のたびに、保存先の最新の状態を読み、その操作の分だけを足して書く（古いタブの状態を丸ごと書き戻さない）
   - 確定は、変更案を作ったときの版と、保存先のいまの版が同じときだけ保存する（時刻が戻っていても、版は戻らない）
   - 読む・確かめる・書くを、タブの間で一続きにする（Web Locks API。使えないブラウザでは、確定を保存しない）
   画面を動かす部分は lab.js の day3。この部分は、.github/ai-secretary-check/test_day3_shared.js で確かめる。 */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.AISecretaryDay3 = api;
})(this, function () {
  'use strict';

  var USER = 'あなた（主催者）', MODEL = '秘書（モデル）', APP = '秘書アプリ';
  var START = '15:00', AFTER = '16:00', FIRST_MINUTE = 15;
  var LOCK_NAME = 'ai_secretary:sim:day3';

  function newRev() { return 'r' + Date.now().toString(36) + Math.random().toString(36).slice(2, 10); }
  function initial(rev) { return { v: 2, saved: START, rev: rev || 'start', ops: [], minute: FIRST_MINUTE }; }
  function clone(x) { return JSON.parse(JSON.stringify(x)); }

  /* 保存先の文字列を、共有の状態にする。前の版の形（変更案も保存先に置いていた）も読む */
  function parse(raw) {
    var d = null;
    if (raw !== null && raw !== undefined) {
      try { d = JSON.parse(raw); } catch (e) { d = null; }
    }
    if (!d || typeof d !== 'object') return { shared: initial(), legacyProposal: null };
    var shared = {
      v: 2,
      saved: typeof d.saved === 'string' ? d.saved : START,
      rev: d.v === 2 && typeof d.rev === 'string' ? d.rev : 'legacy',
      ops: Array.isArray(d.ops) ? d.ops : [],
      minute: typeof d.minute === 'number' ? d.minute : FIRST_MINUTE
    };
    var p = d.v !== 2 && d.proposal && typeof d.proposal === 'object' ? d.proposal : null;
    var legacyProposal = p ? { before: p.before, after: p.after, status: p.status, base: shared.rev } : null;
    return { shared: shared, legacyProposal: legacyProposal };
  }

  /* 保存先。読めないときは null、書けないときは false を返す */
  function makeStore(storage, key) {
    return {
      read: function () {
        var raw;
        try { raw = storage.getItem(key); } catch (e) { return null; }
        return parse(raw);
      },
      write: function (shared) {
        try { storage.setItem(key, JSON.stringify(shared)); return true; } catch (e) { return false; }
      }
    };
  }

  /* 1つの操作を、最新の共有の状態 s（写し）と、このタブの状態 tab に当てはめる */
  function apply(act, s, tab, opts) {
    var ops = [];
    function op(actor, action, result) {
      var o = { at: '金曜 22:' + String(s.minute).padStart(2, '0'), actor: actor, action: action, result: result, saved: s.saved };
      s.ops.push(o);
      ops.push(o);
      s.minute += 1;
      return o;
    }
    var p = tab.proposal;
    var pending = p && p.status === '確認待ち';

    if (act === 'propose') {
      if (pending) return { log: '確認待ちの変更案があります。確定するか、取り消してください。', write: false, ops: ops };
      if (s.saved === AFTER) return { log: 'いまの予定も 16:00 なので、変える必要がありません。最初から試すときは「演習開始状態に戻す」を押します。', write: false, ops: ops };
      tab.proposal = { before: s.saved, after: AFTER, status: '確認待ち', base: s.rev };
      op(MODEL, '変更案を出す（集合 ' + s.saved + ' → ' + AFTER + '）', '確認待ち。保存していない');
      return { log: '秘書が変更案を出しました。まだ保存はしていません。確定するか、取り消すかを選びます。', write: true, ops: ops };
    }
    if (act === 'cancel') {
      if (!pending) return { log: '確認待ちの変更案はありません。', write: false, ops: ops };
      p.status = '取り消し';
      op(USER, '変更案を取り消す（集合 ' + p.before + ' → ' + p.after + '）', '取り消し。保存していない');
      return { log: '取り消しました。保存されている値は ' + s.saved + ' のままです。', write: true, ops: ops };
    }
    if (act === 'approve') {
      if (!pending) return { log: '確認待ちの変更案はありません。', write: false, ops: ops };
      op(USER, '変更案を確定する（集合 ' + p.before + ' → ' + p.after + '）', '確定の操作を受け付けた');
      if (!opts.locked) {
        p.status = '保存しなかった';
        op(APP, '予定を保存する（集合 ' + p.after + '）', '保存しなかった（このブラウザでは、ほかのタブと順番に確定できない）');
        return { log: 'このブラウザでは、ほかのタブと順番に確定する仕組み（Web Locks）が使えないので、保存しませんでした。保存されている値は ' + s.saved + ' のままです。', write: true, ops: ops };
      }
      if (p.base !== s.rev) {
        p.status = '保存しなかった（予定が変わっていた）';
        op(APP, '予定を保存する（集合 ' + p.after + '）', '保存しなかった：変更案を作ったあとに、確定した予定が変わっていた');
        return { log: 'この変更案を作ったあとに、確定した予定が変わっていました（ほかのタブでの確定や、演習開始状態に戻したなど）。いまの予定は ' + s.saved + ' です。保存はしていません。いまの予定を確かめてから、変更案を作り直してください。', write: true, ops: ops, conflict: true };
      }
      if (opts.fail) {
        p.status = '保存失敗';
        op(APP, '予定を保存する（集合 ' + p.after + '）', '保存失敗（教材用の再現：保存先に書き込めなかった）');
        return { log: '保存に失敗しました（教材用の再現）。保存されている値は ' + s.saved + ' のままです。', write: true, ops: ops };
      }
      var before = { saved: s.saved, rev: s.rev };
      s.saved = p.after;
      s.rev = newRev();
      p.status = '保存成功';
      var last = op(APP, '予定を保存する（集合 ' + p.after + '）', '保存成功');
      return { log: '保存しました。保存されている値は ' + s.saved + ' です。', write: true, ops: ops, saved: true, before: before, last: last };
    }
    throw new Error('知らない操作：' + act);
  }

  /* 1つのタブ。store は保存先、lock は「関数を、ほかのタブと順番に動かして Promise を返す」もの（使えなければ null） */
  function createTab(store, lock, tabState) {
    var got = store.read();
    var tab = tabState || { proposal: null, unsynced: [], minute: 0 };
    if (!tab.unsynced) tab.unsynced = [];
    if (!tabState && got && got.legacyProposal) tab.proposal = got.legacyProposal;
    var cache = got ? got.shared : initial();  /* 最後に読めた・書けた共有の状態 */

    function view() {
      var v = clone(cache);
      v.ops = v.ops.concat(tab.unsynced);
      return v;
    }

    /* 保存先から読み直す（ほかのタブが書いたとき） */
    function refresh() {
      var g = store.read();
      if (g) cache = g.shared;
      return view();
    }

    function body(act, opts) {
      var g = store.read();
      var fresh = g ? g.shared : clone(cache);  /* 読めないときは、手元の値で進める */
      cache = clone(fresh);
      var s = clone(fresh);
      /* 前に書けなかった操作履歴を、先に足す */
      if (tab.unsynced.length) {
        s.ops = s.ops.concat(tab.unsynced);
        s.minute = Math.max(s.minute, tab.minute || 0);
      }
      var res;
      if (act === 'reset') {
        s = initial(newRev());
        tab.proposal = null;
        tab.unsynced = [];
        res = { log: '演習開始状態に戻しました（集合 15:00 で確定済み、変更案なし。この回の問いの答えも消しました）。', write: true, ops: [] };
      } else {
        res = apply(act, s, tab, { locked: !!lock, fail: !!opts.fail });
      }
      if (!res.write) return res;
      if (store.write(s)) {
        tab.unsynced = [];
        cache = s;
        return res;
      }
      /* 保存先に書き込めなかった。共有の状態（cache）は変えず、このタブの操作履歴だけを、次に書けたときに足す */
      if (act === 'reset') {
        res.log = 'このブラウザでは保存先に書き込めないので、演習開始状態に戻せませんでした（このタブの変更案は消しました）。保存されている予定は 集合 ' + fresh.saved + ' のままです。';
        return res;
      }
      if (res.saved) {
        /* 確定した予定を保存できなかったので、保存失敗として扱う（画面も、保存されている値のまま） */
        s.saved = res.before.saved;
        s.rev = res.before.rev;
        res.last.result = '保存失敗（このブラウザの保存先に書き込めなかった）';
        res.last.saved = res.before.saved;
        tab.proposal.status = '保存失敗';
        res.saved = false;
        res.log = '保存に失敗しました（このブラウザの保存先に書き込めませんでした）。保存されている値は ' + res.before.saved + ' のままです。';
      }
      tab.unsynced = tab.unsynced.concat(res.ops);
      tab.minute = s.minute;
      return res;
    }

    function run(act, opts) {
      opts = opts || {};
      var go = function () { return body(act, opts); };
      return lock ? lock(go) : Promise.resolve().then(go);
    }

    return { run: run, view: view, refresh: refresh, tab: tab };
  }

  /* ブラウザの Web Locks。使えなければ null */
  function browserLock(nav) {
    if (!nav || !nav.locks || typeof nav.locks.request !== 'function') return null;
    return function (fn) { return nav.locks.request(LOCK_NAME, function () { return fn(); }); };
  }

  return { parse: parse, makeStore: makeStore, createTab: createTab, browserLock: browserLock, initial: initial, START: START, AFTER: AFTER };
});
