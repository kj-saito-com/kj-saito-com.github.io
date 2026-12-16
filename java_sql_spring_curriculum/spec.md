---
layout: default
title: "カリキュラム統一仕様（ToDoアプリ設計書）"
---
# カリキュラム統一仕様（ToDoアプリ設計書）

このページは、カリキュラム全体で使う **共通の決まりごと** をまとめたものです。
Phase3 で作るToDoアプリのテーブル・クラス・URL・メッセージは、すべてこのページに書いてあるとおりに作ります。
各Dayのページと解答例は、このページと食い違わないように書かれています。

- 受講者の方へ：迷ったら、まずこのページを見てください。「名前はこれで合っている？」「このURLでいい？」の答えはここにあります。
- 教材を直す方へ：教材を直すときは、先にこのページを直してから各Dayに反映してください（最後の「教材を書くときのルール」も参照）。

---

## 1. 対象者と前提

| 項目 | 内容 |
|---|---|
| 対象者 | Javaの基礎研修を終えた新人〜若手エンジニア |
| 前提にしていること | Javaの文法（クラス、継承、インタフェース、コレクション、例外）が書ける |
| 教材の中で教えること | HTTPとWebアプリの仕組み、セッション、Gitによる資産管理、SQL、Spring/TERASOLUNAでのWebアプリ開発 |
| 期間 | 事前準備（Phase0）＋20日間。1日あたり5〜6時間 |
| パソコン | Windows を前提に書く。Mac の受講者には、[開発環境の準備](phase0/setup)の冒頭の読み替え表で対応する（Mac 専用の手順は、Windows と違うところだけ書く） |

「プログラムはまぁ書けるけれど、Webアプリやチーム開発の道具はこれから」という人が、つまずかずに最後まで進めることを目標にしています。

---

## 2. 使う技術とバージョン

カリキュラムは **TERASOLUNA Server Framework for Java 5.11.0** を基準にしています。ほかのバージョンはTERASOLUNA 5.11.0 に合わせて決めています。

| 種類 | 使うもの | バージョン | 補足 |
|---|---|---|---|
| 言語 | Java（JDK） | 21 | TERASOLUNA 5.11 の最低ラインは Java 17。教材は21で統一（ブランクプロジェクトの `pom.xml` の `java-version` を 21 に変更する） |
| フレームワーク | TERASOLUNA Server Framework for Java | 5.11.0.RELEASE | ブランクプロジェクト（JavaConfig・JSP・MyBatis3）から始める |
| 　└ 中身 | Spring Framework / Spring Security | 7.0 / 7.0 | TERASOLUNA 5.11 が使っているバージョン |
| 　└ 中身 | MyBatis / Hibernate Validator | 3.5 / 9.1 | 同上 |
| APサーバ | Apache Tomcat | 11 | Spring 7 は Servlet 6.1（Jakarta EE 11）が必要なため |
| DB | PostgreSQL | 18 | |
| ビルド | Maven | 3.9系 | |
| IDE | Eclipse（Pleiades All in One Java Full Edition） | 最新版 | JDKとTomcatの設定が楽なため。MapStruct の実装クラスを Eclipse のビルドでも作るため、「ウィンドウ」→「設定」→「Maven」→「注釈処理」を「JDT APT を自動的に構成する」にする（手順は Phase3 Day12 の演習1の手順3）。このとき Eclipse が作る `.factorypath` は `.gitignore` で除外する |
| テスト | JUnit Jupiter / Mockito | 6 / 5系 | TERASOLUNA 5.11 が使っているバージョン。JUnit4の書き方（`@RunWith`、`@Before`）は使わない |
| 資産管理 | Git / GitHub | 最新版 | |

**書き方のルール（古い書き方を使わない）**

- `javax.*` ではなく `jakarta.*` を使う（例：`jakarta.validation.constraints.NotBlank`）
- テストは JUnit Jupiter（`@Test`、`@BeforeEach`、`assertThrows`、`@ExtendWith(MockitoExtension.class)`）で書く
- JSPのタグライブラリは、TERASOLUNA のブランクプロジェクトにある `include.jsp` と同じ宣言を使う

---

## 3. カリキュラムの構成

| Phase | Day | テーマ |
|---|---|---|
| Phase0 事前準備 | ― | [開発環境の準備](phase0/setup)、[Gitによる資産管理](phase0/git) |
| Phase1 Java | 1 | 入出力処理（ファイル、文字コード） |
| | 2 | コレクション |
| | 3 | ラムダ式と匿名クラス |
| | 4 | 例外処理 |
| | 5 | Stream API |
| Phase2 SQL | 6 | PostgreSQLの基本操作とテーブル設計 |
| | 7 | JOINとサブクエリ |
| | 8 | 集計関数と分析関数 |
| | 9 | パフォーマンスチューニング |
| | 10 | トラブルシューティングとトランザクション（行ロックを含む） |
| Phase3 **1周目** | 11 | Webアプリの仕組み（HTTP、リクエストとレスポンス、Cookieとセッション、Servlet/JSP、MVC）とSpringの基本（DI、AOP） |
| （公式チュートリアルの範囲） | 12 | TERASOLUNAの全体像、ブランクプロジェクトの作成と起動、PostgreSQLへの接続、レイヤ構成、作るアプリの仕様と `todo` テーブルの作成 |
| | 13 | Domain層とRepository層（`Todo`、`TodoRepository`、MyBatisのXML、Repositoryのテスト） |
| | 14 | Service層（業務ルール B01・B02、`BusinessException`、トランザクション、Mockitoによるテスト） |
| | 15 | アプリケーション層（Controller、Form、入力チェック、PRGパターン、MapStruct）とView（JSP、`t:messagesPanel`）。**Todoチュートリアルのアプリが完成** |
| | 16 | ログイン（`account` テーブル、`UserDetailsService`、`SpringSecurityConfig`、ログイン画面、ログアウト、CSRF対策）。**セキュリティチュートリアルの範囲が完成** |
| Phase3 **2周目** | 17 | メッセージ、既存データの移行、持ち主と行ロック |
|  | 18 | 説明と更新、楽観ロック、未完了に戻す |
|  | 19 | 検索、ページ切り替え、作成日の相関チェック |
|  | 20 | 仕様照合、例外とログ、自動テスト、コードレビュー、振り返り |

**2周する理由**

- 1周目（Day12〜16）は、TERASOLUNA公式の「Todoアプリ チュートリアル」と「セキュリティチュートリアル」と同じ範囲を、下の層から順に作ります。Day15で画面が動き、Day16でログインできるようになります。
- 2周目（Day17〜19）は、機能を1つ足すたびに Domain → Repository → Service → Controller → View のうち、必要な層を直します。同じ層を繰り返し触ることで、各層の役割と、層どうしのつながりが身につきます。

---

## 4. 公式チュートリアルとの関係

このカリキュラムのToDoアプリは、TERASOLUNA公式の次の2つのチュートリアル（ガイドライン 5.11.0）に沿って作ります。

- Todoアプリ チュートリアル（JSP編・MyBatis3）
- セキュリティチュートリアル（JSP編・JavaConfig）

**決まり**

- **チュートリアルにあるものは、同じ名前・同じ構造にする。** テーブル名、列名、クラス名、メソッド名、URL、業務ルールの番号（B01、B02）をそろえます。新人が公式の手順書と見比べながら進められるようにするためです。
- **教材で足すものは、チュートリアルの書き方に合わせて名前を付ける。**（例：完了が `/todo/finish` なので、未完了に戻すは `/todo/unfinish`）

**チュートリアルと違うところ（意図して変えている点）**

| 項目 | チュートリアル | このカリキュラム | 理由 |
|---|---|---|---|
| データベース | H2（メモリ上。起動時にテーブルを作る） | PostgreSQL。テーブルは自分でSQLを実行して作る | 業務と同じ形で学ぶため。再起動してもデータが消えない |
| `Todo.createdAt` の型 | `LocalDate`（日付だけ） | `LocalDateTime`（日時） | 一覧を作成日時の新しい順に並べるため |
| UserDetailsのクラス名 | `SampleUserDetails` | `AccountUserDetails` | 開発ガイドライン本文（認証の章）の名前に合わせる |
| エラーメッセージ | Serviceの中に英語の文言を直接書く | 1周目はチュートリアルどおり。Day17（2周目の最初）でプロパティファイルに移す | チュートリアルで「学習課題」とされている部分を、2周目の演習にする |
| ブランクプロジェクト | Todo：`terasoluna-gfw-web-blank-jsp-archetype`（Repositoryの実装を選ぶ形） | `terasoluna-gfw-web-blank-jsp-mybatis3-archetype`（セキュリティチュートリアルと同じ） | 最初からMyBatis3の構成で始めるため |

---

## 5. ToDoアプリの仕様（完成形）

ここに書いてあるのは、Day19まで終えたときの **完成形** です。F09・F10 と B06〜B08 は、完成後に選べる発展課題に分けます。日ごとにどこまで作るかは「6. 日ごとに作るもの」を見てください。

### 5.1 機能一覧

| No | 機能 | 作るDay | 説明 |
|---|---|---|---|
| F01 | ToDo一覧 | 15（19で拡張） | 自分のToDoを新しい順に10件ずつ表示する。タイトル（部分一致）、完了状態、作成日（開始日・終了日を含む）で絞り込める。最後のページより後ろを開いたときは、件数の代わりに「このページにはToDoがありません」と1ページ目へのリンクを表示する |
| F02 | ToDo作成 | 15（18で拡張） | 一覧画面の入力欄からタイトルと説明を入力して作る |
| F03 | ToDo完了 | 15 | ToDoを完了にする |
| F04 | ToDo削除 | 15 | ToDoを削除する（確認ダイアログあり） |
| F05 | ログイン・ログアウト | 16 | ユーザー名とパスワードでログインする |
| F06 | アカウント情報 | 16 | ログイン中のアカウントの情報を表示する |
| F07 | ToDo更新 | 18 | タイトルと説明を変更する |
| F08 | ToDoを未完了に戻す | 18 | 完了済みのToDoを未完了に戻す |
| F09 | アカウント登録 | 発展A | ユーザー名・パスワード・氏名を登録する |
| F10 | 期限日（追加課題） | 発展B | ToDoに期限日（なくてもよい）を付ける。一覧に表示し、未完了で期限日が今日より前なら「期限切れ」と表示する。**完成形（`final`）には入れない**（「7. 完成版アプリ」の `checkpoints/day20`） |

作らないもの：Remember Me（ログイン状態の保持）、メールアドレス、管理者機能。

### 5.2 業務ルール

| No | ルール | 違反したとき | 由来 |
|---|---|---|---|
| B01 | 未完了のToDoは1人 **5件まで**。ToDoの作成と、未完了に戻す操作の両方で守る | 作成・未完了に戻すことができない | Todoチュートリアル（作成のみ）。未完了に戻す操作への適用は教材で追加 |
| B02 | 完了済みのToDoは完了にできない | 完了にできない | Todoチュートリアル |
| B03 | 自分のToDoしか見たり変更したりできない | 「ToDoが見つかりません」（他人のToDoがあることも教えない） | 教材で追加（Day17） |
| B04 | 未完了のToDoは「未完了に戻す」ことができない | 未完了に戻せない | 教材で追加（Day18） |
| B05 | ほかの画面で先に更新されたToDoは更新できない（楽観ロック） | 更新できない | 教材で追加（Day18） |
| B06 | ユーザー名は重複できない | 登録できない | 教材で追加（発展A） |
| B07 | パスワードはハッシュ化して保存する（ブランクプロジェクトの初期設定のPBKDF2）。平文では保存しない | ― | セキュリティチュートリアル |
| B08 | 期限日は、作成するときに過去の日付にできない（更新では、期限を過ぎたToDoの内容を直せるようにチェックしない） | 作成できない（入力チェックのエラー） | 教材で追加（発展B） |
| B09 | 作成日の開始日と終了日が両方あるときは、開始日≦終了日。片側だけでも検索可能 | 終了日欄に「終了日は開始日以降の日付を入力してください。」を表示し、検索しない | Day19 |

**B01 を確実に守るための決まり（同時に操作されたとき）**

「件数を数えてから作成する」だけでは、同じ人が2つの画面で同時に作成ボタンを押したとき、どちらも「まだ4件」と数えてしまい、6件になることがあります。
これを防ぐため、2周目（Day17。未完了に戻す機能は Day18）からは、ToDoの作成と未完了に戻す処理で、件数を数える前に **そのアカウントの `account` 行をロックします**（`SELECT … FOR UPDATE`）。
同じアカウントの処理は、先にロックを取った処理が終わる（トランザクションがコミットされる）まで待たされるので、件数の確認と更新が1件ずつ順番に行われます。Day10 で学ぶ行ロックを、アプリの中で使う例です。

### 5.3 画面とURL

| 画面 | JSP | 作るDay |
|---|---|---|
| ウェルカム | `welcome/home.jsp` | 16（ブランクプロジェクトのものに、氏名・リンク・ログアウトボタンを足す） |
| ログイン | `login/loginForm.jsp` | 16 |
| アカウント情報 | `account/view.jsp` | 16 |
| ToDo一覧 | `todo/list.jsp` | 15。作成の入力欄も、この画面にある |
| ToDo更新 | `todo/updateForm.jsp` | 18 |
| アカウント登録 | `account/createForm.jsp` | 発展A |

| HTTPメソッド | URL | 処理 | 結果 | 作るDay |
|---|---|---|---|---|
| GET | `/` | ウェルカム画面を表示 | `welcome/home` | 16 |
| GET | `/login/loginForm` | ログイン画面を表示 | `login/loginForm` | 16 |
| POST | `/login` | ログイン（Spring Securityが処理） | 成功：ログイン前に開こうとした画面（なければ `/`）、失敗：`/login/loginForm?error=true` | 16 |
| POST | `/logout` | ログアウト（Spring Securityが処理） | `/` へリダイレクト（ログインしていないのでログイン画面が出る） | 16 |
| GET | `/account` | アカウント情報を表示 | `account/view` | 16 |
| GET | `/todo/list` | 一覧を表示（`todoTitle`、`finished`、`createdFrom`、`createdTo`、`page`、`size` で絞り込み） | `todo/list` | 15（19で拡張） |
| POST | `/todo/create` | ToDoを作成 | `/todo/list` へリダイレクト | 15 |
| POST | `/todo/finish` | 完了にする（`todoId` を送る） | `/todo/list` へリダイレクト | 15 |
| POST | `/todo/delete` | 削除する（`todoId` を送る） | `/todo/list` へリダイレクト | 15 |
| GET | `/todo/updateForm?todoId=…` | 更新画面を表示 | `todo/updateForm` | 18 |
| POST | `/todo/update` | ToDoを更新 | `/todo/list` へリダイレクト | 18 |
| POST | `/todo/unfinish` | 未完了に戻す（`todoId` を送る） | `/todo/list` へリダイレクト | 18 |
| GET | `/account/createForm` | アカウント登録画面を表示 | `account/createForm` | 発展A |
| POST | `/account/create` | アカウントを登録 | `/login/loginForm` へリダイレクト | 発展A |

- データを変更する処理はすべて POST にし、処理が終わったらリダイレクトします（PRGパターン。Day15で学びます）。
- `/login/**`（発展Aではこれに加えて `/account/createForm`・`/account/create`）以外は、ログインしていないとログイン画面に移動します。
- 入力エラーや業務エラーのときは、リダイレクトせずに元の画面を表示し、メッセージを出します（チュートリアルと同じ）。

### 5.4 データベース

**テーブル定義**

`account`（アカウント。セキュリティチュートリアルと同じ）

| 列名 | 型 | 制約 | 説明 |
|---|---|---|---|
| username | VARCHAR(128) | 主キー | ユーザー名 |
| password | VARCHAR(124) | NOT NULL | ハッシュ化したパスワード。先頭にハッシュの方式を表す `{pbkdf2}` が付く（全体で104文字） |
| first_name | VARCHAR(128) | NOT NULL | 名 |
| last_name | VARCHAR(128) | NOT NULL | 姓 |

`todo`（ToDo。チュートリアルの4列に、教材で3列を足す）

| 列名 | 型 | 制約 | 説明 | 由来 |
|---|---|---|---|---|
| todo_id | VARCHAR(36) | 主キー | ToDoID（UUID） | チュートリアル |
| todo_title | VARCHAR(30) | NOT NULL | タイトル | チュートリアル |
| finished | BOOLEAN | NOT NULL | 完了フラグ | チュートリアル |
| created_at | TIMESTAMP | NOT NULL | 作成日時 | チュートリアル |
| username | VARCHAR(128) | NOT NULL、外部キー（account） | 持ち主のユーザー名 | Day17で追加 |
| todo_description | VARCHAR(1000) | | 説明 | Day17で追加 |
| version | INTEGER | NOT NULL、初期値 1 | 楽観ロック用のバージョン番号 | Day17で追加 |

チュートリアルでは `todo_title` などにNOT NULL制約がありませんが、このカリキュラムではデータベースでも必須を守るために付けています。

**DDL（完成形。`src/main/resources/database/schema.sql`）**

```sql
DROP TABLE IF EXISTS todo;
DROP TABLE IF EXISTS account;

CREATE TABLE account (
    username    VARCHAR(128) PRIMARY KEY,
    password    VARCHAR(124) NOT NULL,
    first_name  VARCHAR(128) NOT NULL,
    last_name   VARCHAR(128) NOT NULL
);

CREATE TABLE todo (
    todo_id          VARCHAR(36)   PRIMARY KEY,
    username         VARCHAR(128)  NOT NULL REFERENCES account (username),
    todo_title       VARCHAR(30)   NOT NULL,
    todo_description VARCHAR(1000),
    finished         BOOLEAN       NOT NULL,
    created_at       TIMESTAMP     NOT NULL,
    version          INTEGER       NOT NULL DEFAULT 1
);

CREATE INDEX idx_todo_username_finished ON todo (username, finished);
```

Day12・16・17では、そのDayで必要な分だけテーブルを作ったり、`ALTER TABLE` で列を足したりします（「6. 日ごとに作るもの」を参照）。テーブルの定義を少しずつ変えていくのも、業務でよくある作業です。

**Day17 のテーブル変更（1周目のデータを引き継ぐ。`src/main/resources/database/migration-day17.sql`）**

1周目で作ったToDoが入っている `todo` テーブルに、いきなり `NOT NULL` の `username` 列を足すと、既存の行の値が空になるため失敗します。
そこで、次の順番で変更します。持ち主が決まっていない既存のToDoは、初期アカウント `demo` のものにします。

```sql
BEGIN;

-- ① 持ち主の列を足す。この時点では NOT NULL を付けない
ALTER TABLE todo ADD COLUMN username VARCHAR(128);

-- ② 既存の行の持ち主を demo にする
UPDATE todo SET username = 'demo' WHERE username IS NULL;

-- ③ 全部の行に値が入ったので、NOT NULL と外部キーを付ける
ALTER TABLE todo ALTER COLUMN username SET NOT NULL;
ALTER TABLE todo ADD CONSTRAINT todo_username_fkey FOREIGN KEY (username) REFERENCES account (username);

-- ④ 説明の列を足す（空でもよい列なので、そのまま足せる）
ALTER TABLE todo ADD COLUMN todo_description VARCHAR(1000);

-- ⑤ 楽観ロック用の列を足す。DEFAULT 1 があるので、既存の行には 1 が入る
ALTER TABLE todo ADD COLUMN version INTEGER NOT NULL DEFAULT 1;

-- ⑥ 「自分の未完了のToDoを数える」検索を速くするインデックス
CREATE INDEX idx_todo_username_finished ON todo (username, finished);

COMMIT;
```

- 全体を1つのトランザクションにしているので、途中で失敗しても何も変わりません（PostgreSQL はテーブル定義の変更もトランザクションで取り消せます）。
- 変更後のテーブルは、完成形の `schema.sql` で作ったものと同じになります。GitHub Actions で、1周目のデータが入った状態から移行して確かめています。
- 1周目のデータが不要なら、移行せずに完成形の `schema.sql` → `data.sql` を実行し直してもかまいません。

**初期データ（`src/main/resources/database/data.sql`）**

セキュリティチュートリアルと同じく、ユーザー名 `demo`・パスワード `demo`（山田 太郎）のアカウントを1件入れます。

```sql
INSERT INTO account (username, password, first_name, last_name)
VALUES ('demo', '{pbkdf2}6d9b8764c4873286f2334f50814c2aa8e396b46d85afaeb12d4120dfae7c2837943c0fdc1e0d83d307ac28f9f5a4d8df', 'Taro', 'Yamada');
```

`demo` は4文字ですが、アカウント登録画面のチェック（8文字以上）を通さずにSQLで直接入れているので問題ありません。

**データの扱い**

- データは PostgreSQL の `todo` データベース（[開発環境の準備](phase0/setup)の4節「PostgreSQLを入れる」で作成）に保存します。アプリを再起動しても、作ったToDoは消えません。
- テーブルの作成と初期データの投入は、`todo` ユーザーとして接続して **自分でSQLを実行** します。
- **最初の状態に戻したいとき** は、`schema.sql` → `data.sql` の順にもう一度実行します。`schema.sql` の先頭でテーブルを削除（`DROP TABLE IF EXISTS`）しているので、何度実行しても同じ状態から始められます。
- ブランクプロジェクトには、アプリの起動時にSQLファイルを自動で実行する設定（`TodoEnvConfig` の `dataSourceInitializer`）があります。起動のたびにデータが消えないように、Day12 でこの設定を削除します。

**接続設定（`src/main/resources/META-INF/spring/todo-infra.properties`）**

```properties
database=POSTGRESQL
database.url=jdbc:postgresql://localhost:5432/todo
database.username=todo
database.password=todo
database.driverClassName=org.postgresql.Driver
```

PostgreSQLのJDBCドライバは、`pom.xml` でコメントアウトされている `org.postgresql:postgresql` の依存関係を有効にして使います。

**パスワードの保存形式**

ブランクプロジェクトの `ApplicationContextConfig` にある `passwordEncoder` は、複数のハッシュ方式を扱える `DelegatingPasswordEncoder` です。保存する値の先頭に `{pbkdf2}` のような方式名を付けて、どの方式でハッシュ化したかを区別します。新しいパスワードは、ブランクプロジェクトの初期設定どおり **PBKDF2** でハッシュ化します（この設定は変更しません）。

ブランクプロジェクトには PasswordEncoder が3つ（`passwordEncoder`、`pbkdf2PasswordEncoder`、`bCryptPasswordEncoder`）あり、Spring Security はログインの照合にどれを使えばよいか自動では決められません。そのため、セキュリティチュートリアルと同じく `SpringSecurityConfig` に `DaoAuthenticationProvider` を定義し、**`passwordEncoder` で照合する** ように指定します。指定を忘れると、正しいパスワードでもログインできません（Day16）。

ハッシュ化は「暗号化」とは違い、元のパスワードに戻せません。ログインのときは、入力されたパスワードを同じ方法でハッシュ化して、保存してある値と比べます。

### 5.5 パッケージとクラス

ベースパッケージは `com.example.todo` です（ブランクプロジェクトを `groupId=com.example.todo`、`artifactId=todo` で作ると、このパッケージになります。Todoチュートリアルと同じです）。

```
com.example.todo
├── app                                   ← 画面に関係するもの（アプリケーション層）
│   ├── welcome/HelloController           ← ブランクプロジェクトにあるもの
│   ├── login/LoginController
│   ├── account/AccountController（発展Aで AccountCreateForm, AccountCreateFormValidator を追加）
│   └── todo/TodoController, TodoForm, TodoSearchForm, TodoSearchFormValidator, TodoMapper
├── domain                                ← 業務のルールとデータ（ドメイン層）
│   ├── model/Todo, Account
│   ├── repository
│   │   ├── todo/TodoRepository, TodoCriteria
│   │   └── account/AccountRepository
│   └── service
│       ├── todo/TodoService, TodoServiceImpl
│       ├── account/AccountSharedService, AccountSharedServiceImpl（発展Aで AccountService, AccountServiceImpl を追加）
│       └── userdetails/AccountUserDetails, AccountUserDetailsService
└── config                                ← 設定クラス（ブランクプロジェクトにあるものを編集して使う）
```

MyBatis のSQLを書くXMLは、Repositoryと同じパッケージ構成で `src/main/resources` の下に置きます（チュートリアルと同じ）。
例：`src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml`

**TERASOLUNAのやり方に合わせていること**

- Repository は **インタフェースだけ** 作ります。`TodoRepository` インタフェースがそのまま MyBatis の Mapper になるので、実装クラスは作りません。
- 業務エラーの例外は自作せず、TERASOLUNA共通ライブラリの `org.terasoluna.gfw.common.exception.BusinessException` と `ResourceNotFoundException` を使います。メッセージは `ResultMessages` で渡します。
- 画面の入力値（Form）とドメインのオブジェクトの詰め替えには、MapStruct の Mapper（`TodoMapper`）を使います。

#### ドメイン層

**`domain.model.Todo`**

| フィールド | 型 | 対応する列 | 由来 |
|---|---|---|---|
| todoId | String | todo_id | チュートリアル |
| todoTitle | String | todo_title | チュートリアル |
| finished | boolean | finished | チュートリアル |
| createdAt | LocalDateTime | created_at | チュートリアル（型だけ変更） |
| username | String | username | Day17 |
| todoDescription | String | todo_description | Day18 |
| version | int | version | Day18 |

**`domain.model.Account`**（セキュリティチュートリアルと同じ）

| フィールド | 型 | 対応する列 |
|---|---|---|
| username | String | username |
| password | String | password |
| firstName | String | first_name |
| lastName | String | last_name |

ゲッター・セッターは手で書きます（またはEclipseで自動生成します）。Lombokは使いません。

**`domain.repository.todo.TodoCriteria`**（一覧の検索条件。Day19）

| フィールド | 型 | 説明 |
|---|---|---|
| username | String | 必須。自分のToDoだけを探すため |
| todoTitle | String | 部分一致。空なら条件にしない |
| finished | Boolean | `null` なら条件にしない |
| createdFrom・createdTo | LocalDate | 作成日の下限と上限。指定しなかった側は制限しない |

**`domain.repository.todo.TodoRepository`**（完成形）

```java
public interface TodoRepository {
    Optional<Todo> findById(String todoId);                                    // チュートリアル
    List<Todo> findPageByCriteria(@Param("criteria") TodoCriteria criteria,
                                  @Param("pageable") Pageable pageable);      // Day19（チュートリアルの findAll を置き換え）
    long countByCriteria(@Param("criteria") TodoCriteria criteria);           // Day19
    void create(Todo todo);                                                    // チュートリアル
    boolean update(Todo todo);                                                 // チュートリアル。Day18 から version が一致したときだけ更新
    void delete(Todo todo);                                                    // チュートリアル
    long countByUsernameAndFinished(@Param("username") String username,
                                    @Param("finished") boolean finished);      // Day17（チュートリアルの countByFinished を置き換え）
}
```

Day17 の時点では、チュートリアルの `findAll` を `List<Todo> findAllByUsername(String username)`（自分のToDoを新しい順に全件）に置き換え、Day19 で `findPageByCriteria`・`countByCriteria` に置き換えます。

**`domain.repository.account.AccountRepository`**（完成形）

```java
public interface AccountRepository {
    Optional<Account> findById(String username);           // セキュリティチュートリアル
    Optional<Account> findByIdForUpdate(String username);  // Day17：SELECT … FOR UPDATE で行をロックする（B01用）
    void create(Account account);                          // Day17（テストで2人目のユーザーを作る）。発展A で登録画面からも使う
}
```

**`domain.service.todo.TodoService`**（完成形）

```java
public interface TodoService {
    Page<Todo> findPage(TodoCriteria criteria, Pageable pageable);   // Day19（チュートリアルの findAll を置き換え）
    Todo findOne(String todoId, String username);                    // Day17：自分のものでなければ ResourceNotFoundException（B03）
    Todo create(Todo todo);                                          // チュートリアル：B01
    Todo update(Todo todo);                                          // Day18：B03、B05
    Todo finish(String todoId, String username);                     // チュートリアル：B02（Day17 から B03 も）
    Todo unfinish(String todoId, String username);                   // Day18：B01、B03、B04
    void delete(String todoId, String username);                     // チュートリアル（Day17 から B03 も）
}
```

Day17 の時点では、`findAll()` を `List<Todo> findAll(String username)` に変え、Day19 で `findPage` に置き換えます。

チュートリアルでは `finish(String todoId)` のようにToDoIDだけを受け取ります。Day17で「自分のToDoだけ」を扱うために、ユーザー名も受け取るように変えます。

**`domain.service.account`**

```java
public interface AccountSharedService {     // セキュリティチュートリアル
    Account findOne(String username);       // 見つからなければ ResourceNotFoundException
}

public interface AccountService {           // 発展A
    Account create(Account account, String rawPassword);   // B06、B07
}
```

**`domain.service.userdetails`**（Day16）

- `AccountUserDetails`：`org.springframework.security.core.userdetails.User` を継承し、`Account getAccount()` を持つ。権限は `ROLE_USER`。
- `AccountUserDetailsService`：`UserDetailsService` を実装し、`AccountSharedService.findOne` でアカウントを探す。見つからなければ `UsernameNotFoundException` に変換する。

#### アプリケーション層

**`TodoForm`**（チュートリアルと同じく、入力チェックのグループで処理ごとにチェックを切り替える）

| フィールド | 入力チェック | グループ | 由来 |
|---|---|---|---|
| todoId | 必須（`@NotEmpty`） | `TodoFinish`、`TodoDelete`、`TodoUpdate`、`TodoUnfinish` | チュートリアル（Update・Unfinishは追加） |
| todoTitle | 必須（`@NotNull`）、1〜30文字（`@Size`） | `TodoCreate`、`TodoUpdate` | チュートリアル（Updateは追加） |
| todoDescription | 1000文字以内 | `TodoCreate`、`TodoUpdate` | Day18 |
| version | 必須 | `TodoUpdate` | Day18 |

**`TodoSearchForm`**（Day19）：`todoTitle`（部分一致）、`finished`（未選択・`true`・`false`）、`createdFrom`・`createdTo`（LocalDate、yyyy-MM-dd）。`TodoSearchFormValidator` で B09 を確かめます。日時は開始日の0時以上、終了日の翌日0時未満で絞ります。

**`TodoMapper`**（MapStruct）：`Todo map(TodoForm form)`（チュートリアル）。`createdAt`、`finished`、`username` は対象外（`@Mapping(ignore = true)`）。Day19 で検索条件用の `TodoCriteria map(TodoSearchForm form)` を足す。

**`AccountCreateForm`**（発展A）

| フィールド | 入力チェック |
|---|---|
| username | 必須、4〜128文字、半角英数字と `_` のみ |
| password | 必須、8〜128文字 |
| confirmPassword | 必須。`password` と一致すること（`AccountCreateFormValidator` でチェック） |
| firstName | 必須、128文字以内 |
| lastName | 必須、128文字以内 |

入力チェックは、画面から送られてきた **平文のパスワード** に対して Controller で行います。チェックを通ったものだけを Service でハッシュ化して保存します。上限の128文字は、極端に長い入力でハッシュ化に時間がかかるのを防ぐためのものです。

**Controller**

| クラス | メソッド | URL | 作るDay |
|---|---|---|---|
| `HelloController` | `home(...)` | GET `/` | 16（ブランクプロジェクトのもの） |
| `LoginController` | `loginForm()` | GET `/login/loginForm` | 16 |
| `AccountController` | `view(...)` | GET `/account` | 16 |
| | `createForm(...)` / `create(...)` | GET `/account/createForm`、POST `/account/create` | 発展A |
| `TodoController` | `setUpForm()`、`list(...)` | GET `/todo/list` | 15 |
| | `create(...)` / `finish(...)` / `delete(...)` | POST `/todo/create` など | 15 |
| | `updateForm(...)` / `update(...)` | GET `/todo/updateForm`、POST `/todo/update` | 18 |
| | `unfinish(...)` | POST `/todo/unfinish` | 18 |

ログイン中のユーザーは、Controllerのメソッドの引数に `@AuthenticationPrincipal AccountUserDetails userDetails` と書いて受け取ります。

### 5.6 メッセージ

1周目（Day14〜16）は、チュートリアルと同じく Service の中に文言を直接書きます（例：`[E001] The count of un-finished Todo must not be over 5.`）。
Day17（2周目の最初）で、次のコードを使って `src/main/resources/i18n/application-messages.properties` に移します（アカウント登録のメッセージ `*.td.account.*` は 発展A で足します。未完了に戻すときのメッセージ `i.td.todo.0005`・`e.td.todo.8003` は Day18、作成日の相関チェックの `e.td.todo.8005` は Day19 で足します）。
コードの付け方は「種類.システム.機能.番号」です（TERASOLUNAガイドラインの考え方に合わせています）。

| コード | 種類 | 文言 | チュートリアルでの番号 |
|---|---|---|---|
| `i.td.todo.0001` | 情報 | ToDoを作成しました。 | |
| `i.td.todo.0002` | 情報 | ToDoを完了にしました。 | |
| `i.td.todo.0003` | 情報 | ToDoを削除しました。 | |
| `i.td.todo.0004` | 情報 | ToDoを更新しました。 | |
| `i.td.todo.0005` | 情報 | ToDoを未完了に戻しました。 | |
| `e.td.todo.5001` | エラー | ToDoが見つかりません。（ID：{0}） | E404 |
| `e.td.todo.8001` | エラー | 未完了のToDoは{0}件までです。どれかを完了にしてから操作してください。 | E001 |
| `e.td.todo.8002` | エラー | このToDoはすでに完了しています。 | E002 |
| `e.td.todo.8003` | エラー | このToDoはまだ完了していません。 | |
| `e.td.todo.8004` | エラー | ほかの画面で先に更新されました。一覧からやり直してください。 | |
| `e.td.todo.8005` | エラー | 終了日は開始日以降の日付を入力してください。 | |
| `i.td.account.0001` | 情報 | アカウントを登録しました。ログインしてください。 | |
| `e.td.account.8001` | エラー | このユーザー名はすでに使われています。 | |
| `e.td.account.8002` | エラー | パスワードと確認用パスワードが一致しません。 | |

入力チェックのメッセージ（「〜を入力してください」など）も、同じファイルに `NotNull = {0}を入力してください。` のように書きます。`{0}` には項目名が入り、項目名も同じファイルに `todoTitle = タイトル` のように書きます。
ログイン失敗のメッセージは、Spring Security が出す例外のメッセージを `t:messagesPanel` で表示します（セキュリティチュートリアルと同じ）。

---

## 6. 日ごとに作るもの

| Day | テーブル | ドメイン層 | アプリケーション層・画面 |
|---|---|---|---|
| 12 | `todo`（チュートリアルの4列）を作る | ― | ブランクプロジェクトを作成し、PostgreSQLにつなぐ |
| 13 | ― | `Todo`、`TodoRepository`（`findById`、`findAll`、`create`、`update`、`delete`、`countByFinished`）と XML | ― |
| 14 | ― | `TodoService`（`findAll`、`create`、`finish`、`delete`）。B01・B02 | ― |
| 15 | ― | ― | `TodoController`、`TodoForm`、`TodoMapper`、`todo/list.jsp`。**チュートリアルのアプリが完成** |
| 16 | `account` を作り、`demo` を入れる | `Account`、`AccountRepository`、`AccountSharedService`、`AccountUserDetails`、`AccountUserDetailsService` | `SpringSecurityConfig`、`LoginController`、`AccountController`（view）、ログイン画面、ウェルカム画面、アカウント情報画面 |
| 17 | `todo` に `username`・`todo_description`・`version` を足す（`migration-day17.sql`。既存のToDoは `demo` のものにする） | 持ち主（B03）、メッセージ、アカウント行のロック（B01） | `@AuthenticationPrincipal`、メッセージ |
| 18 | ― | 更新と楽観ロック（B05）、`unfinish`（B01・B03・B04） | 説明、更新画面、未完了に戻すボタン |
| 19 | ― | `TodoCriteria`、ページ単位の検索 | 検索フォーム、相関チェック（B09）、`t:pagination` |
| 20 | ― | テストが守る業務ルールの確認 | 総合テスト、例外とログ、レビュー、振り返り |

---

## 7. 完成版アプリ（reference-app）

解答例のコードが動くことを保証するため、完成版のアプリをリポジトリの `java_sql_spring_curriculum/reference-app/` に置きます。

| ディレクトリ | 中身 | 対応するDay |
|---|---|---|
| `reference-app/day11-spring-basics/` | Day11 の演習（Spring の DI と AOP）の完成形。`main` メソッドから動かす小さなプログラムで、データベースは使わない | Day11 の解答 |
| `reference-app/round1/` | 1周目の完成形（Todoチュートリアル＋セキュリティチュートリアルの範囲） | Day12〜16 の解答 |
| `reference-app/final/` | 2周目まで終えた完成形 | Day17〜20 の解答 |
| `reference-app/checkpoints/` | 各段階と、発展A（登録）・発展B（期限日）の解答例を組み立てる差分 | Day13〜15、17〜18、発展課題 |

- 解答例のコードは、ここから取ります。GitHub Actionsで、round1・final と、checkpoints で組み立てた途中の Day の状態を毎回ビルド・テストし、Tomcat 11 で起動して画面を通しで操作しています。
- 受講者が自分のコードと見比べるときにも使えます。
- 完成版アプリはWebサイトには表示されません（ソースはGitHubで見られます）。

---

## 8. 教材を書くときのルール

教材を直す人・増やす人向けのルールです。

1. **名前はこのページに合わせる。** テーブル名・列名・クラス名・メソッド名・URL・メッセージコードを変えるときは、先にこのページを変えてから各Dayに反映する。
2. **問題ページには完成コードを載せない。** 問題ページの解説では、考え方と短い例だけを示す。例は、演習の答えになるコードではなく、受講者が知っている別の題材（Phase2 で使ったテーブルなど）で書き、名前を置き換えただけでは答えにならないように、条件の数や組み合わせを変える。演習用のコードは `// TODO:` を埋める形の雛形にする。書かせる部分の完成コードは、解答ページにだけ載せる。**その日の狙いでない部分（画面の部品、import、定型のクラスなど）は、完成したコードを「貼り付け用」として渡してよい。** 渡すときは、どこが今日の変更で、何のためかを添える。`// TODO:` には、やることの意図だけを書き、答えに近いコードは書かない。
3. **解答ページのコードは完成版アプリ（`reference-app/round1` または `final`）から取る。** 手で書き直さない。
4. **前の日に作っていないものを使わない。** 使う場合は「Day○で作ったクラスを使います」と明記する。
5. **バージョンを書くときは、このページの「2. 使う技術とバージョン」に合わせる。**
6. **図は SVG で作る。** 罫線や矢印の文字で描くと、フォントによって枠や矢印がずれる。`_tools/phaseN.py` に図を書き、`python3 java_sql_spring_curriculum/_tools/figures.py` で作って、本文には `{% raw %}{% include figure.html src="…" alt="…" caption="…" %}{% endraw %}` で入れる。`assets/figures/` の SVG は手で書き換えない。フォルダの一覧（`├──`）や実行結果は、文字のままでよい。Eclipse などの画面は、必要なところだけを切り抜いた PNG（2倍の解像度）を `assets/screenshots/` に置き、{% raw %}`{% include screenshot.html src="…" width="…" alt="…" caption="…" %}`{% endraw %} で入れる。例外として、ボタンで1ステップずつ進む図（Phase1 Day1 の `_includes/stamp-card-trace.html`）は、操作に使う `data-*` を持つので、SVG を include に直接書く。動きは `assets/js/site.js` の「実行を追う図」、見た目は `assets/css/style.scss` にある。図とステップが Day1 に入っていることは、`pages-build-check.yml` の「Java Phase 1 Day 1：実行を追う図」で確かめる。
7. **新人が手を止めない書き方にする。** 「何をするか」だけでなく「どこに・どのファイルを・どう作るか」まで書く。初めて出てくる用語には一言説明を付ける。
8. **そのまま貼り付けるだけの長いコードは、折りたたむ。** 完成版の設定ファイルや部品など、読まなくても先に進めるものが対象。`// TODO:` があるコードや、本文の説明や問いのために中身を読んでもらうコードは、折りたたまない。次の形で書くと、見出しの横にコピーボタンが付き、閉じたままコピーできる。1つの `paste-code` に入れるコードは1つにし、`<summary>` には「貼り付け用：」に続けて、貼り付け先のファイル名を書く。ファイルの一部だけのときは、「list.jsp の Finish ボタンの部分」のように、どこに入れるかも書く（ファイル全体と間違えて上書きしないように）。`<div>` と `<details>` の両方に `markdown="1"` を付ける。

   ~~~html
   <div class="paste-code" markdown="1">
   <details markdown="1">
   <summary>貼り付け用：TestData.java</summary>

   （ここに、コードブロックを1つ書く）

   </details>
   </div>
   ~~~
