/* 秘書アプリ（ローカル版）の画面。サーバーの /api を呼び、実行記録をそのまま表示する */
(function () {
  'use strict';
  var form = document.getElementById('ask');
  var status = document.getElementById('status');
  var list = document.getElementById('records');

  function el(tag, attrs, children) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    (children || []).forEach(function (c) { e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  function docLabel(d) { return d.title + '（' + d.sender + '・' + d.posted + '）'; }

  function renderRecord(r) {
    var ai;
    if (r.error) {
      var head = r.reached === false ? '秘書（モデルにつながりませんでした）' : '秘書（答えを受け取れませんでした）';
      ai = el('div', { class: 'msg error' }, [el('span', { class: 'who' }, [head]), el('p', {}, [r.error])]);
    } else {
      var cite = r.citations.length ? r.citations.map(function (d) { return el('span', { class: 'chip' }, [docLabel(d)]); }) : ['なし'];
      var extra = r.unknown_citations.length ? [' 送っていない番号：' + r.unknown_citations.map(function (n) { return '[資料' + n + ']'; }).join(' ')] : [];
      cite = r.citations.length ? r.citations.map(function (d) { return el('span', { class: 'chip' }, [d.id === 'state' ? '確定した予定（SQLite）' : docLabel(d)]); }) : ['なし'];
      ai = el('div', { class: 'msg ai' }, [el('span', { class: 'who' }, ['秘書']), el('p', {}, [r.answer]),
        el('p', {}, ['引用元：'].concat(cite, extra))]);
    }
    var docs = el('ul', {}, r.index.documents.map(function (d) {
      return el('li', { class: d.included ? '' : 'out' }, [(d.included ? '入っている　' : '入っていない　') + docLabel(d), el('br'), el('span', { class: 'body' }, [d.body])]);
    }));
    var rows = r.results.map(function (d, i) { return el('tr', {}, [el('td', {}, [String(i + 1)]), el('td', {}, [docLabel(d)]), el('td', {}, [String(d.score)])]); });
    var table = el('table', {}, [el('tr', {}, [el('th', {}, ['順位']), el('th', {}, ['資料']), el('th', {}, ['重なった文字の組'])])].concat(rows));
    var trace = el('details', {}, [
      el('summary', {}, ['何を見た？（検索対象・検索結果・モデルに渡した資料）']),
      el('p', {}, [el('strong', {}, ['0 確定した予定（SQLite から読んだ値）：']), r.state_line]),
      el('p', {}, [el('strong', {}, ['1 検索対象：']), r.index.label]), docs,
      el('p', {}, [el('strong', {}, ['2 検索結果：']), '質問に近い順']), r.results.length ? table : el('p', {}, ['（重なる資料なし）']),
      el('p', {}, [el('strong', {}, [!r.error ? '3 モデルに送った文章（全文）'
        : r.reached === false ? '3 モデルに送ろうとした文章（全文。つながらなかったので、モデルには届いていない）'
        : r.reached === true ? '3 モデルに送った文章（全文。応答は返ったが、答えの文がなかった）'
        : '3 モデルに送ろうとした文章（全文。接続先が断ったか、途中で切れたので、モデルが読んだかは分からない）'])]), el('pre', {}, [r.prompt]),
      el('p', {}, [el('strong', {}, ['4 モデルの出力（そのまま）'])]), el('pre', {}, [r.output === null ? '（出力なし）' : r.output])
    ]);
    return el('div', { class: 'record' }, [
      el('p', { class: 'record-head' }, ['記録 ' + r.id + '　会話 ' + r.conversation_id + '　' + r.asked_at + '　' + r.model.provider + ' / ' + r.model.model]),
      el('div', { class: 'msg user' }, [el('span', { class: 'who' }, ['あなた']), el('p', {}, [r.question])]),
      ai, trace
    ]);
  }

  var titles = {};
  function refreshState() {
    return fetch('/api/state').then(function (res) { return res.json(); }).then(function (s) {
      var box = document.getElementById('schedule');
      if (s.schedule) {
        box.className = 'schedule';
        box.textContent = '土曜のボードゲーム会：集合 ' + s.schedule.meet_time + '（' + s.schedule.confirmed_by + 'が確定。根拠：' + (titles[s.schedule.evidence] || s.schedule.evidence) + '。' + s.schedule.confirmed_at + '）';
      } else {
        box.className = 'schedule none';
        box.textContent = '土曜のボードゲーム会：未登録';
      }
      document.getElementById('conv').textContent = '（いまの会話：会話 ' + s.conversation_id + '）';
      var list = document.getElementById('conversations');
      list.textContent = '';
      s.conversations.forEach(function (c) {
        var lines = c.messages.length ? c.messages.map(function (m) { return el('p', {}, [(m.role === 'user' ? 'あなた：' : '秘書：') + m.text]); }) : [el('p', { class: 'note' }, ['（まだ何もありません）'])];
        list.appendChild(el('div', { class: 'conv' }, [el('strong', {}, ['会話 ' + c.id + '（' + c.started_at + ' 開始）'])].concat(lines)));
      });
    });
  }

  function refresh() {
    refreshState();
    return fetch('/api/records').then(function (res) { return res.json(); }).then(function (records) {
      list.textContent = '';
      records.forEach(function (r) { list.appendChild(renderRecord(r)); });
    });
  }

  fetch('/api/config').then(function (res) { return res.json(); }).then(function (c) {
    document.getElementById('model').textContent = '接続先：' + c.model.provider + '（' + c.model.base_url + '）　モデル：' + c.model.model;
    c.documents.forEach(function (d) {
      titles[d.id] = d.title;
      document.getElementById('documents').appendChild(el('li', {}, [docLabel(d) + '：' + d.body]));
      document.getElementById('evidence').appendChild(el('option', { value: d.id }, [docLabel(d)]));
    });
    c.meet_times.forEach(function (t) { document.getElementById('meet_time').appendChild(el('option', { value: t }, [t])); });
    refreshState();
    var box = document.getElementById('indexes');
    c.indexes.forEach(function (ix, i) {
      var input = el('input', { type: 'radio', name: 'index', value: ix.id });
      if (ix.id === 'latest') input.checked = true;
      box.appendChild(el('label', {}, [input, ix.label]));
    });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var picked = form.querySelector('input[name="index"]:checked');
    status.textContent = 'モデルの答えを待っています…（数十秒かかることがあります）';
    form.querySelector('button').disabled = true;
    fetch('/api/ask', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: form.question.value, index: picked ? picked.value : 'latest' })
    }).then(function (res) { return res.json().then(function (r) { return { code: res.status, r: r }; }); }).then(function (x) {
      if (x.code === 400 || x.code === 403 || x.code === 409) { status.textContent = x.r.error; return refresh(); }
      status.textContent = x.r.error ? 'モデルの答えを受け取れませんでした。記録を見てください。' : '';
      return refresh();
    }).catch(function () { status.textContent = 'サーバーにつながりませんでした。'; })
      .then(function () { form.querySelector('button').disabled = false; });
  });
  /* 状態を変える操作。成功したときだけ画面を描き直し、失敗したら理由を出す */
  var opStatus = document.getElementById('op-status');
  function post(url, body, what) {
    opStatus.textContent = '';
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) })
      .then(function (res) {
        return res.json().catch(function () { return {}; }).then(function (r) {
          if (!res.ok) throw new Error(r.error || ('サーバーがエラーを返しました（' + res.status + '）'));
          return r;
        });
      })
      .then(function (r) { opStatus.textContent = what + '：できました。'; return r; },
            function (e) { opStatus.textContent = what + '：できませんでした。' + (e.message || 'サーバーにつながりませんでした。'); throw e; });
  }
  document.getElementById('confirm').addEventListener('submit', function (e) {
    e.preventDefault();
    var f = e.target;
    post('/api/schedule/confirm', { meet_time: f.meet_time.value, evidence: f.evidence.value }, '予定の確定').then(refreshState, function () {});
  });
  document.getElementById('new-conv').addEventListener('click', function () {
    post('/api/conversations/new', {}, '新しい会話').then(refreshState, function () {});
  });
  document.getElementById('reset').addEventListener('click', function () {
    post('/api/reset', {}, '演習開始状態に戻す').then(refresh, function () {});
  });
  refresh();
})();
