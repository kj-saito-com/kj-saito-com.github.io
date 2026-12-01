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
| IDE | Eclipse（Pleiades All in One Java Full Edition） | 最新版 | JDKとTomcatの設定が楽なため |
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
| | 10 | トラブルシューティングとトランザクション |
| Phase3 Webアプリ | 11 | Webアプリの仕組み（HTTP、セッション）とSpringの基本（DI、AOP） |
| | 12 | TERASOLUNAの全体像とブランクプロジェクト |
| | 13 | 要件定義と設計（このページを読み解く）、テーブル作成 |
| | 14 | Domain層（エンティティ、業務例外、メッセージ） |
| | 15 | Repository層（MyBatis） |
| | 16 | Service層（トランザクション、業務ルール） |
| | 17 | Form と Controller（入力チェック、画面遷移） |
| | 18 | Spring Security（ログイン、パスワード、認可） |
| | 19 | View層（JSP） |
| | 20 | 総合演習（結合・動作確認・振り返り） |

Phase3 は **下の層から順に** 作ります（Domain → Repository → Service → Controller → View）。
「まだ作っていないクラスを使うコードが先に出てくる」ことがないようにするためです。
Day14〜18 の段階では画面がまだないので、動作はテストコードで確認します。

---

## 4. ToDoアプリの仕様

### 4.1 機能一覧

| No | 機能 | ログイン | 説明 |
|---|---|---|---|
| F01 | ログイン | 不要 | ユーザー名とパスワードでログインする |
| F02 | ログアウト | 必要 | ログアウトしてログイン画面に戻る |
| F03 | アカウント登録 | 不要 | ユーザー名とパスワードを登録する |
| F04 | ToDo一覧 | 必要 | 自分のToDoを新しい順に10件ずつ表示する。タイトル（部分一致）と完了状態で絞り込める |
| F05 | ToDo作成 | 必要 | タイトルと説明を入力してToDoを作る |
| F06 | ToDo更新 | 必要 | タイトルと説明を変更する |
| F07 | ToDo完了／未完了に戻す | 必要 | 完了状態を切り替える |
| F08 | ToDo削除 | 必要 | ToDoを削除する（確認ダイアログあり） |

作らないもの：Remember Me（ログイン状態の保持）、メールアドレス、期限日、管理者機能。

### 4.2 業務ルール

| No | ルール | 違反したとき |
|---|---|---|
| R01 | 自分のToDoしか見たり変更したりできない | 「ToDoが見つかりません」（他人のToDoがあることも教えない） |
| R02 | 未完了のToDoは1人 **5件まで**。ToDoの作成と、完了済みを未完了に戻す操作の両方で守る | 作成・未完了に戻すことができない。メッセージ `e.td.todo.8001` |
| R03 | 完了済みのToDoは「完了」にできない。未完了のToDoは「未完了に戻す」ことができない | メッセージ `e.td.todo.8002` / `e.td.todo.8003` |
| R04 | 他の人（別の画面）が先に更新したToDoは更新できない（楽観ロック） | メッセージ `e.td.todo.8004` |
| R05 | ユーザー名は重複できない | メッセージ `e.td.account.8001` |
| R06 | パスワードはハッシュ化（ブランクプロジェクトの初期設定の PBKDF2）して保存する。平文では保存しない | ― |

**R02 を確実に守るための決まり（同時に操作されたとき）**

「件数を数えてから作成する」だけでは、同じ人が2つの画面で同時に作成ボタンを押したとき、どちらも「まだ4件」と数えてしまい、6件になることがあります。
これを防ぐため、ToDoの作成と未完了に戻す処理では、件数を数える前に **そのアカウントの `account` 行をロックします**（`SELECT … FOR UPDATE`）。
同じアカウントの処理は、先にロックを取った処理が終わる（トランザクションがコミットされる）まで待たされるので、件数の確認と更新が1件ずつ順番に行われます。
Day10 で学ぶ行ロックを、アプリの中で使う例です。

### 4.3 画面とURL

| 画面 | JSP | 説明 |
|---|---|---|
| ログイン | `login/loginForm.jsp` | |
| アカウント登録 | `account/registerForm.jsp` | |
| ToDo一覧 | `todo/list.jsp` | 検索フォーム、一覧、ページ切り替え |
| ToDo作成・更新 | `todo/form.jsp` | 作成と更新で共通の画面 |
| （共通部品） | `layout/header.jsp` | ログイン中のユーザー名とログアウトボタン。ログイン後の画面に `<%@ include %>` で入れる |

| HTTPメソッド | URL | 処理 | 結果 |
|---|---|---|---|
| GET | `/login` | ログイン画面を表示 | `login/loginForm` |
| POST | `/login` | ログイン（Spring Securityが処理） | 成功：`/todo/list` へリダイレクト、失敗：`/login?error` |
| POST | `/logout` | ログアウト（Spring Securityが処理） | `/login?logout` へリダイレクト |
| GET | `/account/register` | 登録画面を表示 | `account/registerForm` |
| POST | `/account/register` | アカウントを登録 | 成功：`/login` へリダイレクト |
| GET | `/todo/list` | 一覧を表示（`title`、`completed`、`page`、`size` で絞り込み） | `todo/list` |
| GET | `/todo/create` | 作成画面を表示 | `todo/form` |
| POST | `/todo/create` | ToDoを作成 | `/todo/list` へリダイレクト |
| GET | `/todo/{todoId}/update` | 更新画面を表示 | `todo/form` |
| POST | `/todo/{todoId}/update` | ToDoを更新 | `/todo/list` へリダイレクト |
| POST | `/todo/{todoId}/complete` | 完了にする | `/todo/list` へリダイレクト |
| POST | `/todo/{todoId}/reopen` | 未完了に戻す | `/todo/list` へリダイレクト |
| POST | `/todo/{todoId}/delete` | 削除する | `/todo/list` へリダイレクト |

- データを変更する処理はすべて POST にし、処理が終わったらリダイレクトします（PRGパターン。Day17で学びます）。
- `/login` と `/account/register` 以外は、ログインしていないと `/login` に移動します。
- `/` にアクセスしたときは `/todo/list` にリダイレクトします。

### 4.4 データベース

**テーブル定義**

`account`（アカウント）

| 列名 | 型 | 制約 | 説明 |
|---|---|---|---|
| account_id | BIGSERIAL | 主キー | アカウントID（自動採番） |
| username | VARCHAR(50) | NOT NULL、UNIQUE | ユーザー名 |
| password | VARCHAR(255) | NOT NULL | ハッシュ化したパスワード。先頭にハッシュの方式を表す `{pbkdf2}` が付く（全体で104文字） |
| enabled | BOOLEAN | NOT NULL、初期値 TRUE | 有効フラグ |
| created_at | TIMESTAMP | NOT NULL | 作成日時 |
| updated_at | TIMESTAMP | NOT NULL | 更新日時 |

`todo`（ToDo）

| 列名 | 型 | 制約 | 説明 |
|---|---|---|---|
| todo_id | BIGSERIAL | 主キー | ToDoID（自動採番） |
| account_id | BIGINT | NOT NULL、外部キー（account） | 持ち主のアカウントID |
| title | VARCHAR(100) | NOT NULL | タイトル |
| description | VARCHAR(1000) | | 説明 |
| completed | BOOLEAN | NOT NULL、初期値 FALSE | 完了フラグ |
| completed_at | TIMESTAMP | | 完了日時（未完了のときはNULL） |
| created_at | TIMESTAMP | NOT NULL | 作成日時 |
| updated_at | TIMESTAMP | NOT NULL | 更新日時 |
| version | INTEGER | NOT NULL、初期値 1 | 楽観ロック用のバージョン番号 |

列名を `id` ではなく `todo_id` / `account_id` にしているのは、JOINしたときにどのテーブルのIDかが一目で分かるようにするためです。

**DDL（`src/main/resources/database/schema.sql`）**

```sql
DROP TABLE IF EXISTS todo;
DROP TABLE IF EXISTS account;

CREATE TABLE account (
    account_id  BIGSERIAL    PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    enabled     BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE todo (
    todo_id      BIGSERIAL     PRIMARY KEY,
    account_id   BIGINT        NOT NULL REFERENCES account (account_id),
    title        VARCHAR(100)  NOT NULL,
    description  VARCHAR(1000),
    completed    BOOLEAN       NOT NULL DEFAULT FALSE,
    completed_at TIMESTAMP,
    created_at   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    version      INTEGER       NOT NULL DEFAULT 1
);

CREATE INDEX idx_todo_account_id_completed ON todo (account_id, completed);
```

**初期データ（`src/main/resources/database/data.sql`）**

動作確認用に、ユーザー名 `demo`・パスワード `demo1234` のアカウントを1件入れます。

**パスワードの保存形式**

ブランクプロジェクトの `ApplicationContextConfig` にある `passwordEncoder` は、複数のハッシュ方式を扱える `DelegatingPasswordEncoder` です。保存する値の先頭に `{pbkdf2}` のような方式名を付けて、どの方式でハッシュ化したかを区別します。
新しいパスワードは、ブランクプロジェクトの初期設定どおり **PBKDF2** でハッシュ化します。この設定は変更しません。

ただし、ブランクプロジェクトには PasswordEncoder が3つ（`passwordEncoder`、`pbkdf2PasswordEncoder`、`bCryptPasswordEncoder`）あり、Spring Security はログインの照合にどれを使えばよいか自動では決められません。
そのため `SpringSecurityConfig` に `DaoAuthenticationProvider` を定義し、**登録時と同じ `passwordEncoder` で照合する** ように指定します。指定を忘れると、登録はできてもログインできません（Day18）。

ハッシュ化は「暗号化」とは違い、元のパスワードに戻せません。ログインのときは、入力されたパスワードを同じ方法でハッシュ化して、保存してある値と比べます（Day18 で学びます）。

**データの扱い**

- データは PostgreSQL の `todo` データベース（[開発環境の準備](phase0/setup)の4章で作成）に保存します。アプリを再起動しても、作ったToDoは消えません。
- テーブルの作成と初期データの投入は、Day13 で `todo` ユーザーとして接続し、`schema.sql` → `data.sql` の順に **自分で1回実行** します。
- **最初の状態に戻したいとき** は、同じ順番でもう一度実行します。`schema.sql` の先頭でテーブルを削除（`DROP TABLE IF EXISTS`）しているので、何度実行しても同じ状態から始められます。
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

```sql
INSERT INTO account (username, password)
VALUES ('demo', '{pbkdf2}7c283d5b087222cabd10e371c90d8d7de338b1a6fb6de96a442f616a1105d3047e9e0f338942da1c0387be4812a435d9');
```

### 4.5 パッケージとクラス

ベースパッケージは `com.example.todo` です（ブランクプロジェクトを `groupId=com.example.todo`、`artifactId=todo` で作ると、このパッケージになります）。

```
com.example.todo
├── app                                   ← 画面に関係するもの（アプリケーション層）
│   ├── welcome/HelloController           ← ブランクプロジェクトにあるもの。/ を /todo/list にリダイレクトするよう変更する
│   ├── login/LoginController
│   ├── account/AccountController, AccountForm, AccountFormValidator
│   └── todo/TodoController, TodoForm, TodoSearchForm
├── domain                                ← 業務のルールとデータ（ドメイン層）
│   ├── model/Todo, Account
│   ├── repository
│   │   ├── todo/TodoRepository, TodoCriteria
│   │   └── account/AccountRepository
│   └── service
│       ├── todo/TodoService, TodoServiceImpl
│       ├── account/AccountService, AccountServiceImpl
│       └── userdetails/TodoUserDetails, TodoUserDetailsService
└── config                                ← 設定クラス（ブランクプロジェクトにあるものを編集して使う）
```

MyBatis のSQLを書くXMLは、Repositoryと同じパッケージ構成で `src/main/resources` の下に置きます。
例：`src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml`

**TERASOLUNAのやり方に合わせていること**

- Repository は **インタフェースだけ** 作ります。`TodoRepository` インタフェースがそのまま MyBatis の Mapper になるので、`TodoRepositoryImpl` のような実装クラスは作りません。
- 業務エラーの例外は自作せず、TERASOLUNA共通ライブラリの `org.terasoluna.gfw.common.exception.BusinessException` と `ResourceNotFoundException` を使います。メッセージは `ResultMessages` で渡します。
- Spring Security の `User` クラスと名前がぶつからないように、ユーザーを表すエンティティは `Account` という名前にしています。

#### ドメイン層

**`domain.model.Todo`**

| フィールド | 型 | 対応する列 |
|---|---|---|
| todoId | Long | todo_id |
| accountId | Long | account_id |
| title | String | title |
| description | String | description |
| completed | boolean | completed |
| completedAt | LocalDateTime | completed_at |
| createdAt | LocalDateTime | created_at |
| updatedAt | LocalDateTime | updated_at |
| version | int | version |

**`domain.model.Account`**

| フィールド | 型 | 対応する列 |
|---|---|---|
| accountId | Long | account_id |
| username | String | username |
| password | String | password |
| enabled | boolean | enabled |
| createdAt | LocalDateTime | created_at |
| updatedAt | LocalDateTime | updated_at |

ゲッター・セッターは手で書きます（またはEclipseで自動生成します）。Lombokは使いません。

**`domain.repository.todo.TodoCriteria`**（一覧の検索条件）

| フィールド | 型 | 説明 |
|---|---|---|
| accountId | Long | 必須。自分のToDoだけを探すため |
| title | String | 部分一致。空なら条件にしない |
| completed | Boolean | `null` なら条件にしない |

**`domain.repository.todo.TodoRepository`**

```java
public interface TodoRepository {
    Optional<Todo> findById(Long todoId);
    List<Todo> findPageByCriteria(@Param("criteria") TodoCriteria criteria,
                                  @Param("pageable") Pageable pageable);
    long countByCriteria(@Param("criteria") TodoCriteria criteria);
    long countByAccountIdAndCompleted(@Param("accountId") Long accountId,
                                      @Param("completed") boolean completed);
    void create(Todo todo);          // 採番した todoId を todo に設定する
    boolean update(Todo todo);       // version が一致したときだけ更新。更新できたら true
    void delete(Long todoId);
}
```

**`domain.repository.account.AccountRepository`**

```java
public interface AccountRepository {
    Optional<Account> findByUsername(String username);
    boolean existsByUsername(String username);
    Optional<Account> findByIdForUpdate(Long accountId);   // SELECT … FOR UPDATE で行をロックする（R02用）
    void create(Account account);    // 採番した accountId を account に設定する
}
```

**`domain.service.todo.TodoService`**

```java
public interface TodoService {
    Page<Todo> findPage(TodoCriteria criteria, Pageable pageable);
    Todo findOne(Long todoId, Long accountId);     // R01：自分のものでなければ ResourceNotFoundException
    Todo create(Todo todo);                        // R02（アカウント行をロックしてから件数を確認）
    Todo update(Todo todo);                        // R01、R04
    Todo complete(Long todoId, Long accountId);    // R01、R03
    Todo reopen(Long todoId, Long accountId);      // R01、R02（アカウント行をロックしてから件数を確認）、R03
    void delete(Long todoId, Long accountId);      // R01
}
```

**`domain.service.account.AccountService`**

```java
public interface AccountService {
    Account register(String username, String rawPassword);   // R05、R06
}
```

**`domain.service.userdetails`**

- `TodoUserDetails`：`org.springframework.security.core.userdetails.User` を継承し、`Account getAccount()` を持つ。ログイン中のアカウントIDは `getAccount().getAccountId()` で取り出す。
- `TodoUserDetailsService`：`UserDetailsService` を実装し、`AccountRepository.findByUsername` でアカウントを探す。見つからなければ `UsernameNotFoundException`。

#### アプリケーション層

**Form**

| クラス | フィールド | 入力チェック |
|---|---|---|
| `TodoForm` | title | 必須（空白だけも不可）、100文字以内 |
| | description | 1000文字以内 |
| | version | 更新時のみ使う（画面のhiddenで持ち回る） |
| `TodoSearchForm` | title | なし |
| | completed | なし（未選択・`true`・`false`） |
| `AccountForm` | username | 必須、4〜50文字、半角英数字と `_` のみ |
| | password | 必須、8〜128文字 |
| | confirmPassword | 必須。`password` と一致すること（`AccountFormValidator` でチェック） |

**入力チェックはハッシュ化の前に行う**

入力チェックは、画面から送られてきた **平文のパスワード** に対して、Controller で行います（`AccountForm` の `@Size` など）。チェックを通ったものだけを Service でハッシュ化して保存します。上限の128文字は、極端に長い入力でハッシュ化に時間がかかるのを防ぐためのものです。


**Controller**

| クラス | メソッド | URL |
|---|---|---|
| `LoginController` | `loginForm()` | GET `/login` |
| `AccountController` | `registerForm()` / `register(...)` | GET・POST `/account/register` |
| `TodoController` | `list(...)` | GET `/todo/list` |
| | `createForm()` / `create(...)` | GET・POST `/todo/create` |
| | `updateForm(...)` / `update(...)` | GET・POST `/todo/{todoId}/update` |
| | `complete(...)` / `reopen(...)` / `delete(...)` | POST `/todo/{todoId}/complete` など |

ログイン中のユーザーは、Controllerのメソッドの引数に `@AuthenticationPrincipal TodoUserDetails userDetails` と書いて受け取ります。

### 4.6 メッセージ

メッセージは `src/main/resources/i18n/application-messages.properties` に書きます。
コードの付け方は「種類.システム.機能.番号」です（TERASOLUNAガイドラインの考え方に合わせています）。

| コード | 種類 | 文言 |
|---|---|---|
| `i.td.todo.0001` | 情報 | ToDoを作成しました。 |
| `i.td.todo.0002` | 情報 | ToDoを更新しました。 |
| `i.td.todo.0003` | 情報 | ToDoを完了にしました。 |
| `i.td.todo.0004` | 情報 | ToDoを未完了に戻しました。 |
| `i.td.todo.0005` | 情報 | ToDoを削除しました。 |
| `e.td.todo.5001` | エラー | ToDoが見つかりません。（ID：{0}） |
| `e.td.todo.8001` | エラー | 未完了のToDoは{0}件までです。どれかを完了にしてから操作してください。 |
| `e.td.todo.8002` | エラー | このToDoはすでに完了しています。 |
| `e.td.todo.8003` | エラー | このToDoはまだ完了していません。 |
| `e.td.todo.8004` | エラー | ほかの画面で先に更新されました。一覧からやり直してください。 |
| `i.td.account.0001` | 情報 | アカウントを登録しました。ログインしてください。 |
| `e.td.account.8001` | エラー | このユーザー名はすでに使われています。 |
| `e.td.account.8002` | エラー | パスワードと確認用パスワードが一致しません。 |

入力チェックのメッセージ（「〜を入力してください」など）も、同じ `application-messages.properties` に `NotBlank = {0}を入力してください。` のように書きます。`{0}` には項目名が入り、項目名も同じファイルに `title = タイトル` のように書きます。

---

## 5. 完成版アプリ（reference-app）

カリキュラムの解答をすべて組み合わせた完成版のアプリを、リポジトリの `java_sql_spring_curriculum/reference-app/` に置きます。

- 解答例のコードは、この完成版アプリから取ります。完成版アプリはGitHub Actionsでビルドとテストを毎回実行しているので、解答例のコードは「動くことが確認されたコード」です。
- 受講者が自分のコードと見比べるときにも使えます。
- 完成版アプリはWebサイトには表示されません（ソースはGitHubで見られます）。

---

## 6. 教材を書くときのルール

教材を直す人・増やす人向けのルールです。

1. **名前はこのページに合わせる。** テーブル名・列名・クラス名・メソッド名・URL・メッセージコードを変えるときは、先にこのページを変えてから各Dayに反映する。
2. **問題ページには完成コードを載せない。** 問題ページの解説では、考え方と短い例だけを示す。演習用のコードは `// TODO:` を埋める形の雛形にする。完成コードは解答ページにだけ載せる。
3. **解答ページのコードは完成版アプリから取る。** 手で書き直さない。
4. **前の日に作っていないものを使わない。** 使う場合は「Day○で作ったクラスを使います」と明記する。
5. **バージョンを書くときは、このページの「2. 使う技術とバージョン」に合わせる。**
6. **新人が手を止めない書き方にする。** 「何をするか」だけでなく「どこに・どのファイルを・どう作るか」まで書く。初めて出てくる用語には一言説明を付ける。
