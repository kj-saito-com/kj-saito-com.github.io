// 案B：ブラウザからは、備品申請アプリに品名の候補を聞く
const form = document.querySelector('#suggest');
const list = document.querySelector('#names');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const keyword = new FormData(form).get('q');
  const response = await fetch(`/item-names?q=${encodeURIComponent(keyword)}`);
  const names = await response.json();
  list.replaceChildren(...names.map((name) => Object.assign(document.createElement('li'), { textContent: name })));
});
