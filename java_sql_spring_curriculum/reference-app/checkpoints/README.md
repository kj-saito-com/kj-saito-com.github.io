# 途中の Day の状態（checkpoints）

`round1` は Day16 まで終えた状態です。Day13〜15 の解答例が「その日の時点で」動くことを確かめるため、
CI（`.github/reference-app-e2e/checkpoint.py`）で `round1` から各 Day の状態を組み立てて、ビルド・テストしています。

- 組み立て方：`round1` をコピーし、その Day より後で作るファイルを消して、このフォルダの `dayNN/` のファイルで上書きする
- `day15/`：Day15 の時点のファイルのうち、`round1` と中身が違うもの
  - `SpringSecurityConfig.java`、`include.jsp`、`welcome/home.jsp`：ブランクプロジェクトのまま（Day16 で変える）
  - `TodoControllerTest.java`：ログインがないので `.with(demo())` を付けない版（Day15 の解答例はこのファイルから取る）
  - `database/schema.sql`：Day12 の `todo` テーブルだけ（`account` と `data.sql` は Day16 で作る）。Day12 の解答例はこのファイルから取る
