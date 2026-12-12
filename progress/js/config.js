// 接続先の設定（仕様/段4a_土台と管理画面.md §5.1）。
// training-portal に置くのは「つながない」設定（mode: 'preview'）だけ。URL も鍵も書かない。
// 手元の配信（portal/tools/serve.py）は、このファイルを手元の設定にして返す。本番の設定は「本番と運用」で書く。
window.PORTAL_CONFIG = Object.freeze({ mode: 'preview' });
