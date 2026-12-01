# ToDoアプリ 完成版（reference-app）

Java・SQL・Spring カリキュラムの Phase3 で作る ToDo アプリの完成版です。
各 Day の解答例のコードは、このアプリから取っています。

- 仕様：[カリキュラム統一仕様](../spec.md)
- 土台：TERASOLUNA Server Framework for Java 5.11.0 のブランクプロジェクト（`terasoluna-gfw-web-blank-jsp-mybatis3-archetype`）
- 確認：GitHub Actions（`.github/workflows/reference-app.yml`）で、PostgreSQL 18 を使ったビルド・テストと、組み込み Tomcat 11 での画面の通し確認を毎回行っています

## 動かし方

前提：[開発環境の準備](../phase0/setup.md) が終わっていること（Java 21、Maven、PostgreSQL 18、Tomcat 11）。

1. PostgreSQL に `todo` ユーザーで接続し、テーブルを作って初期データを入れます。

   ```
   psql -h localhost -U todo -d todo -f src/main/resources/database/schema.sql
   psql -h localhost -U todo -d todo -f src/main/resources/database/data.sql
   ```

2. ビルドとテストをします（テストは手順1のデータベースを使います）。

   ```
   mvn verify
   ```

3. Eclipse で「既存の Maven プロジェクト」としてインポートし、Tomcat 11 のサーバーに追加して起動します。
4. ブラウザで `http://localhost:8080/todo/` を開き、ユーザー名 `demo`、パスワード `demo1234` でログインします。

最初の状態に戻したいときは、手順1をもう一度実行します。

## ブランクプロジェクトから変えたところ

| ファイル | 変えたこと |
|---|---|
| `pom.xml` | Java 21 にした。PostgreSQL の JDBC ドライバ、`spring-security-test`、`hamcrest` を追加。H2 を削除 |
| `todo-infra.properties` | 接続先を PostgreSQL にした |
| `TodoEnvConfig` | 起動時に SQL を自動実行する `dataSourceInitializer` を削除（データが消えないようにするため） |
| `ApplicationContextConfig` | メッセージファイルを UTF-8 で読むようにした（パスワードのハッシュ方式はブランクプロジェクトの初期設定 PBKDF2 のまま） |
| `SpringSecurityConfig` | ログイン画面・ログアウト後の移動先・ログインが必要な URL を設定。ログインの照合に、登録時と同じ `passwordEncoder` を使うよう指定 |
| `HelloController` | `/` にアクセスしたら ToDo 一覧に移動するようにした |
| `application-messages.properties` | ToDo アプリのメッセージと入力チェックのメッセージを追加 |
