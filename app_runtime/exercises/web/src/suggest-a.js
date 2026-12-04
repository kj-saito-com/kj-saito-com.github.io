// 案A：ブラウザから、契約先の備品カタログを直接呼ぶ（レビューの対象。教材用の架空の URL）
const CATALOG_URL = 'https://catalog.example/items';
const CATALOG_API_KEY = process.env.CATALOG_API_KEY;

export async function findItemNames(keyword) {
  const response = await fetch(`${CATALOG_URL}?q=${encodeURIComponent(keyword)}`, {
    headers: { 'X-Api-Key': CATALOG_API_KEY },
  });
  const items = await response.json();
  return items.map((item) => item.name);
}
