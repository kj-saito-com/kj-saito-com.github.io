# 途中の Day の状態（checkpoints）

`round1` は Day16 まで、`final` は Day19 まで終えた状態です。途中の Day の解答例が「その日の時点で」動くことを確かめるため、
CI（`.github/reference-app-e2e/checkpoint.py`）で各 Day の状態を組み立てて、ビルド・テストと画面の通し確認をしています。

## Day13〜15（`round1` から組み立てる）

- 組み立て方：`round1` をコピーし、その Day より後で作るファイルを消して、`day15/` のファイルで上書きする
- `day15/`：Day15 の時点のファイルのうち、`round1` と中身が違うもの
  - `SpringSecurityConfig.java`、`include.jsp`、`welcome/home.jsp`：ブランクプロジェクトのまま（Day16 で変える）
  - `TodoControllerTest.java`：ログインがないので `.with(demo())` を付けない版（Day15 の解答例はこのファイルから取る）
  - `database/schema.sql`：Day12 の `todo` テーブルだけ（`account` と `data.sql` は Day16 で作る）。Day12 の解答例はこのファイルから取る

## Day17〜18（`final` から組み立てる）

- 組み立て方：`final` をコピーし、その Day より後で作るファイル（Day19 のアカウント登録、Day18 の `TodoCriteria`・`TodoSearchForm`）を消して、
  `day18/` →（Day17 なら）`day17/` の順に上書きする
- `day18/`：Day18 の時点のファイルのうち、`final` と中身が違うもの（Day19 で変えるファイル）
  - `AccountController.java`、`SpringSecurityConfig.java`、`login/loginForm.jsp`、`AccountControllerTest.java`：`round1` と同じ
  - `application-messages.properties`：アカウント登録のメッセージがない版
- `day17/`：Day17 の時点のファイルのうち、Day18 の時点と中身が違うもの（Day18 で変えるファイル）
  - 一覧は `findAllByUsername`／`findAll(username)` で全件を表示する（検索・ページ切り替えは Day18）
  - 未完了に戻す、`AccountRepository.findByIdForUpdate`（行ロック）がない
  - Day17 の解答例は、このフォルダのファイルと、`day18/`・`final` の残りのファイルから取る

## Day17 の区切り1〜3

Day17 は4つの区切りで進め、解答ページに、区切りごとのコードを載せています。区切り4の終わりは、上の Day17 の状態と同じです。
`checkpoint.py` には `17-1`・`17-2`・`17-3` を渡します。

- `day17-step1/`（区切り1：メッセージ）：`round1` に上書きする。`application-messages.properties` は `day17/` のものを使う
- `day17-step3/`（区切り3：説明と更新）：Day17 の状態に上書きする。`version` が出てこない版
- `day17-step2/`（区切り2：持ち主）：区切り3の状態から `updateForm.jsp` を消して、上書きする。説明が出てこない版（`TodoForm.java` と `list.jsp` は `round1` と同じ）
- テーブルは、区切り2の最初に完成形に変えるので、`schema.sql` は区切り2・3とも Day17 と同じ

Day17 の完成形を変えるときは、この3つも合わせて直します。

## Day20（`final` から組み立てる）

- 組み立て方：`final` をコピーし、`day20/` のファイルで上書きする
- `day20/`：Day20 の追加課題（期限日。統一仕様の F10・B08）の解答例。`final` に期限日を足したもの
  - `database/migration-day20.sql`：`final` のテーブルに `due_date` を足す。CI（`check_migration_day20.sh`）で、移行後のテーブルが `schema.sql` で作ったものと同じになることを確かめる
  - テストは、`final` のテストに `TodoTest`・`TodoRepositoryDueDateTest`・`TodoDueDateControllerTest` を足したもの（合計53件）
