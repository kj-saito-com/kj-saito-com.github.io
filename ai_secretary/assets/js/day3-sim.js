/* 第3回の教材用の操作画面の、状態を変える部分（画面を動かす部分は lab.js の day3）。
   - 演習の状態（確定した予定・変更案・操作履歴）は、タブごとに1つにまとめて保存する（sessionStorage）。
     同じタブで再読み込みすると戻り、ほかのタブの操作やリセットとは混ざらない
   - 確定したときに保存先へ書き込めなければ、保存失敗として扱う（予定は前の値のまま。変更案と操作履歴にも失敗を出す）。
     あとで書き込めるようになったら、その失敗も含めた状態を保存するので、16:00 があとから保存されることはない
   - 演習開始状態に戻すときに書き込めなければ、何も戻さない（画面だけ 15:00 に戻すと、保存先の値と食い違うため）
   この部分は、.github/ai-secretary-check/test_day3_sim.js で確かめる。 */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.AISecretaryDay3 = api;
})(this, function () {
  'use strict';

  var USER = 'あなた（主催者）', MODEL = '秘書（モデル）', APP = '秘書アプリ';
  var START = '15:00', AFTER = '16:00', FIRST_MINUTE = 15;

  function initial() { return { saved: START, proposal: null, ops: [], minute: FIRST_MINUTE }; }
  function clone(x) { return JSON.parse(JSON.stringify(x)); }

  /* 保存先の文字列を、演習の状態にする。読めない・形が違うときは、演習開始状態 */
  function parse(raw) {
    var d = null;
    if (raw !== null && raw !== undefined) {
      try { d = JSON.parse(raw); } catch (e) { d = null; }
    }
    if (!d || typeof d !== 'object' || typeof d.saved !== 'string' || !Array.isArray(d.ops) || typeof d.minute !== 'number') return initial();
    var p = d.proposal && typeof d.proposal === 'object' ? d.proposal : null;
    return {
      saved: d.saved,
      proposal: p ? { before: String(p.before), after: String(p.after), status: String(p.status) } : null,
      ops: d.ops,
      minute: d.minute
    };
  }

  /* 1つの操作を、状態 s に当てはめる（s を書き換える）。
     返り値の changed は、保存先に書く必要があるか。confirmed は、確定した予定が変わったとき、その前の値と最後の行 */
  function apply(act, s, opts) {
    opts = opts || {};
    function op(actor, action, result) {
      var o = { at: '金曜 22:' + String(s.minute).padStart(2, '0'), actor: actor, action: action, result: result, saved: s.saved };
      s.ops.push(o);
      s.minute += 1;
      return o;
    }
    var p = s.proposal;
    var pending = p && p.status === '確認待ち';

    if (act === 'reset') {
      var fresh = initial();
      Object.keys(s).forEach(function (k) { delete s[k]; });
      Object.keys(fresh).forEach(function (k) { s[k] = fresh[k]; });
      return { log: '演習開始状態に戻しました（集合 15:00 で確定済み、変更案なし。この回の問いの答えも消しました）。', changed: true };
    }
    if (act === 'propose') {
      if (pending) return { log: '確認待ちの変更案があります。確定するか、取り消してください。', changed: false };
      if (s.saved === AFTER) return { log: 'いまの予定も 16:00 なので、変える必要がありません。最初から試すときは「演習開始状態に戻す」を押します。', changed: false };
      s.proposal = { before: s.saved, after: AFTER, status: '確認待ち' };
      op(MODEL, '変更案を出す（集合 ' + s.saved + ' → ' + AFTER + '）', '確認待ち。保存していない');
      return { log: '秘書が変更案を出しました。まだ保存はしていません。確定するか、取り消すかを選びます。', changed: true };
    }
    if (act === 'cancel') {
      if (!pending) return { log: '確認待ちの変更案はありません。', changed: false };
      p.status = '取り消し';
      op(USER, '変更案を取り消す（集合 ' + p.before + ' → ' + p.after + '）', '取り消し。保存していない');
      return { log: '取り消しました。保存されている値は ' + s.saved + ' のままです。', changed: true };
    }
    if (act === 'approve') {
      if (!pending) return { log: '確認待ちの変更案はありません。', changed: false };
      op(USER, '変更案を確定する（集合 ' + p.before + ' → ' + p.after + '）', '確定の操作を受け付けた');
      if (opts.fail) {
        p.status = '保存失敗';
        op(APP, '予定を保存する（集合 ' + p.after + '）', '保存失敗（教材用の再現：保存先に書き込めなかった）');
        return { log: '保存に失敗しました（教材用の再現）。保存されている値は ' + s.saved + ' のままです。', changed: true };
      }
      var before = s.saved;
      s.saved = p.after;
      p.status = '保存成功';
      var last = op(APP, '予定を保存する（集合 ' + p.after + '）', '保存成功');
      return { log: '保存しました。保存されている値は ' + s.saved + ' です。', changed: true, confirmed: { before: before, last: last } };
    }
    throw new Error('知らない操作：' + act);
  }

  /* 1つのタブの演習。storage は sessionStorage（使えなければ null）、key は保存する名前。
     available は、このタブで演習の状態を保存できるか（開いたときに試し書きし、そのあと一度でも書けたら true にする） */
  function createSim(storage, key) {
    var available = false, raw = null;
    if (storage) {
      try {
        raw = storage.getItem(key);
        storage.setItem(key + ':probe', '1');
        storage.removeItem(key + ':probe');
        available = true;
      } catch (e) { available = false; }
    }
    var state = parse(raw);

    function write(s) {
      if (!storage) return false;
      try { storage.setItem(key, JSON.stringify(s)); return true; } catch (e) { return false; }
    }

    /* 1つの操作をして、保存する。書き込めなかったときの log は、そのことを伝える文に変える */
    function run(act, opts) {
      var s = clone(state);
      var res = apply(act, s, opts);
      if (!res.changed) return { log: res.log, written: null };
      if (write(s)) {
        state = s;
        available = true;  /* 開いたときに書けなくても、書けるようになったら、保存済みの演習があるものとして扱う */
        return { log: res.log, written: true };
      }
      if (act === 'reset' && available) {
        /* 戻したことを保存できなかったので、画面・操作履歴・問いの答えも戻さない */
        return { log: 'このブラウザの保存先に書き込めなかったので、演習開始状態に戻しませんでした。いまの状態（集合 ' + state.saved + '）のままです。', written: false, kept: true };
      }
      if (res.confirmed) {
        /* 確定した予定を保存できなかったので、保存失敗として扱う（予定は前の値のまま） */
        s.saved = res.confirmed.before;
        s.proposal.status = '保存失敗';
        res.confirmed.last.result = '保存失敗（このブラウザの保存先に書き込めなかった）';
        res.confirmed.last.saved = res.confirmed.before;
        res.log = '保存に失敗しました（このブラウザの保存先に書き込めませんでした）。保存されている値は ' + s.saved + ' のままです。';
      } else if (available) {
        /* 保存できないブラウザ（available が false）では、画面の注意書きで伝えているので、操作ごとには書かない */
        res.log += '（このブラウザの保存先に書き込めなかったので、再読み込みすると、最後に保存できた状態に戻ります）';
      }
      state = s;  /* 画面には出す。次に書き込めたときに、この操作も含めて保存する */
      return { log: res.log, written: false };
    }

    return {
      run: run,
      view: function () { return clone(state); },
      available: function () { return available; }
    };
  }

  return { parse: parse, apply: apply, createSim: createSim, initial: initial, START: START, AFTER: AFTER };
});
