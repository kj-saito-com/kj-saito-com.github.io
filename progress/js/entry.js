// 入口 /progress/（仕様/段4a_土台と管理画面.md §2・§4）
// ログインのボタン、LINE WORKS からの戻り（?code= は supabase-js の detectSessionInUrl が換える。換えられなかったとき・?error= は決まった文言だけ）、
// 役割ごとの最初の画面への出し分け、停止中・プロフィールの無い人の表示、ログアウト
import {
  ENTRY, ADMIN_TOP, el, clear, setupBanner, createClientOrNull, loadMe, showUnavailable, logoutButton, watchUser,
} from './common.js';

export const LOGIN_FAILED = 'ログインできませんでした。もう一度お試しください';

const main = document.querySelector('main');
const status = document.getElementById('status');
const loginButton = document.getElementById('login');

// 戻りの URL の値（code・error・error_description）は画面に出さず、読んだ後に URL から消す
function cleanUrl() {
  if (location.search || location.hash) history.replaceState(null, '', ENTRY);
}

async function start() {
  setupBanner();
  const params = new URLSearchParams(location.search);
  const failed = params.has('error') || params.has('error_description');
  const returned = params.has('code');   // LINE WORKS から戻ってきた（code をセッションに換える）

  const client = createClientOrNull();
  if (!client) {
    // つながない設定：ボタンは HTML のとおり押せない「準備中」のまま。Supabase には何も送らない
    cleanUrl();
    return;
  }

  let me;
  try {
    me = await loadMe(client);   // getSession は、supabase-js が URL の code を換え終わるのを待つ
  } finally {
    cleanUrl();
  }
  // ?code= がセッションにならなかったときも、決まった文言を出す（Codex の指摘 P3-9 の後の決定9）
  if (failed || (returned && !me.session)) {
    status.append(el('p', { className: 'notice notice-error', text: LOGIN_FAILED }));
  }
  if (!me.session) {
    loginButton.textContent = 'LINE WORKS でログイン';
    loginButton.disabled = false;
    loginButton.addEventListener('click', async () => {
      loginButton.disabled = true;
      // 戻り先は入口に固定する（ログインの前のページには戻さない。決定10）
      const { error } = await client.auth.signInWithOAuth({
        provider: 'custom:lineworks',
        options: { redirectTo: new URL(ENTRY, location.origin).href },
      });
      if (error) {
        loginButton.disabled = false;
        clear(status);
        status.append(el('p', { className: 'notice notice-error', text: LOGIN_FAILED }));
      }
    });
    return;
  }
  watchUser(client, me.session.user.id, () => { clear(main); location.replace(ENTRY); });   // 別のタブで人が変わったら、出し直す
  loginButton.remove();
  if (!me.profile) { showUnavailable(main, client); return; }
  switch (me.profile.role) {
    case 'admin':
      location.replace(ADMIN_TOP);
      return;
    case 'teacher':
      // 段4b：「講師のボードは準備中」をボードへのリンクに替えた
      main.append(el('p', {}, el('a', { href: '/progress/board/', text: '講師のボード' })),
        el('p', {}, el('a', { href: '/progress/teacher/diagnosis/', text: '診断' })));
      break;
    default:
      // 段4c：「/me は準備中です」を自分の記録へのリンクに替えた（受講者の入口だけ）
      main.append(el('p', {}, el('a', { href: '/progress/me/', text: '自分の記録' })),
        el('p', {}, el('a', { href: '/progress/diagnosis/', text: '診断' })));
  }
  main.append(el('p', { text: `${me.profile.display_name ?? ''}（${me.profile.code}）でログインしています` }), logoutButton(client));
}

start().catch(() => {
  clear(status);
  status.append(el('p', { className: 'notice notice-error', text: '処理できませんでした。時間をおいてもう一度お試しください' }));
});
