// 質問パネルの起動部品：メッセージの検証と、送ってよい選択だけを取り出すことを確かめる。
// 選択のテストは、必要な機能だけを持つ小さな DOM の代わりで行う（ブラウザでの見た目と操作は、手元のプレビューで確かめる）。
// 実行：node --test .github/tutor-launcher-check/test_launcher.js
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const T = require(path.join(__dirname, '..', '..', 'assets', 'tutor-launcher', 'launcher.js'));

const ORIGIN = 'http://127.0.0.1:8765';
const NONCE = '0f8fad5b-d9cb-469f-a165-70867728950e';
const OTHER = '7c9e6679-7425-40de-944b-e07fc1f90ae7';
const ready = (nonce = NONCE) => ({ v: 1, type: 'tutor.ready', nonce });

/* ---------- メッセージ ---------- */
function setup() {
  const sent = [];
  const calls = [];
  const frame = { postMessage: (data, target) => sent.push({ data, target }) };
  const state = { frame };
  const bridge = T.createBridge({
    origin: ORIGIN,
    frameWindow: () => state.frame,
    onReady: () => calls.push('ready'),
    onGoto: (a) => calls.push('goto:' + a),
    onClose: () => calls.push('close'),
  });
  const receive = (data, extra) => bridge.receive({ data, origin: ORIGIN, source: frame, ...extra });
  return { sent, calls, state, bridge, receive };
}

test('つなぐ先は、決めた origin だけ', () => {
  assert.deepEqual(T.ALLOWED_ORIGINS, [ORIGIN]);
});

test('約束どおりの形のメッセージだけを受け取る', () => {
  assert.deepEqual(T.parseMessage(ready()), { type: 'tutor.ready', nonce: NONCE });
  const goto = { v: 1, type: 'tutor.goto', nonce: NONCE, anchor: '見出し-1' };
  assert.equal(T.parseMessage(goto).anchor, '見出し-1');
  const bad = [
    null, 'tutor.ready', [], {}, { ...ready(), v: '1' }, { ...ready(), v: 2 }, { ...ready(), type: 'tutor.other' },
    { ...ready(), nonce: 'short' }, { ...ready(), nonce: 'a'.repeat(129) }, { ...ready(), nonce: 1 }, { ...ready(), extra: 1 },
    { ...goto, anchor: '' }, { ...goto, anchor: 'a'.repeat(201) }, { ...goto, anchor: 1 }, { v: 1, type: 'tutor.goto', nonce: NONCE },
  ];
  for (const data of bad) assert.equal(T.parseMessage(data), null, JSON.stringify(data));
});

test('origin か送り主が違うメッセージは使わない', () => {
  const s = setup();
  s.receive(ready(), { origin: 'http://localhost:8765' });
  s.receive(ready(), { origin: ORIGIN + '.example.com' });
  s.receive(ready(), { origin: 'null' });
  s.receive(ready(), { source: {} });
  s.state.frame = null;
  s.receive(ready(), { source: null });
  assert.deepEqual(s.calls, []);
});

test('ready の前と、nonce が違うときは、移動も閉じるもしない', () => {
  const s = setup();
  s.receive({ v: 1, type: 'tutor.close', nonce: NONCE });
  s.receive(ready());
  s.receive({ v: 1, type: 'tutor.close', nonce: OTHER });
  s.receive({ v: 1, type: 'tutor.goto', nonce: NONCE, anchor: 'a' });
  s.receive({ v: 1, type: 'tutor.close', nonce: NONCE });
  assert.deepEqual(s.calls, ['ready', 'goto:a', 'close']);
  s.receive(ready(OTHER));  // iframe が読み込み直されたら、新しい nonce に替える
  s.receive({ v: 1, type: 'tutor.close', nonce: NONCE });
  assert.deepEqual(s.calls, ['ready', 'goto:a', 'close', 'ready']);
});

test('ready のあとだけ、決めた形と宛先で送る', () => {
  const s = setup();
  const context = { path: '/object_memory/day1', anchor: 'x', text: '本文', state: 'ok' };
  assert.equal(s.bridge.send(context), false);
  s.receive(ready());
  assert.equal(s.bridge.send(context), true);
  assert.deepEqual(s.sent, [{
    data: { v: 1, type: 'tutor.context', nonce: NONCE, path: '/object_memory/day1', anchor: 'x', selected_text: '本文' },
    target: ORIGIN,
  }]);
  s.bridge.reset();
  assert.equal(s.bridge.send(context), false);
});

/* ---------- 小さな DOM の代わり ---------- */
class FakeNode {
  constructor(doc, tag, attrs, children) {
    Object.assign(this, { ownerDocument: doc, tag, attrs, childNodes: [], parentElement: null, nodeType: 1 });
    for (const c of children) {
      const child = typeof c === 'string' ? new FakeNode(doc, '#text', {}, []) : c;
      if (typeof c === 'string') Object.assign(child, { nodeType: 3, data: c });
      child.parentElement = this;
      this.childNodes.push(child);
    }
  }
  get id() { return this.attrs.id || ''; }
  matches(selector) {
    return selector.split(',').map((s) => s.trim()).some((s) => {
      if (s === 'details:not([open])') return this.tag === 'details' && !('open' in this.attrs);
      if (s.startsWith('.')) return (this.attrs.class || '').split(' ').includes(s.slice(1));
      if (s.startsWith('[')) return s.slice(1, -1) in this.attrs;
      return this.tag === s;
    });
  }
  closest(selector) { return this.matches(selector) ? this : this.parentElement && this.parentElement.closest(selector); }
  contains(node) { return node === this || (!!node && !!node.parentElement && this.contains(node.parentElement)); }
  all() { return this.childNodes.flatMap((c) => [c, ...c.all()]); }
  querySelectorAll(selector) { return this.all().filter((n) => n.nodeType === 1 && n.matches(selector)); }
  getClientRects() { return this.closest('[data-css-none]') ? [] : [1]; }
  compareDocumentPosition(node) { return this.open < node.open ? 4 : 2; }
  getBoundingClientRect() { return { top: Number(this.attrs.top || 0) }; }
}

/* 文書の中の位置を1つの数で表す。文字の途中は、その文字のノードの open と close の間になる */
function position(node, offset) {
  if (node.nodeType === 3) return node.open + (offset + 0.5) / (node.data.length + 1);
  return offset < node.childNodes.length ? node.childNodes[offset].open - 0.5 : node.close - 0.5;
}
class FakeRange {
  constructor(a, i, b, j) { this.setStart(a, i); this.setEnd(b, j); }
  setStart(node, offset) { this.startContainer = node; this.startOffset = offset; }
  setEnd(node, offset) { this.endContainer = node; this.endOffset = offset; }
  cloneRange() { return new FakeRange(this.startContainer, this.startOffset, this.endContainer, this.endOffset); }
  get commonAncestorContainer() {
    let n = this.startContainer;
    while (!n.contains(this.endContainer)) n = n.parentElement;
    return n;
  }
  intersectsNode(node) {
    return node.open < position(this.endContainer, this.endOffset) && node.close > position(this.startContainer, this.startOffset);
  }
}

const doc = {
  createTreeWalker(base) {
    const texts = base.all().filter((n) => n.nodeType === 3);
    return { nextNode: () => texts.shift() || null };
  },
  getElementById: (id) => doc.body.all().find((n) => n.id === id) || null,
};
const el = (tag, attrs, ...children) => new FakeNode(doc, tag, attrs, children);
const win = { getComputedStyle: () => ({ visibility: 'visible' }) };

function page(...children) {
  const article = el('article', { id: 'article' }, ...children);
  doc.body = el('body', {}, el('nav', {}, 'メニュー'), article, el('footer', {}, 'フッター'));
  let tick = 0;
  (function number(n) { n.open = ++tick; n.childNodes.forEach(number); n.close = ++tick; tick++; })(doc.body);
  return article;
}
const textNode = (part) => doc.body.all().find((n) => n.nodeType === 3 && n.data.includes(part));
function read(article, from, to, extra) {
  const a = textNode(from);
  const b = textNode(to);
  const range = new FakeRange(a, a.data.indexOf(from), b, b.data.indexOf(to) + to.length);
  return T.readSelection(article, { rangeCount: 1, isCollapsed: false, getRangeAt: () => range, ...extra }, win);
}

/* ---------- 選択 ---------- */
test('本文の選択は、段落をまたいでも送れる', () => {
  const article = page(el('p', {}, '前の文。はじめ'), '\n', el('p', {}, '途中'), '\n', el('p', {}, 'おわり。後の文'));
  assert.equal(read(article, 'はじめ', 'おわり').text, 'はじめ\n途中\nおわり');
  assert.equal(read(article, '途', '途').text, '途');
});

test('選択なし・離れた複数の選択・本文の外にかかる選択は送らない', () => {
  const article = page(el('p', {}, '本文'));
  assert.equal(read(article, '本文', '本文', { isCollapsed: true }).state, 'none');
  assert.equal(read(article, '本文', '本文', { rangeCount: 0 }).state, 'none');
  for (const got of [read(article, '本文', '本文', { rangeCount: 2 }), read(article, 'メニュー', '本文'),
    read(article, '本文', 'フッター'), read(article, 'メニュー', 'フッター'), read(article, 'フッター', 'フッター')]) {
    assert.equal(got.state, 'blocked');
    assert.equal(got.text, '');
  }
});

test('折りたたみ・隠した部分・演習の部品・フォームは、中だけでも、またいでも送らない', () => {
  const cases = [
    ['details', {}], ['details', { open: '' }], ['div', { hidden: '' }], ['div', { 'data-after': 'q' }],
    ['div', { 'data-sim': 'day2' }], ['div', { 'data-memo': 'q' }], ['div', { 'data-choice': 'q' }], ['div', { 'data-trace': '' }],
    ['div', { contenteditable: '' }], ['form', {}], ['button', {}], ['select', {}], ['div', { 'data-css-none': '' }],
  ];
  for (const [tag, attrs] of cases) {
    const name = tag + JSON.stringify(attrs);
    const article = page(el('p', {}, '前の文'), el(tag, attrs, el('p', {}, '答え')), el('p', {}, '後の文'));
    for (const [from, to] of [['前の文', '後の文'], ['前の文', '答'], ['え', '後の文'], ['答', 'え']]) {
      const got = read(article, from, to);
      assert.equal(got.state, 'blocked', `${name} ${from}〜${to}`);
      assert.equal(got.text, '');
    }
    assert.equal(read(article, '前の文', '前の文').text, '前の文', name);
    assert.equal(read(article, '後の文', '後の文').text, '後の文', name);
  }
});

test('折りたたみの見出し（summary）の1文字だけにかかる選択も、開閉に関係なく送らない', () => {
  for (const attrs of [{}, { open: '' }]) {
    const article = page(el('p', {}, '前の文'),
      el('details', attrs, el('summary', {}, '開く'), el('p', {}, '答え'), el('ul', {}, el('li', {}, '補足'))), el('p', {}, '後の文'));
    for (const [from, to] of [['前の文', '開'], ['く', '後の文'], ['開', '開'], ['足', '後の文'], ['前の文', '後の文']]) {
      const got = read(article, from, to);
      assert.equal(got.state, 'blocked', `${JSON.stringify(attrs)} ${from}〜${to}`);
      assert.equal(got.text, '');
    }
  }
});

test('文字のない入力欄をまたぐ選択も送らない', () => {
  for (const tag of ['input', 'textarea', 'iframe']) {
    const article = page(el('p', {}, '前の文'), el(tag, {}), el('p', {}, '後の文'));
    assert.equal(read(article, '前の文', '後の文').state, 'blocked', tag);
  }
});

test('3回クリックで選択の終わりが折りたたみの先頭に届いても、前の段落だけなら送れる', () => {
  const article = page(el('p', {}, '前の文'), '\n', el('details', {}, el('summary', {}, '答え')));
  const range = new FakeRange(textNode('前の文'), 0, article.childNodes[2], 0);
  assert.equal(T.readSelection(article, { rangeCount: 1, isCollapsed: false, getRangeAt: () => range }, win).text, '前の文');
});

test('見出しの # とコピーボタンは、選択に入っていても文章に含めない', () => {
  const article = page(
    el('h2', {}, '見出し', el('a', { class: 'heading-anchor' }, '#')), '\n',
    el('div', {}, el('pre', {}, 'int x;'), el('div', { class: 'code-tools' }, el('button', {}, 'コピー'))), '\n', el('p', {}, '後の文'));
  assert.deepEqual(read(article, '見出し', '後の文').text, '見出し\nint x;\n後の文');
});

test('長い選択は1000字までにし、文字の途中で切らない', () => {
  let article = page(el('p', {}, '始' + 'あ'.repeat(998) + '終'));
  assert.equal(read(article, '始', '終').state, 'ok');
  article = page(el('p', {}, '始' + 'あ'.repeat(1500) + '終'));
  const got = read(article, '始', '終');
  assert.equal(got.state, 'cut');
  assert.equal(got.text.length, T.MAX_TEXT);
  assert.equal(T.cut('あ'.repeat(999) + '😀', 1000), 'あ'.repeat(999));
});

/* ---------- 見出しと移動先 ---------- */
test('選択の直前か、今読んでいる見出しの id を渡す。なければ空文字', () => {
  const article = page(el('p', {}, '導入'), el('h2', { id: 'one', top: -50 }, '1'), el('p', {}, '本文1'),
    el('h2', { id: 'two', top: 600 }, '2'), el('p', {}, '本文2'));
  assert.equal(T.currentAnchor(article, textNode('導入')), '');
  assert.equal(T.currentAnchor(article, textNode('本文1')), 'one');
  assert.equal(T.currentAnchor(article, textNode('本文2')), 'two');
  assert.equal(T.currentAnchor(article, null), 'one');
});

test('移動先は、本文にあって見えている id だけ', () => {
  const article = page(el('h2', { id: 'shown' }, '1'), el('details', { id: 'answer' }, el('p', { id: 'closed' }, '答え')),
    el('details', { open: '' }, el('p', { id: 'opened' }, '開いた答え')), el('p', { id: 'none', 'data-css-none': '' }, 'x'));
  doc.body.childNodes[0].attrs.id = 'menu';
  for (const id of ['shown', 'answer', 'opened']) assert.equal(T.findTarget(article, id, win).id, id);
  for (const id of ['closed', 'none', 'menu', 'article', 'missing']) assert.equal(T.findTarget(article, id, win), null, id);
});
