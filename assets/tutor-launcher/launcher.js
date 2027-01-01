/* 質問パネルの起動部品（公開中の6教材で共通）。
   教材の _config.yml で tutor_launcher.enabled が true のときだけ、レイアウトが読み込む。
   - 起動ボタンを押すまで、質問パネルの画面（iframe）は読み込まない
   - 渡すのは、教材のパス・見出しの id・選択した本文（最大1000字）だけ
   - 保存領域や認証情報は扱わない
   使い方とテストは docs/tutor-launcher.md にある */
(function (root, factory) {
  'use strict';
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else api.start(root, root.document, root.document.currentScript);
})(typeof window !== 'undefined' ? window : this, function () {
  'use strict';

  /* つないでよい相手。設定に書いても、ここにない origin にはつながない */
  var ALLOWED_ORIGINS = ['http://127.0.0.1:8765'];
  var MAX_TEXT = 1000;
  var MAX_ANCHOR = 200;
  var READY_TIMEOUT = 10000;

  /* 答え・入力・操作画面など、選択に少しでもかかっていたら送らないもの */
  var BLOCKED = 'details, form, input, textarea, select, button, option, output, iframe, object, embed, script, style, template, noscript, ' +
    '[hidden], [inert], [contenteditable], [data-after], [data-sim], [data-choice], [data-memo], [data-trace]';
  /* site.js が本文に足す飾り（見出しの「#」、コードの言語名とコピーボタン）。文章には含めず、選択の邪魔にもしない */
  var DECORATION = '.heading-anchor, .code-tools';

  /* ---------- 届いたメッセージの検証 ---------- */
  function hasOnly(data, keys) {
    var own = Object.keys(data);
    return own.length === keys.length && keys.every(function (k) { return own.indexOf(k) >= 0; });
  }

  /* 約束どおりの形なら中身を、違えば null を返す */
  function parseMessage(data) {
    if (!data || typeof data !== 'object' || Array.isArray(data) || data.v !== 1) return null;
    if (typeof data.nonce !== 'string' || !/^[A-Za-z0-9+\/=_-]{16,128}$/.test(data.nonce)) return null;
    if (data.type === 'tutor.ready' || data.type === 'tutor.close') {
      return hasOnly(data, ['v', 'type', 'nonce']) ? { type: data.type, nonce: data.nonce } : null;
    }
    if (data.type === 'tutor.goto') {
      if (!hasOnly(data, ['v', 'type', 'nonce', 'anchor'])) return null;
      if (typeof data.anchor !== 'string' || !data.anchor || data.anchor.length > MAX_ANCHOR) return null;
      return { type: data.type, nonce: data.nonce, anchor: data.anchor };
    }
    return null;
  }

  /* iframe とのやりとり。options：origin、frameWindow()、onReady()、onGoto(anchor)、onClose() */
  function createBridge(options) {
    var nonce = '';
    return {
      receive: function (event) {
        var target = options.frameWindow();
        if (!target || event.source !== target || event.origin !== options.origin) return;
        var message = parseMessage(event.data);
        if (!message) return;
        if (message.type === 'tutor.ready') {
          nonce = message.nonce;
          options.onReady();
        } else if (nonce && message.nonce === nonce) {
          if (message.type === 'tutor.goto') options.onGoto(message.anchor);
          else options.onClose();
        }
      },
      send: function (context) {
        var target = options.frameWindow();
        if (!nonce || !target) return false;
        target.postMessage({
          v: 1, type: 'tutor.context', nonce: nonce,
          path: context.path, anchor: context.anchor, selected_text: context.text
        }, options.origin);
        return true;
      },
      reset: function () { nonce = ''; }
    };
  }

  /* ---------- 選択した文章 ---------- */
  /* 文字の途中（サロゲートペアの間）で切らない */
  function cut(text, max) {
    if (text.length <= max) return text;
    var last = text.charCodeAt(max - 1);
    return text.slice(0, last >= 0xD800 && last <= 0xDBFF ? max - 1 : max);
  }

  /* 範囲に入っている文字の部分を、ページの順に返す */
  function slicesOf(range, doc) {
    var base = range.commonAncestorContainer;
    var nodes = [];
    if (base.nodeType === 3) {
      nodes.push(base);
    } else {
      var walker = doc.createTreeWalker(base, 4 /* SHOW_TEXT */);
      for (var n = walker.nextNode(); n; n = walker.nextNode()) if (range.intersectsNode(n)) nodes.push(n);
    }
    return nodes.map(function (node) {
      var start = node === range.startContainer ? range.startOffset : 0;
      var end = node === range.endContainer ? range.endOffset : node.data.length;
      return { node: node, start: start, end: end, text: node.data.slice(start, end) };
    }).filter(function (s) { return s.text && !s.node.parentElement.closest(DECORATION); });
  }

  function isShown(el, win) {
    return el.getClientRects().length > 0 && win.getComputedStyle(el).visibility === 'visible';
  }

  /* 返す値の state：none（選択なし）、blocked（送れない選択）、ok、cut（長いので先頭だけ） */
  function readSelection(article, selection, win) {
    var none = { state: 'none', text: '', node: null };
    var blocked = { state: 'blocked', text: '', node: null };
    if (!selection || selection.rangeCount === 0 || selection.isCollapsed) return none;
    if (selection.rangeCount > 1) return blocked;

    var range = selection.getRangeAt(0).cloneRange();
    var slices = slicesOf(range, article.ownerDocument);
    var solid = slices.filter(function (s) { return s.text.trim(); });
    if (!solid.length) return none;

    /* 3回クリックの選択は次の要素の先頭まで伸びるので、文字のある所まで縮めてから調べる */
    var first = solid[0];
    var last = solid[solid.length - 1];
    range.setStart(first.node, first.start);
    range.setEnd(last.node, last.end);
    if (!article.contains(first.node) || !article.contains(last.node)) return blocked;
    var crosses = Array.prototype.some.call(article.querySelectorAll(BLOCKED), function (el) {
      return !el.closest(DECORATION) && range.intersectsNode(el);
    });
    if (crosses || !solid.every(function (s) { return isShown(s.node.parentElement, win); })) return blocked;

    var text = slices.map(function (s) { return s.text; }).join('').replace(/\n{3,}/g, '\n\n').trim();
    var short = cut(text, MAX_TEXT);
    return { state: short === text ? 'ok' : 'cut', text: short, node: first.node };
  }

  /* ---------- 見出しと移動先 ---------- */
  /* 選択があればその直前の見出し、なければ今読んでいる見出しの id。なければ空文字 */
  function currentAnchor(article, node) {
    var found = '';
    Array.prototype.forEach.call(article.querySelectorAll('h1, h2, h3, h4, h5, h6'), function (h) {
      if (!h.id || h.id.length > MAX_ANCHOR || h.closest(BLOCKED)) return;
      var before = node ? (h.compareDocumentPosition(node) & 4 /* FOLLOWING */) : h.getBoundingClientRect().top <= 120;
      if (before) found = h.id;
    });
    return found;
  }

  /* 本文にあり、今見えている要素だけを返す。閉じた折りたたみは、答えなので開かない */
  function findTarget(article, anchor, win) {
    var el = article.ownerDocument.getElementById(anchor);
    if (!el || el === article || !article.contains(el)) return null;
    var closed = el.parentElement.closest('details:not([open])');
    return closed || !isShown(el, win) ? null : el;
  }

  /* ---------- 画面 ---------- */
  function start(win, doc, script) {
    var article = doc.getElementById('article');
    var origin = script ? script.getAttribute('data-origin') : '';
    if (!article || ALLOWED_ORIGINS.indexOf(origin) < 0 || origin === win.location.origin) return;

    var html = doc.documentElement;
    var frame = null;
    var pending = null;    /* 起動したときの選択。iframe の用意ができたら渡す */
    var returnTo = null;   /* 引用へ移動する前に読んでいた場所 */
    var marked = null;
    var timer = 0;
    /* 幅の境目は launcher.css とそろえる */
    var wide = win.matchMedia('(min-width: 1024px)');                              /* パネルを右側に置く幅 */
    var squeezed = win.matchMedia('(min-width: 1024px) and (max-width: 1359px)');  /* 左メニューも並べると本文が狭い幅 */
    var menuButton = doc.getElementById('sidebar-toggle');
    var menuHeld = false;  /* 左メニューを、この部品が閉じているか */

    function make(tag, className, text) {
      var el = doc.createElement(tag);
      el.className = className;
      if (text) el.textContent = text;
      if (tag === 'button') el.type = 'button';
      return el;
    }

    var launcher = make('button', 'tutor-launcher', '質問する');
    launcher.setAttribute('aria-expanded', 'false');
    launcher.setAttribute('aria-controls', 'tutor-panel');

    var panel = make('section', 'tutor-panel');
    panel.id = 'tutor-panel';
    panel.hidden = true;
    panel.setAttribute('aria-labelledby', 'tutor-title');
    var bar = make('div', 'tutor-bar');
    var title = make('h2', 'tutor-title', '質問パネル');
    title.id = 'tutor-title';
    title.tabIndex = -1;
    var alone = make('a', 'tutor-action', '単独画面');
    alone.href = origin + '/';
    alone.target = '_blank';
    alone.rel = 'noopener noreferrer';
    alone.setAttribute('aria-label', '単独画面で開く（新しいタブ）');
    var close = make('button', 'tutor-action', '閉じる');
    close.setAttribute('aria-label', '質問パネルを閉じる');
    var tools = make('div', 'tutor-tools');
    var share = make('button', 'tutor-action', '選択した文章を渡す');
    var back = make('button', 'tutor-action', '元の位置に戻る');
    back.hidden = true;
    var status = make('p', 'tutor-status');
    status.setAttribute('role', 'status');
    var body = make('div', 'tutor-body');
    [title, alone, close].forEach(function (el) { bar.appendChild(el); });
    [share, back].forEach(function (el) { tools.appendChild(el); });
    [bar, tools, status, body].forEach(function (el) { panel.appendChild(el); });
    /* 狭い画面で引用を見ている間だけ、起動ボタンと同じ場所に出す */
    var resume = make('button', 'tutor-launcher', '質問に戻る');
    resume.hidden = true;
    doc.body.appendChild(launcher);
    doc.body.appendChild(resume);
    doc.body.appendChild(panel);

    /* 読んでいる場所（本文の、画面の上端にある要素）を覚えて、幅が変わっても同じ場所を見せる */
    function placeNow() {
      for (var i = 0; i < article.children.length; i++) {
        var el = article.children[i];
        var box = el.getBoundingClientRect();
        if (box.height > 0 && box.bottom > 72) return { el: el, top: box.top };
      }
      return null;
    }
    function goBackTo(place) {
      if (place) win.scrollBy(0, place.el.getBoundingClientRect().top - place.top);
    }

    function capture() {
      var found = readSelection(article, win.getSelection(), win);
      return { path: win.location.pathname, anchor: currentAnchor(article, found.node), text: found.text, state: found.state };
    }

    var NOTES = {
      none: '開いている教材の場所を渡しました。',
      blocked: '選択した文章は渡していません（折りたたみ・入力欄・操作画面などにかかる選択や、本文の外の選択は渡せません）。',
      ok: '選択の確認結果は下の質問欄に表示されます。',
      cut: '選択した文章が長いので、先頭の' + MAX_TEXT + '字までを照合します。'
    };
    function send(context) {
      if (bridge.send(context)) status.textContent = NOTES[context.state];
      else status.textContent = '質問パネルの用意ができていません。少し待ってから、もう一度押してください。';
    }

    /* ボタンに触れると選択が消えるブラウザがあるので、押し始めたときの選択を使う */
    function onPress(button, action) {
      var held = null;
      button.addEventListener('pointerdown', function () { held = capture(); });
      button.addEventListener('pointercancel', function () { held = null; });
      button.addEventListener('click', function (e) {
        var context = e.detail > 0 && held ? held : capture();
        held = null;
        action(context);
      });
    }

    function unmark() {
      if (!marked) return;
      marked.classList.remove('tutor-target');
      marked = null;
    }

    /* 狭い画面で引用を見る間、パネルを隠す。iframe は残すので、会話も入力の途中もそのまま */
    function setAway(on) {
      html.classList.toggle('tutor-away', on);
      resume.hidden = !on;
    }

    /* パネルを開いていて本文が狭くなる幅のときだけ、左メニューを閉じる。
       閉じたことは保存しない（site.js が保存する、読む人の設定は変えない） */
    function syncSidebar() {
      var hold = !!frame && squeezed.matches;
      if (hold && !menuHeld && !html.classList.contains('sidebar-closed')) {
        menuHeld = true;
        html.classList.add('sidebar-closed');
        if (menuButton) menuButton.setAttribute('aria-expanded', 'false');
      } else if (!hold && menuHeld) {
        menuHeld = false;
        html.classList.remove('sidebar-closed');
        if (menuButton) menuButton.setAttribute('aria-expanded', String(wide.matches));
      }
    }

    function openPanel(context) {
      if (frame) return;
      var place = placeNow();
      pending = context;
      status.textContent = '質問パネルを読み込んでいます。';
      frame = doc.createElement('iframe');
      frame.className = 'tutor-frame';
      frame.title = '質問の入力と回答';
      frame.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-forms allow-popups');
      frame.referrerPolicy = 'no-referrer';
      frame.src = origin + '/frame';
      panel.hidden = false;
      launcher.hidden = true;
      launcher.setAttribute('aria-expanded', 'true');
      html.classList.add('tutor-open');
      syncSidebar();
      body.appendChild(frame);
      goBackTo(place);
      title.focus({ preventScroll: true });
      timer = win.setTimeout(function () {
        status.textContent = '質問パネルにつながりません。閉じてからもう一度開くか、「単独画面」を試してください。';
      }, READY_TIMEOUT);
    }

    function closePanel() {
      if (!frame) return;
      var place = placeNow();
      win.clearTimeout(timer);
      body.removeChild(frame);
      frame = null;
      pending = null;
      returnTo = null;
      bridge.reset();
      unmark();
      back.hidden = true;
      status.textContent = '';
      panel.hidden = true;
      launcher.hidden = false;
      launcher.setAttribute('aria-expanded', 'false');
      html.classList.remove('tutor-open');
      setAway(false);
      syncSidebar();
      goBackTo(place);
      launcher.focus({ preventScroll: true });
    }

    function goTo(anchor) {
      var el = findTarget(article, anchor, win);
      if (!el) {
        status.textContent = '引用の場所が、このページの見えている本文にありません。';
        return;
      }
      if (!returnTo) returnTo = placeNow();
      setAway(!wide.matches);
      unmark();
      marked = el;
      el.classList.add('tutor-target');
      el.scrollIntoView({ block: 'start' });
      if (!el.hasAttribute('tabindex')) {
        el.setAttribute('tabindex', '-1');
        el.addEventListener('blur', function () { el.removeAttribute('tabindex'); }, { once: true });
      }
      el.focus({ preventScroll: true });
      back.hidden = false;
      status.textContent = '引用の場所に移動しました。';
    }

    /* 引用へ移動する前の位置と表示に戻る（パネルの「元の位置に戻る」と、狭い画面の「質問に戻る」） */
    function goBack() {
      setAway(false);
      goBackTo(returnTo);
      returnTo = null;
      unmark();
      status.textContent = '元の位置に戻りました。';
      if (frame) frame.focus({ preventScroll: true });
      back.hidden = true;
    }

    var bridge = createBridge({
      origin: origin,
      frameWindow: function () { return frame && frame.contentWindow; },
      onReady: function () {
        win.clearTimeout(timer);
        send(pending || capture());
        pending = null;
      },
      onGoto: goTo,
      onClose: closePanel
    });
    win.addEventListener('message', bridge.receive);

    onPress(launcher, openPanel);
    onPress(share, function (context) {
      if (context.state === 'none') status.textContent = '本文の文章を選択してから押してください。';
      else if (context.state === 'blocked') status.textContent = NOTES.blocked;
      else send(context);
    });
    close.addEventListener('click', closePanel);
    back.addEventListener('click', goBack);
    resume.addEventListener('click', goBack);
    /* 引用を見ている間に画面が広くなったら、パネルを右側に出す（「元の位置に戻る」で戻れる） */
    wide.addEventListener('change', function () { if (wide.matches) setAway(false); });
    squeezed.addEventListener('change', syncSidebar);
    /* 読む人が ≡ で左メニューを開け閉めしたら、そのあとは任せる（閉じるときに戻さない） */
    if (menuButton) menuButton.addEventListener('click', function () { if (wide.matches) menuHeld = false; });
    panel.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !e.isComposing) closePanel();
    });

    /* スマホ幅でメニューを開いている間は、ほかの部品（site.js）と同じように操作の対象から外す */
    function syncMenu() {
      var covered = html.classList.contains('sidebar-open');
      launcher.toggleAttribute('inert', covered);
      resume.toggleAttribute('inert', covered);
      panel.toggleAttribute('inert', covered);
    }
    new win.MutationObserver(syncMenu).observe(html, { attributes: true, attributeFilter: ['class'] });
    syncMenu();
  }

  return {
    ALLOWED_ORIGINS: ALLOWED_ORIGINS,
    MAX_TEXT: MAX_TEXT,
    parseMessage: parseMessage,
    createBridge: createBridge,
    cut: cut,
    readSelection: readSelection,
    currentAnchor: currentAnchor,
    findTarget: findTarget,
    start: start
  };
});
