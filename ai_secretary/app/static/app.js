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
      ai = el('div', { class: 'msg error' }, [el('span', { class: 'who' }, ['秘書（モデルにつながりませんでした）']), el('p', {}, [r.error])]);
    } else {
      var cite = r.citations.length ? r.citations.map(function (d) { return el('span', { class: 'chip' }, [docLabel(d)]); }) : ['なし'];
      var extra = r.unknown_citations.length ? [' 送っていない番号：' + r.unknown_citations.map(function (n) { return '[資料' + n + ']'; }).join(' ')] : [];
      ai = el('div', { class: 'msg ai' }, [el('span', { class: 'who' }, ['秘書']), el('p', {}, [r.answer]),
        el('p', {}, ['引用元：'].concat(cite, extra))]);
    }
    var docs = el('ul', {}, r.index.documents.map(function (d) {
      return el('li', { class: d.included ? '' : 'out' }, [(d.included ? '入っている　' : '入っていない　') + docLabel(d)]);
    }));
    var rows = r.results.map(function (d, i) { return el('tr', {}, [el('td', {}, [String(i + 1)]), el('td', {}, [docLabel(d)]), el('td', {}, [String(d.score)])]); });
    var table = el('table', {}, [el('tr', {}, [el('th', {}, ['順位']), el('th', {}, ['資料']), el('th', {}, ['重なった文字の組'])])].concat(rows));
    var trace = el('details', {}, [
      el('summary', {}, ['何を見た？（検索対象・検索結果・モデルに渡した資料）']),
      el('p', {}, [el('strong', {}, ['1 検索対象：']), r.index.label]), docs,
      el('p', {}, [el('strong', {}, ['2 検索結果：']), '質問に近い順']), r.results.length ? table : el('p', {}, ['（重なる資料なし）']),
      el('p', {}, [el('strong', {}, [!r.error ? '3 モデルに送った文章（全文）'
        : r.reached === false ? '3 モデルに送ろうとした文章（全文。つながらなかったので、モデルには届いていない）'
        : r.reached === true ? '3 モデルに送った文章（全文。応答は返ったが、答えの文がなかった）'
        : '3 モデルに送ろうとした文章（全文。接続先が断ったか、途中で切れたので、モデルが読んだかは分からない）'])]), el('pre', {}, [r.prompt]),
      el('p', {}, [el('strong', {}, ['4 モデルの出力（そのまま）'])]), el('pre', {}, [r.output === null ? '（出力なし）' : r.output])
    ]);
    return el('div', { class: 'record' }, [
      el('p', { class: 'record-head' }, ['記録 ' + r.id + '　' + r.asked_at + '　' + r.model.provider + ' / ' + r.model.model]),
      el('div', { class: 'msg user' }, [el('span', { class: 'who' }, ['あなた']), el('p', {}, [r.question])]),
      ai, trace
    ]);
  }

  function refresh() {
    return fetch('/api/records').then(function (res) { return res.json(); }).then(function (records) {
      list.textContent = '';
      records.forEach(function (r) { list.appendChild(renderRecord(r)); });
    });
  }

  fetch('/api/config').then(function (res) { return res.json(); }).then(function (c) {
    document.getElementById('model').textContent = '接続先：' + c.model.provider + '（' + c.model.base_url + '）　モデル：' + c.model.model;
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
      if (x.code === 400) { status.textContent = x.r.error; return; }
      status.textContent = x.r.error ? 'モデルの答えを受け取れませんでした。記録を見てください。' : '';
      return refresh();
    }).catch(function () { status.textContent = 'サーバーにつながりませんでした。'; })
      .then(function () { form.querySelector('button').disabled = false; });
  });
  refresh();
})();
