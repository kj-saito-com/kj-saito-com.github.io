// Worker を1回ごとに作って SQL を動かす（仕様/段3b_診断と提出.md §5.3・§5.4）。5秒で終わらなければ止める
export const TIMEOUT_MS = 5000;
export const LOAD_TIMEOUT_MS = 60000;   // PGlite の読み込みと用意の SQL の分。実行とは別に数える
export const SHOW_ROWS = 100;
export const COMPARE_ROWS = 1000;
export const ENGINE = 'PGlite 0.6.3';

const LOAD_FAILED = 'SQL を動かす準備ができませんでした';
const running = new Set();

// 動いている Worker を全部止める（利用者が変わったとき。結果は返らない）
export function stopAllSql() {
  for (const stop of running) stop();
}

// mode：'run'（読む。複数の文でもよい）・'answer'（書く・直す。1文）・'compare'（講師の実行し直し。1文）
// 戻り値：{ type: 'done', results, tables } | { type: 'error', code, message } | { type: 'timeout' } | { type: 'too_large' }
// Worker の準備ができなかったとき（読み込みの失敗・時間切れ）は例外にする（受講者の SQL のエラーと混ぜない）。
// 準備ができた後に Worker が止まったときは、その SQL のエラーとして返す
export function runSql({ mode, setup, sql, check = null }) {
  return new Promise((resolve, reject) => {
    const worker = new Worker(new URL('./sql-worker.js', import.meta.url), { type: 'module' });
    let timer = null;
    let ready = false;
    const stop = () => {
      clearTimeout(timer);
      worker.terminate();
      running.delete(stop);
    };
    running.add(stop);
    const finish = (fn, value) => { stop(); fn(value); };
    timer = setTimeout(() => finish(reject, new Error(`${LOAD_FAILED}（${LOAD_TIMEOUT_MS / 1000}秒たっても読み込みが終わりません）`)), LOAD_TIMEOUT_MS);
    worker.addEventListener('message', ({ data }) => {
      if (data.type === 'ready') {
        ready = true;
        clearTimeout(timer);
        timer = setTimeout(() => finish(resolve, { type: 'timeout' }), TIMEOUT_MS);
      } else if (data.type === 'error' && !ready) {
        finish(reject, new Error(LOAD_FAILED));
      } else {
        finish(resolve, data);
      }
    });
    worker.addEventListener('error', () => {
      if (ready) finish(resolve, { type: 'error', code: '', message: '動かしている途中で止まりました' });
      else finish(reject, new Error(LOAD_FAILED));
    });
    worker.postMessage({ mode, setup, sql, check, maxRows: mode === 'compare' ? COMPARE_ROWS : SHOW_ROWS });
  });
}
