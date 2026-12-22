// 画面の共通の処理（仕様/段4a_土台と管理画面.md §4・§5・§6.2・§8）
// - 動的な文字列はすべて textContent（テキストノード）で描く。HTML の文字列から要素を作らない
// - 「つながない」設定（mode: 'preview'）のときは、Supabase のクライアントを作らない
import { classifyError } from './lib/errors.js';
import { selectAll, latestOnly } from './lib/fetch.js';
import { clearDrafts } from './lib/drafts.js';

export { selectAll, latestOnly };

export const ENTRY = '/progress/';
export const ADMIN_TOP = '/progress/admin/';
export const UNAVAILABLE = '利用できません。管理者に連絡してください';
export const PREVIEW_NO_DATA = '準備中のため、データは表示しません';
export const LOGOUT_FAILED = 'ログアウトできませんでした。もう一度お試しください';

const config = window.PORTAL_CONFIG || { mode: 'preview' };

// 手元・本番の設定のときだけつなぐ（それ以外はすべて「つながない」）
export function isConnected() {
  return (config.mode === 'local' || config.mode === 'production')
    && typeof config.supabaseUrl === 'string' && typeof config.publishableKey === 'string';
}

// 要素を作る。文字列の子は textContent（テキストノード）で入れる
export function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'className') node.className = v;
    else if (k === 'text') node.textContent = v;
    else if (k.startsWith('on')) throw new Error('イベントは addEventListener で付ける');
    else if (k === 'disabled' || k === 'checked' || k === 'selected') node[k] = Boolean(v);
    else if (k === 'value') node.value = v;
    else node.setAttribute(k, v === true ? '' : String(v));
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined || c === false) continue;
    node.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return node;
}

export function clear(node) {
  node.replaceChildren();
}

// 「編集中」の表示：HTML に固定の要素（#preview-banner）を置き、つながるときだけ消す（§6.2）
export function setupBanner() {
  const banner = document.getElementById('preview-banner');
  if (banner && isConnected()) banner.remove();
}

// Supabase のクライアント。つながない設定では作らない（null）
export function createClientOrNull() {
  if (!isConnected()) return null;
  return window.supabase.createClient(config.supabaseUrl, config.publishableKey, {
    auth: { flowType: 'pkce' },   // 必須（既定は implicit。戻りの URL にトークンが載る）
    db: { schema: 'api' },        // API に出しているスキーマは api だけ（段3d。既定は public）
  });
}

// セッションと、自分のプロフィールの1行。停止中・プロフィールの無い人は profile が null（区別しない。決定8）
export async function loadMe(client) {
  const { data, error } = await client.auth.getSession();
  if (error || !data.session) return { session: null, profile: null };
  const { data: profile, error: perr } = await client
    .from('profiles').select('id, code, display_name, role, active')
    .eq('id', data.session.user.id).maybeSingle();
  if (perr) throw perr;
  return { session: data.session, profile };
}

let signingOut = false;   // この画面のログアウトの操作の間（書きかけを消してから移るため、下の見張りは動かさない）

// 画面を開いた人（userId）と、今このブラウザでログインしている人が同じかを見張る（Codex 段3b の指摘 P1-1）。
// 別のタブでのログアウト・別の人のログイン（supabase-js の知らせと localStorage の変化）、前のページに戻ったとき、タブに戻ったときに見る。
// 違えば onLeave を1度だけ呼ぶ。返す rpc は、送る直前に人を確かめ、確かめたその人のトークンで送る
export function watchUser(client, userId, onLeave) {
  let left = false;
  const never = () => new Promise(() => {});   // 離れた画面には、結果を返さない
  const see = (id) => {
    if (id === userId || left || signingOut) return;
    left = true;
    onLeave();
  };
  client.auth.onAuthStateChange((event, session) => see(session?.user.id ?? null));
  window.addEventListener('storage', (e) => {
    if (e.key !== null && !e.key.endsWith('-auth-token')) return;
    let id = null;
    try { id = JSON.parse(e.newValue)?.user?.id ?? null; } catch { /* 読めなければ、ログインしていないとみなす */ }
    see(id);
  });
  const look = async () => {
    const { data, error } = await client.auth.getSession();
    if (!error) see(data.session?.user.id ?? null);
  };
  window.addEventListener('pageshow', (e) => { if (e.persisted) look(); });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') look(); });
  return {
    alive: () => !left,
    async rpc(name, args) {
      const { data, error } = await client.auth.getSession();
      if (error) return { data: null, error };   // 確かめられないときは送らない
      const id = data.session?.user.id ?? null;
      see(id);
      if (id !== userId || left) return never();
      const result = await client.rpc(name, args).setHeader('Authorization', `Bearer ${data.session.access_token}`);
      return left ? never() : result;
    },
  };
}

// ログアウト。失敗したら（セッションが残る）入口に移らず、決まった文言を出す（Codex の指摘 P2-7 の後の決定7）
export async function logout(client, button) {
  button.disabled = true;
  document.getElementById('logout-error')?.remove();
  let failed = false;
  let userId = null;
  signingOut = true;
  try {
    userId = (await client.auth.getSession()).data.session?.user.id ?? null;
    const { error } = await client.auth.signOut();   // 既定の範囲（global＝その人のすべてのセッション。決定11）
    failed = Boolean(error);
  } catch {
    failed = true;
  }
  if (!failed) {
    if (userId) clearDrafts(localStorage, userId);   // 書きかけの答えは、ログアウトの操作で消す（段3b §6）
    location.replace(ENTRY);
    return;
  }
  signingOut = false;
  button.disabled = false;
  button.after(el('p', { id: 'logout-error', className: 'notice notice-error', role: 'alert', text: LOGOUT_FAILED }));
}

// お知らせ（成功・拒否）を出す。title・message とも textContent
export function showNotice(container, { title, message = '', kind = 'ok' }) {
  clear(container);
  container.append(el('div', { className: `notice notice-${kind}` },
    el('p', { className: 'notice-title', text: title }),
    message ? el('p', { className: 'notice-message', text: message }) : null));
}

// 送っている間は、ページ（main）の中のボタン・入力欄をすべて押せなくする（二重に送らない。Codex の指摘 P2-3 の後の決定3）。
// 終わったら、押せなくしたもののうち画面に残っているものを戻す（描き直したものは新しく作られる）
export async function whileBusy(root, fn) {
  const controls = [...root.querySelectorAll('button, input, select, textarea')].filter((c) => !c.disabled);
  for (const c of controls) c.disabled = true;
  root.setAttribute('aria-busy', 'true');
  try {
    return await fn();
  } finally {
    root.removeAttribute('aria-busy');
    for (const c of controls) if (c.isConnected) c.disabled = false;
  }
}

// 画面の中で確かめる（ブラウザのダイアログは使わない）。はい → onYes（送っている間はページの操作を止める）。
// 送る値は、確認を出す前に呼ぶ側で決めておき、確認の文に出したものを onYes でそのまま送る（決定3）
// onClose（任意）：確認が閉じたとき（はいの後・やめる・別の確認に置き換わったとき）に1回だけ呼ぶ（#48 の1）
const confirmClosers = new WeakMap();
export function confirmBox(container, text, onYes, onClose) {
  confirmClosers.get(container)?.();
  clear(container);
  const yes = el('button', { type: 'button', className: 'primary', text: 'はい' });
  const no = el('button', { type: 'button', text: 'やめる' });
  const box = el('div', { className: 'confirm', role: 'alertdialog' }, el('p', { text }), yes, ' ', no);
  let closed = false;
  const close = () => {
    if (closed) return;
    closed = true;
    box.remove();
    if (confirmClosers.get(container) === close) confirmClosers.delete(container);
    onClose?.();
  };
  confirmClosers.set(container, close);
  yes.addEventListener('click', async () => {
    try {
      await whileBusy(container.closest('main') ?? document.body, onYes);
    } finally {
      close();
    }
  });
  no.addEventListener('click', close);
  container.append(box);
  yes.focus();
}

export function showUnavailable(main, client) {
  clear(main);
  main.append(el('h1', { text: '研修ポータル' }), el('p', { className: 'unavailable', text: UNAVAILABLE }), logoutButton(client));
}

export function logoutButton(client) {
  const b = el('button', { type: 'button', id: 'logout', text: 'ログアウト' });
  b.addEventListener('click', () => logout(client, b));
  return b;
}

// 役割の決まった画面の入り方。その役割でなければ入口に戻す。つながない設定では「準備中」を出して null
export async function initPage(roles) {
  setupBanner();
  const main = document.getElementById('content');
  const notice = document.getElementById('notice');
  const client = createClientOrNull();
  if (!client) {
    main.append(el('p', { className: 'preview-no-data', text: PREVIEW_NO_DATA }));
    return null;
  }
  const { session, profile } = await loadMe(client);
  if (!session) { location.replace(ENTRY); return null; }
  const who = document.getElementById('who');
  const onLeave = [];   // 画面を離れるときにすること（動いている SQL を止めるなど）
  const { alive, rpc } = watchUser(client, session.user.id, () => {
    for (const fn of onLeave) fn();
    if (who) clear(who);
    clear(document.querySelector('main'));   // 前の人の答え・講師だけの情報を、移る前に消す。書きかけ（localStorage）は消さない
    location.replace(ENTRY);
  });
  if (!profile) { showUnavailable(document.querySelector('main'), client); return null; }
  if (!roles.includes(profile.role)) { location.replace(ENTRY); return null; }
  if (who) {
    who.append(el('span', { text: `${profile.display_name ?? ''}（${profile.code}）` }), ' ', logoutButton(client));
  }
  // 書くときは client.rpc ではなく rpc を使う（送る直前に人を確かめる）
  return { client, profile, main, notice, roles, alive, rpc, onLeave };
}

export function initAdminPage() {
  return initPage(['admin']);
}

// 停止・降格されたかもしれないときに、自分のプロフィールを読み直す。この画面に居てよければ true。
// そうでなければ入口に移るか「使えません」を出して false（handleError の拒否と、提出の後の読み直し〔Codex 段4b の指摘 P2-5〕で使う）
export async function recheckMe(ctx) {
  const { session, profile } = await loadMe(ctx.client);
  if (!ctx.alive()) return false;
  if (!session) { location.replace(ENTRY); return false; }
  if (!profile) { showUnavailable(document.querySelector('main'), ctx.client); return false; }
  if (!ctx.roles.includes(profile.role)) { location.replace(ENTRY); return false; }
  return true;
}

// 拒否・失敗の扱い（§8.2）。prefix は在籍の記号など（§8.3）
export async function handleError(ctx, error, prefix = '') {
  if (!ctx.alive()) return;   // 利用者が変わって離れた画面には、何も出さない
  const c = classifyError(error);
  if (c.kind === 'session') { location.replace(ENTRY); return; }
  if (c.kind === 'forbidden' && !(await recheckMe(ctx))) return;
  const message = c.kind === 'other' || !prefix ? c.message : `${prefix}：${c.message}`;
  showNotice(ctx.notice, { title: c.title, message, kind: 'error' });
}

export function nameOf(profile) {
  return profile ? `${profile.display_name ?? ''}（${profile.code}）` : '';
}
