/* カリキュラムサイトの動き：メニューの開閉、このページの目次、見出しのリンク、発展の折りたたみ、コードのコピー、先頭へ戻る */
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

    /* ---------- 発展の節・演習を折りたたむ ----------
       「発展」の付いた見出しは残し、次の同じ段（か上の段）の見出しまでを <details> に入れて閉じておく。
       JavaScript が動かないときは、そのまま全部見える */
    var advBodies = [];
    /* ページ内検索で、閉じた中の文字も見つけて自動で開くブラウザか。
       同じころに入った beforematch イベントの有無で見分ける。だめなら、検索できるように開いたままにする */
    var findsInClosed = 'onbeforematch' in document.documentElement;
    Array.prototype.forEach.call(article.querySelectorAll('h2 > .sec-adv, h3 > .sec-adv'), function (mark) {
      var heading = mark.parentNode;
      var box = document.createElement('details');
      box.open = !findsInClosed;
      var boxSummary = document.createElement('summary');
      box.appendChild(boxSummary);
      var next = heading.nextSibling;
      while (next && !(/^H[1-6]$/.test(next.nodeName) && next.nodeName <= heading.nodeName)) {
        var following = next.nextSibling;
        box.appendChild(next);
        next = following;
      }
      /* 閉じたままでも中身が分かるように、印の data-about（中身の一言）か、中の小見出しを並べて出す */
      var subTitles = Array.prototype.map.call(box.querySelectorAll('h3'), function (h3) { return h3.textContent.replace(/#$/, '').trim(); });
      boxSummary.textContent = mark.getAttribute('data-about') || subTitles.join('／') || heading.textContent.replace(/\s*発展\s*#?$/, '').trim();
      heading.parentNode.insertBefore(box, next);
      advBodies.push({ heading: heading, box: box });
    });

    if (advBodies.length) {
      /* 目次やほかのページから、発展の見出しや、閉じた中の見出しへ飛んだときは、開いてから移る */
      var openLinked = function () {
        var target = null;
        try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) {}
        if (!target) return;
        var opened = false;
        advBodies.forEach(function (adv) {
          if (!adv.box.open && (adv.heading === target || adv.box.contains(target))) {
            adv.box.open = true;
            opened = true;
          }
        });
        if (opened) target.scrollIntoView();
      };
      openLinked();
      window.addEventListener('hashchange', openLinked);
      /* 同じ見出しへのリンクをもう一度押したときは hashchange が起きないので、ここで開く */
      document.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;   /* 別のタブなどで開くときは、このページを動かさない */
        var link = e.target.closest && e.target.closest('a[href]');
        if (link && link.hash && link.href === location.href) openLinked();
      });

      /* 印刷するときは全部開き、終わったら元に戻す */
      var openedForPrint = [];
      window.addEventListener('beforeprint', function () {
        advBodies.forEach(function (adv) {
          if (!adv.box.open) { adv.box.open = true; openedForPrint.push(adv.box); }
        });
      });
      window.addEventListener('afterprint', function () {
        openedForPrint.forEach(function (box) { box.open = false; });
        openedForPrint = [];
      });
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
        btn.textContent = 'コピー';
        btn.addEventListener('click', function () {
          navigator.clipboard.writeText(code.innerText.replace(/\n$/, '')).then(function () {
            btn.textContent = 'コピーしました';
            btn.classList.add('is-done');
            setTimeout(function () { btn.textContent = 'コピー'; btn.classList.remove('is-done'); }, 1600);
          });
        });
        tools.appendChild(btn);
      }
      if (tools.childNodes.length) {
        block.classList.add('has-tools');
        block.appendChild(tools);
      }
    });
  }

  /* ---------- 実行を追う図（書き方は _includes/trace-controls.html） ----------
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
