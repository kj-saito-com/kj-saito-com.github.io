# ToDoアプリ 完成版（reference-app）

Java・SQL・Spring カリキュラムの Phase3 で作る ToDo アプリの完成版です。
各 Day の解答例のコードは、ここから取っています。

| ディレクトリ | 中身 | 対応するDay |
|---|---|---|
| [`round1/`](round1) | 1周目の完成形。TERASOLUNA公式の「Todoアプリ チュートリアル」と「セキュリティチュートリアル」の範囲 | Day12〜16 |
| [`final/`](final) | 2周目まで終えた完成形。持ち主と行ロック、更新と楽観ロック、未完了に戻す処理、検索・ページ切り替えと作成日の相関チェックを追加。Day20 は同じアプリで総合テストを行う | Day17〜20 |
| [`day11-spring-basics/`](day11-spring-basics) | Day11 の演習（Spring の DI と AOP）の完成形。Webアプリではなく、`main` メソッドから動かす小さなプログラム。データベースは使わない | Day11 |
| [`checkpoints/`](checkpoints) | 途中の Day の状態を組み立てるときに使う差分。Day13〜15 は `round1` から、Day17〜18 は `final` から組み立てる。`account/` は発展A（アカウント登録）、`day20/` は発展B（期限日）の解答例。CI で各 Day の状態をビルド・テストする | Day13〜15、17〜18、発展A・B |

- 仕様：[カリキュラム統一仕様](../spec.md)
- 土台：TERASOLUNA Server Framework for Java 5.11.0 のブランクプロジェクト（`terasoluna-gfw-web-blank-jsp-mybatis3-archetype`）
- 確認：GitHub Actions（`.github/workflows/reference-app.yml`）で、round1・final は PostgreSQL 18 を使ったビルド・テストと、組み込み Tomcat 11 での画面の通し確認を、day11-spring-basics はビルド・テストと実行結果の確認を毎回行っています

## 動かし方

前提：[開発環境の準備](../phase0/setup.md) が終わっていること（Java 21、Maven、PostgreSQL 18、Tomcat 11）。
以下は `final` の例です。`round1` も同じ手順で動きます（テーブルの定義が違うので、切り替えるときは手順1からやり直します）。

1. PostgreSQL に `todo` ユーザーで接続し、テーブルを作って初期データを入れます。

   ```
   cd final
   psql -h localhost -U todo -d todo -f src/main/resources/database/schema.sql
   psql -h localhost -U todo -d todo -f src/main/resources/database/data.sql
   ```

2. ビルドとテストをします（テストは手順1のデータベースを使います）。

   ```
   mvn verify
   ```

3. Eclipse で「既存の Maven プロジェクト」としてインポートし、Tomcat 11 のサーバーに追加して起動します。インポートの前に、「ウィンドウ」→「設定」→「Maven」→「注釈処理」で「JDT APT を自動的に構成する」を選んでおきます（初期設定のままだと MapStruct の `TodoMapperImpl` が作られず、起動に失敗します。Day12 の演習1の手順3と同じ設定です）。
4. ブラウザで `http://localhost:8080/todo/` を開き、ユーザー名 `demo`、パスワード `demo` でログインします。

最初の状態に戻したいときは、手順1をもう一度実行します。

## ブランクプロジェクトから変えたところ（round1・final 共通）

| ファイル | 変えたこと |
|---|---|
| `pom.xml` | Java 21 にした。PostgreSQL の JDBC ドライバ、`spring-security-test`、`hamcrest` を追加。H2 を削除 |
| `todo-infra.properties` | 接続先を PostgreSQL にした |
| `TodoEnvConfig` | 起動時に SQL を自動実行する `dataSourceInitializer` を削除（データが消えないようにするため） |
| `ApplicationContextConfig` | メッセージファイルを UTF-8 で読むようにした（パスワードのハッシュ方式は初期設定の PBKDF2 のまま） |
| `SpringSecurityConfig` | ログイン画面（`/login/loginForm`）、ログアウト後の移動先、ログインが必要な URL を設定。ログインの照合に `passwordEncoder` を使うよう `DaoAuthenticationProvider` を定義（セキュリティチュートリアルと同じ） |
| `include.jsp` | ログイン失敗時のメッセージを表示するため `session="true"` にした（セキュリティチュートリアルと同じ） |
| `welcome/home.jsp` | ログイン中のユーザーの氏名と、ToDo一覧・アカウント情報へのリンク、ログアウトボタンを表示 |
