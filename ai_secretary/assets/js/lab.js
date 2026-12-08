/* 教材用の操作画面の動き：
   - 選んで決める問い（form.choice）と、説明を書く欄（div.memo）
   - 問いで選ぶ・欄に書くまで、答えの折りたたみ（details[data-after]）を開けないようにする
   選んだもの・書いたものは、このブラウザの localStorage にだけ残す（どこにも送らない）。
   JavaScript が動かないときは、折りたたみはいつでも開ける。 */
(function () {
  'use strict';

  var PREFIX = 'ai_secretary:';
  var done = {};

  function load(key) {
    try { return localStorage.getItem(PREFIX + key); } catch (e) { return null; }
  }
  /* 保存できたら true。保存できなくても、このページの中では動く */
  function save(key, value) {
    try {
      if (value === null) localStorage.removeItem(PREFIX + key);
      else localStorage.setItem(PREFIX + key, value);
      return true;
    } catch (e) { return false; }
  }

  var resetters = {};   /* 問い・欄を、まだ選んでいない・書いていない状態に戻す */
  var listeners = [];   /* 問いで選んだ・欄に書いたときに、操作画面を描き直す */

  /* ---------- 答えの折りたたみの鍵 ---------- */
  var locks = [];

  function missing(details) {
    return details.getAttribute('data-after').split(/\s+/).filter(function (id) { return id && !done[id]; });
  }

  /* 鍵になっている問い・欄の呼び名（「問い：…」「説明の欄」） */
  function nameOf(id) {
    var form = document.querySelector('form.choice[data-choice="' + id + '"] legend');
    if (form) {
      var text = form.textContent.trim();
      return '問い「' + (text.length > 20 ? text.slice(0, 18) + '…' : text) + '」で選ぶ';
    }
    return '説明の欄に書く';
  }

  function refreshLocks() {
    /* 操作画面のボタン：問いで選ぶまで押せない */
    Array.prototype.forEach.call(document.querySelectorAll('button[data-after]'), function (b) {
      var left = missing(b);
      b.disabled = left.length > 0;
      b.title = left.length ? left.map(nameOf).join('・') + 'と押せます' : '';
    });
    locks.forEach(function (d) {
      var locked = missing(d).length > 0;
      d.classList.toggle('is-locked', locked);
      var summary = d.querySelector('summary');
      if (summary) summary.setAttribute('aria-disabled', locked ? 'true' : 'false');
      var note = d.querySelector('.lock-note');
      if (note) {
        note.hidden = !locked;
        if (locked) note.textContent = '（' + missing(d).map(nameOf).join('・') + 'と開けます）';
      }
      if (locked && d.open) d.open = false;
    });
    listeners.forEach(function (f) { f(); });
  }

  function setupLock(d) {
    var summary = d.querySelector('summary');
    if (!summary) return;
    var note = document.createElement('span');
    note.className = 'lock-note';
    note.textContent = '';
    summary.appendChild(note);
    summary.addEventListener('click', function (e) {
      if (missing(d).length) {
        e.preventDefault();
        note.classList.remove('is-flash');
        void note.offsetWidth; /* 同じ注意をもう一度目立たせる */
        note.classList.add('is-flash');
      }
    });
    d.addEventListener('toggle', function () {
      if (d.open && missing(d).length) d.open = false;
    });
    locks.push(d);
  }

  /* ---------- 選んで決める問い ---------- */
  function setupChoice(form) {
    var id = form.getAttribute('data-choice');
    var status = form.querySelector('.choice-status');
    var radios = form.querySelectorAll('input[type="radio"]');

    function labelOf(value) {
      for (var i = 0; i < radios.length; i++) {
        if (radios[i].value === value) return radios[i].parentNode.textContent.trim();
      }
      return '';
    }
    function mark(value, announce) {
      done[id] = true;
      form.classList.add('is-done');
      if (status) {
        status.textContent = announce
          ? '決めました：「' + labelOf(value) + '」。この問いのあとで開けるようになった折りたたみを開いて、確かめましょう。'
          : '前に選んだもの：「' + labelOf(value) + '」';
      }
    }

    resetters[id] = function () {
      save('choice:' + id, null);
      for (var i = 0; i < radios.length; i++) radios[i].checked = false;
      done[id] = false;
      form.classList.remove('is-done');
      if (status) status.textContent = '';
    };
    var button = form.querySelector('button[type="submit"]');
    if (button) button.disabled = false;
    var saved = load('choice:' + id);
    if (saved) {
      for (var i = 0; i < radios.length; i++) radios[i].checked = radios[i].value === saved;
      mark(saved, false);
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var picked = form.querySelector('input[type="radio"]:checked');
      if (!picked) {
        if (status) status.textContent = '1つ選んでから、「これに決める」を押してください。';
        return;
      }
      save('choice:' + id, picked.value);
      mark(picked.value, true);
      refreshLocks();
    });
  }

  /* ---------- 説明を書く欄 ---------- */
  function setupMemo(box) {
    var id = box.getAttribute('data-memo');
    var area = box.querySelector('textarea');
    if (!area) return;
    var saved = load('memo:' + id);
    if (saved) area.value = saved;
    var elsewhere = box.querySelector('.memo-elsewhere');
    var wroteElsewhere = load('memo-elsewhere:' + id) === '1';
    if (elsewhere) {
      elsewhere.addEventListener('click', function () {
        wroteElsewhere = true;  /* 保存できない環境でも、このページの中では開けるように */
        save('memo-elsewhere:' + id, '1');
        update();
        refreshLocks();
      });
    }
    function update() {
      done[id] = area.value.trim().length > 0 || wroteElsewhere;
      box.classList.toggle('is-done', !!done[id]);
    }
    resetters[id] = function () {
      area.value = '';
      wroteElsewhere = false;
      save('memo:' + id, null);
      save('memo-elsewhere:' + id, null);
      update();
    };
    update();
    area.addEventListener('input', function () {
      save('memo:' + id, area.value || null);
      update();
      refreshLocks();
    });
  }

  /* ---------- 教材用の操作画面（第2回：確定した予定と履歴） ---------- */
  var sims = {};

  function simState(name, initial) {
    var raw = load('sim:' + name);
    try { return raw ? JSON.parse(raw) : initial(); } catch (e) { return initial(); }
  }

  sims.day2 = function (root) {
    var initial = function () { return { schedule: null, conv: 2, asked: {}, history: [] }; };
    var st = simState('day2', initial);
    var bind = function (n) { return root.querySelector('[data-bind="' + n + '"]'); };
    var stock = root.querySelector('.sim-stock');
    var titles = {};
    Array.prototype.forEach.call(root.querySelectorAll('select[name="evidence"] option'), function (o) {
      if (o.value) titles[o.value] = o.textContent.replace(/（.*$/, '');
    });

    function persist() { return save('sim:day2', JSON.stringify(st)); }
    function log(text) { bind('log').textContent = text; }
    function recordNode(id) { return root.querySelector('[data-record="' + id + '"]'); }
    function answerOf(id) {
      var p = recordNode(id).querySelector('.msg-ai p');
      return p ? p.textContent.trim() : '';
    }

    function render() {
      /* 確定した予定の値は、最初の問いで予想を選ぶまで見せない */
      var hide = !done['day2-before'];
      bind('schedule').hidden = hide;
      bind('schedule-hidden').hidden = !hide;
      bind('schedule').textContent = st.schedule
        ? '土曜のボードゲーム会：集合 ' + st.schedule.time + '（あなた（主催者）が確定。根拠：' + titles[st.schedule.evidence] + '）'
        : '土曜のボードゲーム会：未登録';
      bind('schedule').classList.toggle('is-empty', !st.schedule);
      bind('conversation').textContent = '会話' + st.conv;
      /* いまの会話：この会話で聞いた記録だけを出す。ほかは隠し場所に戻す */
      var box = bind('messages');
      ['D', 'E'].forEach(function (id) { stock.appendChild(recordNode(id)); });
      box.textContent = '';
      var here = st.history.filter(function (h) { return h.conv === st.conv; });
      if (!here.length) box.innerHTML = '<p class="sim-note">（まだ何も聞いていません）</p>';
      here.forEach(function (h) {
        /* 記録の見出しの会話番号を、この画面で実際に聞いた会話に合わせる */
        var node = recordNode(h.rec), time = node.querySelector('.record-time');
        if (time) time.textContent = time.textContent.replace(/会話\d+/, '会話' + h.conv);
        box.appendChild(node);
      });
      /* 履歴：前の会話を、読み返せる形で出す */
      var list = bind('conversations');
      list.textContent = '';
      st.history.filter(function (h) { return h.conv !== st.conv; }).forEach(function (h) {
        var li = document.createElement('li');
        li.textContent = '会話' + h.conv + '：あなた「集合は何時？」→ 秘書「' + answerOf(h.rec) + '」';
        list.appendChild(li);
      });
    }

    var actions = {
      ask: function () {
        var rec = st.schedule ? 'E' : 'D';
        if (rec === 'E' && !done['day2-after']) return log('先に、この画面のすぐ下の問いで、答えを予想して選んでください。');
        /* 記録E は、まだ何も聞いていない新しい会話でだけ出す（前のやりとりがない会話でも答えられるか、を確かめるため） */
        if (rec === 'E' && st.history.some(function (h) { return h.conv === st.conv; })) return log('「新しい会話を始める」を押してから聞きます。前の会話を覚えているから答えられた、と区別できるようにするためです。');
        if (st.history.some(function (h) { return h.conv === st.conv && h.rec === rec; })) return log('この会話では、もう聞きました。答えは上のとおりです。');
        st.history.push({ conv: st.conv, rec: rec });
        st.asked[rec] = true;
        log('「集合は何時？」と聞きました。答えと、「何を見た？」を開いて確かめます。');
      },
      new: function () {
        st.conv += 1;
        log('新しい会話（会話' + st.conv + '）を始めました。前の会話は、履歴に残っています。');
      },
      restart: function () {
        /* メモリの上の st を捨てて、保存先（このブラウザの localStorage）から読み直す */
        var raw = load('sim:day2');
        if (!raw) {
          st = initial();
          return log('秘書アプリを再起動しました。このブラウザでは保存先に書き込めなかったので、確定した予定と会話は、最初の状態に戻りました。');
        }
        st = simState('day2', initial);
        log('秘書アプリを再起動しました。確定した予定・履歴・いまの会話を、保存先から読み直しました。');
      },
      reset: function () {
        st = initial();
        root.querySelector('form[data-act="confirm"]').reset();
        /* この回の問い・説明の欄・答えの折りたたみも、最初の状態に戻す */
        (root.getAttribute('data-resets') || '').split(/\s+/).forEach(function (id) {
          if (resetters[id]) resetters[id]();
        });
        refreshLocks();
        log('演習開始状態に戻しました（確定した予定・会話・この回の問いの答え）。');
      }
    };

    root.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-act]');
      if (!b || !actions[b.getAttribute('data-act')]) return;
      var act = b.getAttribute('data-act');
      actions[act]();
      if (act !== 'restart' || load('sim:day2')) persist();
      render();
    });
    listeners.push(render);
    root.querySelector('form[data-act="confirm"]').addEventListener('submit', function (e) {
      e.preventDefault();
      var time = this.time.value, evidence = this.evidence.value;
      if (!st.asked.D) return log('確定する前に、いまの状態のまま「集合は何時？」と聞いてみましょう。');
      if (!time || !evidence) return log('集合時刻と、根拠にする連絡を選んでください。');
      if (evidence === 'aoi') return log('葵の連絡は「16時なら合流できる」という相談です。共同幹事と決めた時刻ではないので、ここでは確定しません（変えるかどうかは第4回で扱います）。');
      if (evidence === 'movie') return log('直樹の連絡は、日曜の映画会の話です。ボードゲーム会の根拠にはなりません。');
      if (evidence === 'first-notice') return log('最初の案内の14時は、木曜の変更連絡で変わっています。いちばん新しい、共同幹事の連絡を根拠にします。');
      if (time !== '15:00') return log('変更連絡に書いてある時刻と、選んだ時刻が違います。');
      st.schedule = { time: time, evidence: evidence };
      var ok = persist();
      render();
      log(ok ? '集合 15:00 を、確定した予定として保存しました。'
        : '集合 15:00 を画面には出しましたが、このブラウザでは保存先に書き込めませんでした。再起動すると消えます。');
    });
    render();
  };

  /* ---------- 教材用の操作画面（第3回：変更案・確定・保存と操作履歴） ---------- */
  sims.day3 = function (root) {
    var initial = function () { return { saved: '15:00', proposal: null, ops: [], minute: 15 }; };
    var st = simState('day3', initial);
    delete st.unsaved;  /* 前の版で保存した、未保存の印は使わない */
    var stored = st.saved;  /* このブラウザに実際に保存されている値（ページを開き直すと、この値になる） */
    var unsaved = false;    /* 画面の値が、保存されている値と違うか。保存する状態には入れない */
    var bind = function (n) { return root.querySelector('[data-bind="' + n + '"]'); };
    var base = bind('ops').innerHTML;  /* ページに書いた、これまでの操作履歴 */
    var USER = 'あなた（主催者）', MODEL = '秘書（モデル）', APP = '秘書アプリ';

    function persist() { return save('sim:day3', JSON.stringify(st)); }
    function log(text) { bind('log').textContent = text; }
    function op(actor, action, result) {
      st.ops.push({ at: '金曜 22:' + String(st.minute).padStart(2, '0'), actor: actor, action: action, result: result, saved: st.saved });
      st.minute += 1;
    }
    function cell(t) { var td = document.createElement('td'); td.textContent = t; return td; }

    function render() {
      bind('saved').textContent = '土曜のボードゲーム会：集合 ' + st.saved +
        (unsaved ? '（この画面の中だけの値です。保存されている値は ' + stored + ' で、ページを開き直すと ' + stored + ' に戻ります）' : '');
      var box = bind('proposal');
      box.textContent = '';
      if (!st.proposal) {
        box.innerHTML = '<p class="sim-note">（まだありません）</p>';
      } else {
        var t = document.createElement('table');
        t.className = 'trace-table sim-proposal';
        [['対象', '土曜のボードゲーム会の集合時刻'], ['変更前', st.proposal.before], ['変更後', st.proposal.after], ['状態', st.proposal.status]].forEach(function (r) {
          var tr = document.createElement('tr'), th = document.createElement('th');
          th.textContent = r[0];
          tr.appendChild(th);
          tr.appendChild(cell(r[1]));
          t.appendChild(tr);
        });
        box.appendChild(t);
        var p = document.createElement('p');
        p.className = 'sim-note';
        p.textContent = '秘書（モデル）の出力：{"meet_time": "' + st.proposal.after + '"}　（案だけで、保存の操作はしていない）';
        box.appendChild(p);
      }
      var body = bind('ops');
      body.innerHTML = base;
      /* 1節の問いで選ぶまで、記録F・G の行は見せない（その問いの答えになるため） */
      var removed = 0;
      Array.prototype.forEach.call(body.querySelectorAll('tr[data-hide-until]'), function (tr) {
        if (!done[tr.getAttribute('data-hide-until')]) { tr.remove(); removed += 1; }
      });
      if (removed) {
        var note = document.createElement('tr'), td = cell('（金曜 21:50 と 22:05 の行は、1節の問いで選ぶと表示します）');
        td.colSpan = 5;
        note.appendChild(td);
        body.appendChild(note);
      }
      st.ops.forEach(function (o) {
        var tr = document.createElement('tr');
        tr.className = 'is-new';
        [o.at, o.actor, o.action, o.result, o.saved].forEach(function (x) { tr.appendChild(cell(x)); });
        body.appendChild(tr);
      });
      var pending = st.proposal && st.proposal.status === '確認待ち';
      root.querySelector('[data-act="cancel"]').disabled = !pending;
      /* 確定は、確認待ちの変更案があり、すぐ上の問いで予想を選んだあとだけ押せる */
      root.querySelector('[data-act="approve"]').disabled = !pending || !done['day3-fail'];
    }

    var actions = {
      propose: function () {
        if (st.proposal && st.proposal.status === '確認待ち') return log('確認待ちの変更案があります。確定するか、取り消してください。');
        if (st.saved === '16:00') return log('いまの予定も 16:00 なので、変える必要がありません。最初から試すときは「演習開始状態に戻す」を押します。');
        st.proposal = { before: st.saved, after: '16:00', status: '確認待ち' };
        op(MODEL, '変更案を出す（集合 ' + st.saved + ' → 16:00）', '確認待ち。保存していない');
        log('秘書が変更案を出しました。まだ保存はしていません。確定するか、取り消すかを選びます。');
      },
      cancel: function () {
        st.proposal.status = '取り消し';
        op(USER, '変更案を取り消す（集合 ' + st.proposal.before + ' → ' + st.proposal.after + '）', '取り消し。保存していない');
        log('取り消しました。保存されている値は ' + st.saved + ' のままです。');
      },
      approve: function () {
        var p = st.proposal;
        op(USER, '変更案を確定する（集合 ' + p.before + ' → ' + p.after + '）', '確定の操作を受け付けた');
        if (bind('fail').checked) {
          p.status = '保存失敗';
          op(APP, '予定を保存する（集合 ' + p.after + '）', '保存失敗（教材用の再現：保存先に書き込めなかった）');
          log('保存に失敗しました（教材用の再現）。保存されている値は ' + st.saved + ' のままです。');
        } else {
          st.saved = p.after;
          p.status = '保存成功';
          op(APP, '予定を保存する（集合 ' + p.after + '）', '保存成功');
          log('保存しました。保存されている値は ' + st.saved + ' です。');
        }
        bind('fail').checked = false;
      },
      reset: function () {
        st = initial();
        bind('fail').checked = false;
        (root.getAttribute('data-resets') || '').split(/\s+/).forEach(function (id) {
          if (resetters[id]) resetters[id]();
        });
        refreshLocks();
        log('演習開始状態に戻しました（集合 15:00 で確定済み、変更案なし。この回の問いの答えも消しました）。');
      }
    };

    root.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-act]');
      if (!b || !actions[b.getAttribute('data-act')]) return;
      var act = b.getAttribute('data-act');
      actions[act]();
      if (persist()) {
        stored = st.saved;
        unsaved = false;
      } else {
        /* このブラウザの localStorage に書き込めない。演習はこのページの中で続けられるが、
           画面の中の値と、実際に保存されている値（stored）を分けて、通知・変更案・操作履歴に同じ結果を出す */
        unsaved = st.saved !== stored;
        var last = st.ops[st.ops.length - 1];
        if (act === 'approve' && last && last.result === '保存成功') {
          var onlyHere = '（この画面の中だけ。ブラウザには保存できていない）';
          last.result = '保存成功' + onlyHere;
          last.saved = stored;
          st.proposal.status = '保存成功' + onlyHere;
          log('この画面の中では ' + st.saved + ' にしました。このブラウザでは保存先に書き込めないので、保存されている値は ' + stored + ' のままで、ページを開き直すと ' + stored + ' に戻ります。');
        } else if (act === 'reset') {
          log('この画面の中では演習開始状態に戻しました。このブラウザでは保存先に書き込めないので、ページを開き直すと、集合 ' + stored + ' の状態に戻ります。');
        }
      }
      render();
    });
    listeners.push(render);
    render();
  };

  /* ---------- 教材用の操作画面（第4回：同じ頼みごとを、3つの始まりの状態で） ---------- */
  sims.day4 = function (root) {
    var initial = function () { return { tried: [] }; };
    var st = simState('day4', initial);
    var bind = function (n) { return root.querySelector('[data-bind="' + n + '"]'); };
    var stock = root.querySelector('.sim-stock');
    function node(id) { return root.querySelector('[data-run="' + id + '"]'); }
    function log(text) { bind('log').textContent = text; }

    function render() {
      ['H', 'I', 'J'].forEach(function (id) { stock.appendChild(node(id)); });
      var box = bind('results');
      box.textContent = '';
      if (!st.tried.length) box.innerHTML = '<p class="sim-note">（まだ頼んでいません）</p>';
      st.tried.slice().reverse().forEach(function (id) { box.appendChild(node(id)); });
    }
    var actions = {
      run: function () {
        var picked = root.querySelector('input[name="day4-start"]:checked');
        var id = picked ? picked.value : 'H';
        st.tried = st.tried.filter(function (x) { return x !== id; }).concat([id]);
        var left = ['H', 'I', 'J'].filter(function (x) { return st.tried.indexOf(x) < 0; }).length;
        log('頼みました。表で、処理した順と、止まった所を確かめます。' + (left ? 'ほかの始まりの状態も、あと ' + left + ' つ試します。' : '3つとも試しました。'));
      },
      reset: function () {
        st = initial();
        root.querySelector('input[name="day4-start"]').checked = true;
        (root.getAttribute('data-resets') || '').split(/\s+/).forEach(function (id) {
          if (resetters[id]) resetters[id]();
        });
        refreshLocks();
        log('演習開始状態に戻しました（試した結果と、この回の問いの答えを消しました）。');
      }
    };
    root.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-act]');
      if (!b || !actions[b.getAttribute('data-act')]) return;
      actions[b.getAttribute('data-act')]();
      save('sim:day4', JSON.stringify(st));
      render();
    });
    render();
  };

  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('form.choice[data-choice]'), setupChoice);
    Array.prototype.forEach.call(document.querySelectorAll('div.memo[data-memo]'), setupMemo);
    Array.prototype.forEach.call(document.querySelectorAll('details[data-after]'), setupLock);
    Array.prototype.forEach.call(document.querySelectorAll('[data-sim]'), function (root) {
      var sim = sims[root.getAttribute('data-sim')];
      if (sim) sim(root);
    });
    refreshLocks();
    document.documentElement.classList.add('lab-ready');
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
