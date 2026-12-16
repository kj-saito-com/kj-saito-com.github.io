# 途中の Day の状態（checkpoints）

`round1` は Day16 まで、`final` は Day19 まで終えた状態です。途中の Day の解答例が「その日の時点で」動くことを確かめるため、
CI（`.github/reference-app-e2e/checkpoint.py`）で各 Day の状態を組み立てて、ビルド・テストと画面の通し確認をしています。

## Day13〜15（`round1` から組み立てる）

- 組み立て方：`round1` をコピーし、その Day より後で作るファイルを消して、`day15/` のファイルで上書きする
- `day15/`：Day15 の時点のファイルのうち、`round1` と中身が違うもの
  - `SpringSecurityConfig.java`、`include.jsp`、`welcome/home.jsp`：ブランクプロジェクトのまま（Day16 で変える）
  - `TodoControllerTest.java`：ログインがないので `.with(demo())` を付けない版（Day15 の解答例はこのファイルから取る）
  - `database/schema.sql`：Day12 の `todo` テーブルだけ（`account` と `data.sql` は Day16 で作る）。Day12 の解答例はこのファイルから取る

## Day17〜19 と途中の区切り

`.github/reference-app-e2e/checkpoint.py` に下の引数と、新しい出力先を渡します。たとえばリポジトリのルートで `python3 .github/reference-app-e2e/checkpoint.py 18-1 /tmp/todo-18-1` を実行すると、楽観ロックを加える前の状態を作れます。

| 引数 | できること | テスト件数 |
|---|---|---:|
| `17-1` | メッセージをファイルに移す | 25 |
| `17-2` | 持ち主の ToDo だけを扱う | 29 |
| `17` | 作成時に持ち主の行をロックする | 30 |
| `18-1` | 説明を追加し、編集画面から更新する | 33 |
| `18-2` | 古い画面からの更新を防ぐ | 35 |
| `18` | 未完了に戻すときも5件の上限を守る | 40 |
| `final/` をそのまま使う | Day19 の検索とページ切り替え、作成日の相関チェック。Day20 の総合テストでも使う | 43 |

`17-1` だけは `round1/` に `day17-step1/` と `day18-step2/` のメッセージファイルを重ねます。
残りは `final/` をコピーし、`day18/` → `day18-step2/` → `day18-step1/` → `day17/` → `day17-step2/` の順に、指定した段階まで戻します。各段階で後から作ったファイルを削除してから差分を重ねます。削除対象は `checkpoint.py` の `STAGES` にあります。

## 発展課題

どちらも `final/` を起点に、片方だけを重ねます。

- 発展A（引数 `account`）は `account/` を使います。アカウント登録を追加し、テストは52件です。
- 発展B（引数 `20`）は `day20/` を使います。期限日を追加し、テストは51件です。`check_migration_day20.sh` は既存データを移行したテーブルと `schema.sql` で作ったテーブルを比較します。

発展Bのディレクトリ名、引数、移行ファイル名には、従来の `20` を残しています。
