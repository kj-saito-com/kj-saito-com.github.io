"""秘書アプリ（ローカル版）を起動する。

  python start.py                                   # Ollama（http://localhost:11434）の qwen3.5:4b を使う
  python start.py --model qwen3.5:2b                # 軽いモデルに替える
  python start.py --provider openai --model モデル名  # OpenAI API を使う（環境変数 OPENAI_API_KEY が要る）

ブラウザで http://127.0.0.1:8000/ を開く。止めるときは Ctrl+C。
"""
import argparse
import sys

import uvicorn

from secretary.app import create_app
from secretary.llm import client_for, settings_from
from secretary.store import DEFAULT_DB, Store


def main(argv=None):
    parser = argparse.ArgumentParser(description='秘書アプリ（ローカル版）を起動する')
    parser.add_argument('--provider', choices=['ollama', 'openai'], help='モデルの接続先（省くと ollama）')
    parser.add_argument('--model', help='モデル名（Ollama では省くと qwen3.5:4b。OpenAI API では必ず指定）')
    parser.add_argument('--base-url', help='接続先の URL（Ollama では省くと OLLAMA_HOST か http://localhost:11434。OpenAI API では省くと OPENAI_BASE_URL か https://api.openai.com/v1）')
    parser.add_argument('--port', type=int, default=8000, help='待ち受けるポート（省くと 8000）')
    parser.add_argument('--db', default=str(DEFAULT_DB), help='確定した予定・会話・実行記録を保存する SQLite のファイル（省くと data/secretary.db）')
    parser.add_argument('--reset', nargs='?', const='day2', choices=['day2', 'day3', 'day4-15', 'day4-none', 'day4-16'],
                        help='起動する前に、演習開始状態に戻す（day2：予定は未登録。day3・day4-15：15:00 で確定済み。day4-none：未登録。day4-16：16:00 で確定済み。省略すると day2）')
    args = parser.parse_args(argv)
    try:
        settings = settings_from(args.provider, args.model, args.base_url)
    except ValueError as e:
        sys.exit(f'NG: {e}')
    store = Store(args.db)
    if args.reset:
        store.reset(args.reset)
    schedule = store.schedule()
    print(f'[start] db={store.path} schedule={schedule["meet_time"] if schedule else "未登録"}', flush=True)
    print(f'[start] provider={settings.provider} model={settings.model} base_url={settings.base_url}', flush=True)
    print(f'[start] ブラウザで http://127.0.0.1:{args.port}/ を開きます（止めるときは Ctrl+C）', flush=True)
    # このパソコンからだけ開けるようにする
    uvicorn.run(create_app(client_for(settings), store), host='127.0.0.1', port=args.port, log_level='warning')


if __name__ == '__main__':
    main()
