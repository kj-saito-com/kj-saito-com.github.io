// 書いている途中の答え（仕様/段3b_診断と提出.md §6 [決定11][決定2-7]）。ブラウザの localStorage に、人・回・問題ごとに分けて置く。
// 残すのは提出する前の分だけ。セッションが切れただけでは消さない（ログインし直して続けられる）
const PREFIX = 'portal-draft:';

export function draftKey(userId, roundId, problemId) {
  return `${PREFIX}${userId}:${roundId}:${problemId}`;
}

export function readDraft(storage, key, parts) {
  try {
    const v = JSON.parse(storage.getItem(key));
    return Array.isArray(v) && v.length === parts && v.every((x) => typeof x === 'string') ? v : null;
  } catch {
    return null;
  }
}

// 出した答えと同じ（または何も書いていない）なら残さない。残せなかったら false
export function saveDraft(storage, key, answers, submitted) {
  try {
    const base = submitted ?? answers.map(() => '');
    if (answers.every((a, i) => a === base[i])) storage.removeItem(key);
    else storage.setItem(key, JSON.stringify(answers));
    return true;
  } catch {
    return false;
  }
}

// 出した答えの書きかけを消す。出している間に別の答えが書かれていたら残す（Codex の指摘 P2-1）
export function dropDraft(storage, key, sent) {
  if (storage.getItem(key) === JSON.stringify(sent)) storage.removeItem(key);
}

// その人の書きかけのうち、keep（キーの集まり）に無いものを消す。keep を渡さなければ全部（ログアウト）
export function clearDrafts(storage, userId, keep = new Set()) {
  const mine = `${PREFIX}${userId}:`;
  const keys = Array.from({ length: storage.length }, (_, i) => storage.key(i));
  for (const k of keys) if (k?.startsWith(mine) && !keep.has(k)) storage.removeItem(k);
}
