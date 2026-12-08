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

  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('form.choice[data-choice]'), setupChoice);
    Array.prototype.forEach.call(document.querySelectorAll('div.memo[data-memo]'), setupMemo);
    Array.prototype.forEach.call(document.querySelectorAll('details[data-after]'), setupLock);
    refreshLocks();
    document.documentElement.classList.add('lab-ready');
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
