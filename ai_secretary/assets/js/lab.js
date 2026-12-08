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
  function save(key, value) {
    try {
      if (value === null) localStorage.removeItem(PREFIX + key);
      else localStorage.setItem(PREFIX + key, value);
    } catch (e) { /* 保存できなくても、このページの中では動く */ }
  }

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

    function persist() { save('sim:day2', JSON.stringify(st)); }
    function log(text) { bind('log').textContent = text; }
    function recordNode(id) { return root.querySelector('[data-record="' + id + '"]'); }
    function answerOf(id) {
      var p = recordNode(id).querySelector('.msg-ai p');
      return p ? p.textContent.trim() : '';
    }

    function render() {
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
      here.forEach(function (h) { box.appendChild(recordNode(h.rec)); });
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
        if (rec === 'E' && st.conv < 3) return log('「新しい会話を始める」を押してから聞きます。前の会話を覚えているから答えられた、と区別できるようにするためです。');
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
        /* 画面を作り直す（render は、保存した st だけから画面を作る） */
        log('秘書アプリを再起動しました。確定した予定・履歴・いまの会話を、保存先から読み直しました。');
      },
      reset: function () {
        st = initial();
        log('演習開始状態に戻しました（確定した予定は未登録、会話は会話2から）。');
      }
    };

    root.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-act]');
      if (!b || !actions[b.getAttribute('data-act')]) return;
      actions[b.getAttribute('data-act')]();
      persist();
      render();
    });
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
      persist();
      render();
      log('集合 15:00 を、確定した予定として保存しました。');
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
