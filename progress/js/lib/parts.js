// 問題文・決まりの部品（段落・見出し・箇条書き・表・コード・引用）を組み立てる（仕様/段3b_診断と提出.md §6）。
// make(tag, props, ...children) は common.js の el（文字列の子はテキストノードになる）。node --test では偽の make を渡す
function inline(make, xs) {
  return xs.map((x) => {
    if (typeof x === 'string') return x;
    if (typeof x.code === 'string') return make('code', {}, x.code);
    if (typeof x.strong === 'string') return make('strong', {}, x.strong);
    throw new Error('知らない文字の部品');
  });
}

export function renderParts(make, parts) {
  return parts.map((p) => {
    switch (p.t) {
      case 'p': return make('p', {}, ...inline(make, p.x));
      case 'h': return make('p', { className: 'part-heading' }, ...inline(make, p.x));
      case 'ul':
      case 'ol': return make(p.t, {}, ...p.items.map((item) => make('li', {}, ...renderParts(make, item))));
      case 'code': return make('pre', {}, make('code', {}, p.text));
      case 'quote': return make('blockquote', {}, ...renderParts(make, p.blocks));
      case 'table': return make('table', {},
        make('thead', {}, make('tr', {}, ...p.head.map((c) => make('th', {}, ...inline(make, c))))),
        make('tbody', {}, ...p.rows.map((r) => make('tr', {}, ...r.map((c) => make('td', {}, ...inline(make, c)))))));
      default: throw new Error(`知らない部品：${p.t}`);
    }
  });
}
