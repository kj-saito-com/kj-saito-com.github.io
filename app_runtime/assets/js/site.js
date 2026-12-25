/* カリキュラムサイトの動き：メニューの開閉、このページの目次、見出しのリンク、コードのコピー、処理を追う図、先頭へ戻る */
(function () {
  'use strict';

  var root = document.documentElement;
  var mobileQuery = window.matchMedia('(max-width: 1023px)');

  /* ---------- サイドバー（メニュー） ---------- */
  var toggle = document.getElementById('sidebar-toggle');
  var backdrop = document.getElementById('sidebar-backdrop');
  var sidebar = document.getElementById('sidebar');
  /* スマホ幅でメニューを開いている間、暗い背景に覆われて操作できないもの
     （本文・フッター・先頭へボタンと、本文へ飛ぶ「本文へスキップ」）。
     ヘッダーは覆われず、≡ でメニューを閉じるのに使うので含めない */
  var coveredByMenu = [document.querySelector('.content-wrap'), document.getElementById('back-to-top'), document.querySelector('.skip-link')];
  function setInert(el, on) {
    if (!el) return;
    if (on) el.setAttribute('inert', ''); else el.removeAttribute('inert');
  }

  function isSidebarVisible() {
    return mobileQuery.matches ? root.classList.contains('sidebar-open') : !root.classList.contains('sidebar-closed');
  }
  function syncToggle() {
    var visible = isSidebarVisible();
    toggle.setAttribute('aria-expanded', String(visible));
    backdrop.hidden = !(mobileQuery.matches && root.classList.contains('sidebar-open'));
    /* 閉じている（画面外にある）メニューは、Tab や読み上げの対象から外す */
    setInert(sidebar, !visible);
    /* メニューを開いている間は、背後の本文に Tab で移らないようにする */
    var menuOpenOnMobile = mobileQuery.matches && root.classList.contains('sidebar-open');
    coveredByMenu.forEach(function (el) { setInert(el, menuOpenOnMobile); });
  }
  /* メニューを閉じ、フォーカスをメニューボタンに戻す（Esc・背景のクリックの両方） */
  function closeMobile() {
    root.classList.remove('sidebar-open');
    syncToggle();
    toggle.focus();
  }

  if (toggle && sidebar) {
    toggle.addEventListener('click', function () {
      if (mobileQuery.matches) {
        var opened = root.classList.toggle('sidebar-open');
        if (opened) {
          syncToggle();
          var first = sidebar.querySelector('.is-active') || sidebar.querySelector('a');
          if (first) first.focus({ preventScroll: true });
          return;
        }
      } else {
        var closed = root.classList.toggle('sidebar-closed');
        try { localStorage.setItem('sidebar', closed ? 'closed' : 'open'); } catch (e) {}
      }
      syncToggle();
    });
    backdrop.addEventListener('click', closeMobile);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && root.classList.contains('sidebar-open')) closeMobile();
    });
    if (mobileQuery.addEventListener) mobileQuery.addEventListener('change', function () { root.classList.remove('sidebar-open'); syncToggle(); });
    syncToggle();

    /* 今いるページの項目が見えるように、サイドバーをスクロールしておく */
    var active = sidebar.querySelector('.is-active');
    if (active) {
      var top = active.getBoundingClientRect().top - sidebar.getBoundingClientRect().top;
      if (top > sidebar.clientHeight * 0.6) sidebar.scrollTop = top - sidebar.clientHeight / 3;
    }
  }

  /* ---------- 見出しのリンクと、このページの目次 ---------- */
  var article = document.getElementById('article');
  if (article) {
    var used = {};
    var headings = article.querySelectorAll('h2, h3');
    var tocItems = [];
    for (var i = 0; i < headings.length; i++) {
      var h = headings[i];
      if (!h.id) h.id = 'section-' + (i + 1);
      if (used[h.id]) h.id = h.id + '-' + i;
      used[h.id] = true;

      var a = document.createElement('a');
      a.className = 'heading-anchor';
      a.href = '#' + encodeURIComponent(h.id);
      a.setAttribute('aria-label', 'この見出しへのリンク');
      a.textContent = '#';
      h.appendChild(a);

      tocItems.push({ level: h.tagName, id: h.id, text: h.textContent.replace(/#$/, '').trim() });
    }

    var h2Count = tocItems.filter(function (t) { return t.level === 'H2'; }).length;
    var toc = document.getElementById('page-toc');
    var list = document.getElementById('page-toc-list');
    if (toc && list && h2Count >= 3 && !document.querySelector('.main.is-home')) {
      tocItems.forEach(function (t) {
        var li = document.createElement('li');
        if (t.level === 'H3') li.className = 'toc-h3';
        var link = document.createElement('a');
        link.href = '#' + encodeURIComponent(t.id);
        link.textContent = t.text;
        li.appendChild(link);
        list.appendChild(li);
      });
      toc.hidden = false;
      var main = toc.parentNode;
      main.classList.add('has-toc');

      /* 広い画面では目次を右に常に開いて出す */
      /* 広い画面では目次を右に常に開いて出す。この幅では開閉の操作そのものを無効にする
         （summary を Tab 順から外し、クリック・Enter・Space で閉じても開き直す） */
      var wideQuery = window.matchMedia('(min-width: 1360px)');
      var summary = toc.querySelector('summary');
      var syncWide = function () {
        if (wideQuery.matches) {
          toc.open = true;
          summary.setAttribute('tabindex', '-1');
          summary.setAttribute('aria-disabled', 'true');
        } else {
          summary.removeAttribute('tabindex');
          summary.removeAttribute('aria-disabled');
        }
      };
      summary.addEventListener('click', function (e) { if (wideQuery.matches) e.preventDefault(); });
      toc.addEventListener('toggle', function () { if (wideQuery.matches && !toc.open) toc.open = true; });
      syncWide();
      if (wideQuery.addEventListener) wideQuery.addEventListener('change', syncWide);

      /* 読んでいる見出しを目次で強調する */
      if ('IntersectionObserver' in window) {
        var links = {};
        Array.prototype.forEach.call(list.querySelectorAll('a'), function (l) { links[decodeURIComponent(l.hash.slice(1))] = l; });
        var current = null;
        var observer = new IntersectionObserver(function (entries) {
          entries.forEach(function (en) {
            if (en.isIntersecting) {
              if (current) current.classList.remove('is-reading');
              current = links[en.target.id];
              if (current) current.classList.add('is-reading');
            }
          });
        }, { rootMargin: '-60px 0px -70% 0px' });
        tocItems.forEach(function (t) { observer.observe(document.getElementById(t.id)); });
      }
    }

    /* ---------- コードの言語ラベルとコピー ---------- */
    var blocks = article.querySelectorAll('div.highlighter-rouge');
    Array.prototype.forEach.call(blocks, function (block) {
      var code = block.querySelector('pre code') || block.querySelector('pre');
      if (!code) return;

      var tools = document.createElement('div');
      tools.className = 'code-tools';

      var m = block.className.match(/language-([\w+#-]+)/);
      if (m && m[1] !== 'plaintext' && m[1] !== 'text') {
        var label = document.createElement('span');
        label.className = 'code-lang';
        label.textContent = m[1];
        tools.appendChild(label);
      }

      if (navigator.clipboard) {
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'copy-button';
        /* 貼り付け用のコードは、どのファイルのボタンかが読み上げで分かるように、名前にファイル名を足す */
        var pasteCode = block.closest('.paste-code');
        var pasteSummary = pasteCode && pasteCode.querySelector('summary');
        var pasteName = pasteSummary ? pasteSummary.textContent.trim().replace(/^貼り付け用：/, '') : '';
        function setCopyLabel(label) {
          btn.textContent = label;
          if (pasteName) btn.setAttribute('aria-label', label + '：' + pasteName);
        }
        setCopyLabel('コピー');
        var resetCopyLabel;
        function showCopyResult(label) {
          setCopyLabel(label);
          btn.classList.add('is-done');
          clearTimeout(resetCopyLabel);
          resetCopyLabel = setTimeout(function () {
            setCopyLabel('コピー');
            btn.classList.remove('is-done');
          }, 1600);
        }
        btn.addEventListener('click', function () {
          navigator.clipboard.writeText(code.textContent.replace(/\n$/, '')).then(function () {
            showCopyResult('コピーしました');
          }, function () {
            showCopyResult('コピー失敗');
          });
        });
        if (pasteCode) {
          pasteCode.appendChild(btn);
          pasteCode.classList.add('has-copy');
        } else {
          tools.appendChild(btn);
        }
      }
      if (tools.childNodes.length) {
        block.classList.add('has-tools');
        block.appendChild(tools);
      }
    });
  }

  /* ---------- 印刷の間だけ、貼り付け用のコードを開く（閉じたままだと、コードが印刷されないため） ---------- */
  var openedForPrint = [];
  window.addEventListener('beforeprint', function () {
    Array.prototype.forEach.call(document.querySelectorAll('.paste-code > details:not([open])'), function (d) {
      d.open = true;
      openedForPrint.push(d);
    });
  });
  window.addEventListener('afterprint', function () {
    openedForPrint.forEach(function (d) { d.open = false; });
    openedForPrint = [];
  });

  /* ---------- 処理を追う図（書き方は _includes/trace-controls.html） ----------
     表示はいつも、その手の <li> の属性だけから作り直す。クラスを付け外しするだけで、
     文字や要素を足し引きしないので、どの手でも図・説明の欄・ボタンの位置は変わらない */
  Array.prototype.forEach.call(document.querySelectorAll('[data-trace]'), function (box) {
    var steps = box.querySelectorAll('.trace-steps > li');
    var controls = box.querySelector('.trace-controls');
    if (!steps.length || !controls) return;
    var count = controls.querySelector('.trace-count');
    var live = controls.querySelector('.trace-live');
    var buttons = {};
    Array.prototype.forEach.call(controls.querySelectorAll('[data-act]'), function (b) { buttons[b.getAttribute('data-act')] = b; });
    var last = steps.length - 1;
    var current = 0;

    /* attr の名前が、names（空白区切り）に入っている要素にだけ cls を付ける */
    function mark(selector, attr, names, cls) {
      var list = (names || '').split(/\s+/);
      Array.prototype.forEach.call(box.querySelectorAll(selector), function (el) {
        el.classList.toggle(cls, list.indexOf(el.getAttribute(attr)) >= 0);
      });
    }
    function show(i) {
      current = i;
      var step = steps[i];
      mark('.trace-fig .trace-el', 'data-el', step.getAttribute('data-show'), 'is-shown');
      mark('.trace-fig [data-el]', 'data-el', step.getAttribute('data-fig'), 'is-focus');
      mark('.trace-code [data-hl]', 'data-hl', step.getAttribute('data-hl'), 'is-hl');
      Array.prototype.forEach.call(steps, function (li, n) { li.classList.toggle('is-current', n === i); });
      count.textContent = (i + 1) + ' / ' + steps.length;
      /* disabled にするとフォーカスが外れるので、aria-disabled にしてボタンに残す */
      buttons.first.setAttribute('aria-disabled', String(i === 0));
      buttons.prev.setAttribute('aria-disabled', String(i === 0));
      buttons.next.setAttribute('aria-disabled', String(i === last));
    }
    function go(act) {
      var to = act === 'first' ? 0 : act === 'prev' ? Math.max(current - 1, 0) : Math.min(current + 1, last);
      if (to === current) return;
      show(to);
      live.textContent = count.textContent + '。' + steps[to].textContent;
    }

    Object.keys(buttons).forEach(function (act) {
      buttons[act].addEventListener('click', function () { go(act); });
    });
    /* 矢印キーと Home は、ボタンにフォーカスがあるときだけ使う（Enter・Space はボタンの標準の動き） */
    controls.addEventListener('keydown', function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      var act = { ArrowRight: 'next', ArrowLeft: 'prev', Home: 'first' }[e.key];
      if (!act) return;
      e.preventDefault();
      go(act);
    });

    show(0);
    controls.hidden = false;
    box.classList.add('is-ready');
  });

  /* ---------- 先頭へ戻る ---------- */
  var backToTop = document.getElementById('back-to-top');
  if (backToTop) {
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        backToTop.hidden = window.scrollY < 600;
        ticking = false;
      });
    }, { passive: true });
    backToTop.addEventListener('click', function (e) {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: 'smooth' });
      history.replaceState(null, '', location.pathname + location.search);
    });
  }
})();
