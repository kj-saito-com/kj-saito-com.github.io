// エラーの見せ方（仕様/段4a_土台と管理画面.md §8）。DOM を使わない
// SQLSTATE で3つに分ける。DB の message は言い換えない。details と hint は返さない（画面に出さない）

export const TITLE_FORBIDDEN = 'この操作の権限がありません';
export const TITLE_REJECTED = '受け付けられませんでした';
export const TITLE_OTHER = '処理できませんでした。時間をおいてもう一度お試しください';

// error：supabase-js の error（code・message・details・hint）か、通信の失敗の Error
// 戻り値：{ kind: 'forbidden' | 'rejected' | 'session' | 'other', title, message }
export function classifyError(error) {
  const code = error && typeof error.code === 'string' ? error.code : '';
  const message = error && typeof error.message === 'string' ? error.message : '';
  if (code === '42501') return { kind: 'forbidden', title: TITLE_FORBIDDEN, message };
  if (code === '22023') return { kind: 'rejected', title: TITLE_REJECTED, message };
  // セッション切れ（PostgREST の JWT の期限切れ・不正）
  const session = code === 'PGRST301' || code === 'PGRST302' || code === 'PGRST303' || /JWT expired/i.test(message);
  return {
    kind: session ? 'session' : 'other',
    title: TITLE_OTHER,
    message: code ? `SQLSTATE: ${code}` : '',
  };
}

// 在籍を対象にした RPC の拒否には、対象の在籍の記号を前に付ける（§8.3）。
// 記号の無い自習の在籍は「自習の在籍 <ID>」
export function enrollmentLabel(enrollment) {
  return enrollment.code ? enrollment.code : `自習の在籍 ${enrollment.id}`;
}

export function withEnrollment(enrollment, message) {
  return `${enrollmentLabel(enrollment)}：${message}`;
}
