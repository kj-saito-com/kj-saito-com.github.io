---
layout: default
title: "Day 20: 総合演習（動作確認、例外処理、テストとレビュー、追加課題） - 解答例"
---
# Day 20: 総合演習（動作確認、例外処理、テストとレビュー、追加課題） - 解答例

演習1〜4の解答は、[`reference-app/final`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/final)（Day19 の完成形）で確かめた結果です。
演習5（追加課題）のコードは、final に [`reference-app/checkpoints/day20`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/checkpoints/day20) を重ねたものです。
GitHub Actions で、このアプリのビルド・テスト（53件）、移行の SQL、Tomcat で起動して画面から期限日を操作できることを毎回確かめています。

## 演習1: 仕様と動きを照合する

確かめ方の例です。テストの名前は「クラス名.メソッド名」です。

| No | 確かめ方 |
|---|---|
| F01 | ブラウザ：12件作って10件ずつ表示されること、タイトル・状態で検索し、条件を付けたまま2ページ目に進めること（Day18 演習5）。テスト：`TodoRepositoryTest.ページ単位で新しい順に取得できる`、`検索条件で自分のToDoだけを絞り込める` |
| F01 | ブラウザ：URL に `page=99` を付けて開く |
| F02 | テスト：`TodoControllerTest.作成すると一覧に表示される` |
| F03・F08 | テスト：`TodoControllerTest.完了と未完了に戻すができる` |
| F04 | テスト：`TodoControllerTest.削除できる`。確認ダイアログはブラウザで（テストでは確かめていない） |
| F05 | テスト：`LoginTest` の5つ。ブラウザ：ログアウトして、一覧の URL を開くとログイン画面になる |
| F06 | テスト：`AccountControllerTest.ログイン中のアカウント情報を表示できる` |
| F07 | テスト：`TodoControllerTest.更新できる_古いバージョンでは更新できない_B05` |
| F09 | テスト：`AccountControllerTest.登録したアカウントでログインできる` |
| B01〜B07 | 演習3の表 |

**実装ヒントの答え**

1. B02 は、ブラウザでは **2つのタブ** で確かめられます。両方のタブで一覧を開き、タブ1で Finish を押したあと、タブ2（まだ Finish ボタンが出ている）で同じ ToDo の Finish を押すと、「このToDoはすでに完了しています。」と表示されます。画面にボタンを出さないことと、サーバーでチェックすることは別の話で、**サーバーのチェックがあるから安全** です。
2. 開発者ツールで `todoId` を他人の ToDo の ID に書き換えて Finish を押すと、404（Resource Not Found Error!）になります。`finish` も `findOne` で持ち主を確かめているからです。画面からの値は書き換えられる前提で、サーバーで必ず確かめます。
3. 更新画面の `todoId` を書き換えて「Update」を押したときも、404 になります。`update` も `findOne` で取り出しているからです。更新画面を開けないこと（`updateForm` の確認）と、更新できないこと（`update` の確認）は、別の処理なので、両方を確かめます。

## 演習2: 例外が起きたときの画面とログを確かめる

| | 画面 | ログ（Console・`todo-application.log`） | 監視ログ（`todo-monitoring.log`） |
|---|---|---|---|
| 1. 見つからない | 404。タイトル「Resource Not Found Error!」、`[e.xx.fw.5001] Resource not found.` と「ToDoが見つかりません。（ID：nothing）」 | `WARN` で `[e.xx.fw.5001]` と `ResourceNotFoundException`（コード `e.td.todo.5001`） | 出ない |
| 2. 業務エラー | 一覧画面のまま、「未完了のToDoは5件までです。どれかを完了にしてから操作してください。」 | `WARN` で `[e.xx.fw.8001]` と `BusinessException`（コード `e.td.todo.8001`） | 出ない |
| 3. システムエラー | 500。タイトル「System Error!」、`[e.xx.fw.9001] System error occurred!` | `ERROR` で `[e.xx.fw.9001] Could not open JDBC Connection for transaction` と、スタックトレース | `ERROR` で同じ1行 |

{:start="4"}
4. 詳しい内容を画面に出すと、攻撃する人に、サーバーの構成（データベースの種類、ホスト名、ポート番号、使っているライブラリ）を教えることになるからです。また、利用者にとっては意味の分からない情報です。利用者には「システムエラーが発生した」ことだけを伝え、詳しい内容はログに残して、開発者・運用担当者が調べます。画面の例外コード（`e.xx.fw.9001`）は、問い合わせを受けたときに、どの種類のエラーかを確かめる手がかりになります。
5. 同じ `X-Track` の行を集めると、そのリクエストの最初から最後まで（どの URL に、どのユーザーがアクセスし、どの Controller のメソッドが呼ばれ、どこで例外が起きたか）を追えます。たくさんの人が同時に使っているとき、ログには複数のリクエストの行が混ざって出るので、1つのリクエストの行だけを取り出すのに使います。

## 演習3: 業務ルールとテストの対応を確かめる

**1. 対応表**

| ルール | テスト |
|---|---|
| B01 | `TodoServiceImplTest.create_未完了が5件なら作成できない_B01`、`unfinish_未完了が5件なら戻せない_B01`、`create_未完了が4件なら作成でき_アカウント行をロックしてから数える`、`TodoControllerTest.未完了が5件あると作成できない_B01` |
| B02 | `TodoServiceImplTest.finish_完了済みなら業務エラー_B02` |
| B03 | `TodoServiceImplTest.findOne_他人のToDoは見つからない扱いになる_B03`、`delete_他人のToDoは削除できない_B03`、`TodoControllerTest.他人のToDoは表示も削除もできない_B03`、`TodoRepositoryTest.検索条件で自分のToDoだけを絞り込める` |
| B04 | `TodoServiceImplTest.unfinish_未完了のToDoは戻せない_B04` |
| B05 | `TodoRepositoryTest.バージョンが古ければ更新されない_楽観ロック`、`TodoServiceImplTest.update_バージョンが合わなければ業務エラー_B05`、`TodoControllerTest.更新できる_古いバージョンでは更新できない_B05` |
| B06 | `AccountServiceImplTest.ユーザー名が使われていたら登録できない_B06`、`AccountServiceImplTest.同時に同じユーザー名が登録されたら登録できない_B06`、`AccountControllerTest.使われているユーザー名は登録できない_B06`、`AccountRepositoryTest.同じユーザー名は登録できない` |
| B07 | `AccountServiceImplTest.登録するとパスワードはハッシュ化して保存される_B07`、`AccountControllerTest.登録したアカウントでログインできる` |

**3. 壊したときに失敗するテスト**（final で確かめた結果）

| No | 失敗したテスト |
|---|---|
| ① `>=` を `>` | `TodoServiceImplTest.create_未完了が5件なら作成できない_B01`、`TodoServiceImplTest.unfinish_未完了が5件なら戻せない_B01`、`TodoControllerTest.未完了が5件あると作成できない_B01` |
| ② `AND version` を消す | `TodoRepositoryTest.バージョンが古ければ更新されない_楽観ロック`、`TodoControllerTest.更新できる_古いバージョンでは更新できない_B05` |
| ③ `filter` を消す | `TodoServiceImplTest.findOne_他人のToDoは見つからない扱いになる_B03`、`TodoServiceImplTest.delete_他人のToDoは削除できない_B03`、`TodoControllerTest.他人のToDoは表示も削除もできない_B03` |
| ④ `update` の持ち主チェックを外す | **なし**（45件が全部成功する） |

①で「4件なら作成できる」テストは失敗しません。`>` に変えても、4件のときは作成できるからです。**境界の値（ちょうど5件）のテスト** があることで、`>=` と `>` の違いに気づけます。

②で `TodoServiceImplTest.update_バージョンが合わなければ業務エラー_B05` は失敗しません。このテストは Repository をモックにしていて、「Repository が `false` を返したら業務エラーにする」ことだけを確かめているからです。SQL の誤りは、実際のデータベースを使う Repository のテストと Controller のテストが見つけます。**層ごとのテストは、それぞれ守っているものが違う** ことが分かります。

④では、1つも失敗しません。B03 のテストが確かめているのは「表示」と「削除」で、「更新」のテストはないからです。対応表の B03 の行にテストの名前が4つ並んでいても、テストのない操作が残っていることが、壊してみて分かります。「完了」と「未完了に戻す」にも、持ち主を確かめるテストはありません。同じ形で足せます。

**4. 足すテスト**（`TodoServiceImplTest`）

<!-- answer-check: skip 演習3の手順4で、受講者が自分で足すテストの例。reference-app には入っていない -->
```java
    @Test
    void update_他人のToDoは更新できない_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));
        Todo input = todo("id-1", ME, false);

        assertThrows(ResourceNotFoundException.class, () -> todoService.update(input));

        verify(todoRepository, never()).update(any());
    }
```

このテストを足してから④をもう一度試すと、`update_他人のToDoは更新できない_B03` が失敗します。

## 演習4: コードレビュー

レビューの例です。**順番や言い回しは、同じでなくてかまいません。** 判断と理由がつながっていて、同期が次に何をすればよいかが分かれば完了です。表の番号は、下の「見つかる問題の一覧」の番号です。

### レビューの例

**1. 判断**

直してからマージする。今は、当てはまる ToDo があると更新がエラーになり、一括完了が動かない。しかも、そのエラーだけを直すと、ほかの人の ToDo まで完了にできるようになるため。

**2. マージを止める理由（急いで直すべき順）**

| 順番 | 止める理由 | この順にした理由 |
|---|---|---|
| ① | ほかの人の ToDo を完了にできる。`username` を URL から受け取っている（1）。検索の SQL が `${keyword}` で、SQL インジェクションができる（2） | ほかの利用者のデータが変わり、どれが元は未完了だったか分からなくなるので、元に戻せない |
| ② | 本人が知らないうちに操作される。更新が GET のリンク（4）。タイトルをエスケープせずに表示している（3） | 利用者が、ほかのサイトや、細工されたタイトルの出る画面を開くだけで起こる |
| ③ | 正しく使っても動かない。`readOnly = true` のトランザクションで更新している（5）。処理のあとにリダイレクトせず、一覧も正しく表示されない（7）。完了にした ToDo のタイトルを出す欄に、Controller が値を渡していない。「まとめて完了」のリンクの `${keyword}` にも、値が入っていない（一覧の検索語は `todoSearchForm.todoTitle` に入っている）ので、空の検索語が送られ、自分の未完了が全部対象になる | 困るのは自分だけで、ほかの人のデータは変わらないが、機能として使えない |
| ④ | 完了にした件数が、実際と食い違うことがある。`update` の戻り値を見ていない（6） | 同時に操作されたときだけ起こる |
| ⑤ | テストがない（10） | ①〜④が直ったことと、あとで壊れていないことを確かめられない |

①と②の中には、今の動きを見ただけでは気づきにくいものがあります。**③だけを直すと表に出てくる** ので、一緒に直す必要があります。

- **①と、②の GET での更新（4）**：今は `readOnly = true` のせいで `UPDATE` がエラーになり、データは変わりません。`readOnly` だけを外すと、ほかの人の ToDo や、本人が知らないうちの更新が、本当に起こるようになります。
- **②のエスケープ漏れ（3）**：`readOnly` とは関係がありません。今は Controller が JSP に値を渡していないので、何も表示されないだけです。タイトルを渡すように直すと、スクリプトが動くようになります。

**3. マージを止めるほどではないこと**

- メッセージの文言を、メッセージコードにする（8）
- 1件ずつ `UPDATE` している（9）。未完了は1人5件までなので、今は困らない

**4. 直したあとに確かめること**

| 対応する理由 | 確かめること |
|---|---|
| ① | 別のユーザー名をパラメータに付けて送っても、自分の ToDo だけが完了になる（Controller のテスト）。`%` や `'` を含む語で検索しても、その文字を含む自分の ToDo だけが対象になる（Repository のテスト） |
| ② | GET では実行できず、CSRF トークンのない POST は拒否される（Controller のテスト）。タイトルが `<script>alert(1)</script>` の ToDo を一括で完了にすると、「完了にした ToDo のタイトル」の欄に、文字のまま表示される（ブラウザ） |
| ③ | 一覧で、2件が当てはまる語で検索してから「まとめて完了」を押すと、その2件だけが完了になり、**当てはまらない未完了の ToDo は変わらない**。一覧に戻って、メッセージと2件のタイトルが出る（Service から完了にした ToDo の一覧を返し、Controller がフラッシュ属性の `finishedTodos` でリダイレクト先に渡す）。そのあと再読み込みしても、もう一度実行されない（ブラウザ） |
| ④ | `update` が `false` を返したときに、業務エラーになる（Service のテスト） |
| ⑤ | 上のテストを足して、`mvn test` が全部成功する |

### 見つかる問題の一覧

| No | 問題 | 起こること | 直し方 | 重さ |
|---|---|---|---|---|
| 1 | Controller が `username` を画面（リクエストパラメータ）から受け取っている | URL の `username` を書き換えるだけで、**他人の ToDo をまとめて完了にできる**（B03 違反） | `@AuthenticationPrincipal AccountUserDetails userDetails` から `userDetails.getUsername()` を使う | 必ず直す |
| 2 | SQL で `${keyword}` を使っている | **SQL インジェクション**。たとえば keyword に `' OR 'a' LIKE '` を入れると、SQL が `… AND todo_title LIKE '%' OR 'a' LIKE '%'` になり、`OR` の後ろがいつも正しいので、**全員の ToDo（完了済みも）** が対象になる | `#{…}` にして、`QueryEscapeUtils.toContainingCondition` でエスケープし、`ESCAPE '~'` を付ける（Day18） | 必ず直す |
| 3 | JSP で `${todo.todoTitle}` と `${keyword}`・`${username}` をエスケープせずに出している | **XSS**。タイトルに `<script>` を入れた ToDo があると、画面を開いた人のブラウザでスクリプトが動く | `${f:h(todo.todoTitle)}`。URL に入れる値は `${f:u(keyword)}` | 必ず直す |
| 4 | データを変える操作が GET（リンク）になっている | GET には CSRF トークンが付かないので、**ほかのサイトに置かれたリンクや画像を開いただけで、まとめて完了にされる**。ブラウザの先読みや履歴からの再表示でも実行されることがある | `@PostMapping` にして、`<form:form method="post">` のボタンで送る | 必ず直す |
| 5 | Service のメソッドが `@Transactional(readOnly = true)` | 読み取り専用のトランザクションの中で `UPDATE` を実行するので、PostgreSQL がエラーにする（`cannot execute UPDATE in a read-only transaction`）。**機能がまったく動かない** | `readOnly = true` を外す（クラスの `@Transactional` だけにする） | 必ず直す |
| 6 | `todoRepository.update` の戻り値（楽観ロックの結果）を見ていない | Service が `findByTitle` で読み込んでから `UPDATE` するまでの間に、ほかのリクエストが同じ ToDo を更新すると、その ToDo は `version` が合わずに更新されない。それなのに「完了にしました」の件数に数えられ、**画面の件数と実際が食い違う**（Day17 の完了と同じく、比べるのは Service が読み込んだときの `version` で、一覧を開いたときの `version` ではない） | `save` と同じように、`false` なら業務エラー（`e.td.todo.8004`）にする。まとめて処理する場合は、1件でも失敗したら全部取り消す（例外でロールバック）か、成功した件数だけを返すかを、仕様として決める | 必ず直す |
| 7 | POST・処理のあとに、リダイレクトせずに `"todo/list"` を返している | **PRG パターン違反**。再読み込みで同じ処理がもう一度動く。また、一覧の表示に必要な `page` などを Model に入れていないので、一覧が正しく表示されない | `RedirectAttributes` のフラッシュ属性にメッセージを入れて、`redirect:/todo/list` にする | 必ず直す |
| 8 | メッセージの文言を Java に直接書いている | 文言を直すたびに Java を直す必要があり、ほかのメッセージと言い回しがそろわない | メッセージコード（例：`i.td.todo.0006 = {0}件のToDoを完了にしました。`）を足し、`ResultMessages.success().add("i.td.todo.0006", count)` | できれば直す |
| 9 | ループの中で1件ずつ `UPDATE` している | 件数が多いと SQL の回数が増えて遅い（ただし、楽観ロックを1件ずつ確かめたいなら、この形にも理由がある） | 件数が多くなる場合は、`UPDATE todo SET finished = true, version = version + 1 WHERE username = ? AND finished = false AND todo_title LIKE ?` の1回にまとめることを検討する | できれば直す |
| 10 | 一括完了のテストがない | 1〜7 のどれも、テストで見つけられない | Repository（自分の ToDo だけ、エスケープ）、Service（楽観ロックの失敗）、Controller（他人のユーザー名を送っても自分の ToDo だけ、POST と CSRF）のテストを足す | 必ず直す |

ほかにも、`keyword` が空のときに全部の未完了が完了になってしまう（確認なしに大量に変わる）、完了にした ToDo のタイトルを出す `finishedTodos` を Controller が Model に入れていない、なども指摘できます。

> 1〜4 は、Day11〜18 でそれぞれ「なぜそうするのか」を学んだものです。動かしてみて正しく見えても、**悪意のある人がどう使えるか** を考えないと見つからない問題です。レビューでは、観点の表を上から順に当てはめると、見落としを減らせます。

## 演習5: 追加課題：期限日

### 設計

| 層 | ファイル | 変えること |
|---|---|---|
| テーブル | `migration-day20.sql`、`schema.sql` | `todo` に `due_date DATE`（空でもよい） |
| Model | `Todo` | `dueDate`（`LocalDate`、`@DateTimeFormat(pattern = "yyyy/MM/dd")`）、`isOverdue(LocalDate today)` |
| Repository | `TodoRepository.xml` | `resultMap`・`selectColumns`・`create`・`update` に `due_date` |
| Service | `TodoServiceImpl` | `update` で画面の期限日を写す |
| Form・Controller | `TodoForm`、`TodoController` | `dueDate`（ISO 形式、B08 は作成のときだけ `@FutureOrPresent`）。`list` で `today`、`updateForm` で期限日を Form に入れる |
| 画面 | `todo/list.jsp`、`todo/updateForm.jsp`、`styles.css` | 期限日の入力欄、一覧の期限日の列と「期限切れ」 |
| メッセージ | `application-messages.properties` | `FutureOrPresent.todoForm.dueDate`、`typeMismatch.todoForm.dueDate`、項目名 `dueDate` |
| テスト | `TodoTest`、`TodoRepositoryDueDateTest`、`TodoDueDateControllerTest` | 期限切れの判定、期限日の登録・更新、B08、型変換のエラー |

`TodoMapper` は変えません。`TodoForm` と `Todo` の `dueDate` は名前も型（`LocalDate`）も同じなので、MapStruct が自動で詰め替えます。

### `src/main/resources/database/migration-day20.sql`

```sql
-- Day20 追加課題：todo テーブルに期限日の列を足す。今までのToDoは消さずに残す。
-- 期限日は空でもよい列なので、既存の行は NULL（期限なし）になり、そのまま足せる。
ALTER TABLE todo ADD COLUMN due_date DATE;
```

### `src/main/resources/database/schema.sql`

```sql
-- 完成形（Day19まで）に、Day20 の追加課題（期限日）を足したテーブル。何度実行しても同じ状態になる。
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
    version          INTEGER       NOT NULL DEFAULT 1,
    due_date         DATE
);

CREATE INDEX idx_todo_username_finished ON todo (username, finished);
```

### `src/main/java/com/example/todo/domain/model/Todo.java`

```java
package com.example.todo.domain.model;

import java.io.Serializable;
import java.time.LocalDate;
import java.time.LocalDateTime;

import org.springframework.format.annotation.DateTimeFormat;

/**
 * ToDo（todo テーブルの1行）。
 * todoId〜createdAt は Todoチュートリアルと同じ。username・todoDescription・version は Day18、dueDate は Day20（追加課題）で追加。
 */
public class Todo implements Serializable {

    private static final long serialVersionUID = 1L;

    private String todoId;

    private String todoTitle;

    private boolean finished;

    /** 画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd HH:mm")
    private LocalDateTime createdAt;

    /** 持ち主のユーザー名（Day17）。 */
    private String username;

    /** 説明（Day18）。 */
    private String todoDescription;

    /** 期限日（Day20 追加課題）。なくてもよい。画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd")
    private LocalDate dueDate;

    /** 楽観ロック用のバージョン番号（Day18）。 */
    private int version;

    public String getTodoId() {
        return todoId;
    }

    public void setTodoId(String todoId) {
        this.todoId = todoId;
    }

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public boolean isFinished() {
        return finished;
    }

    public void setFinished(boolean finished) {
        this.finished = finished;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
    }

    public LocalDate getDueDate() {
        return dueDate;
    }

    public void setDueDate(LocalDate dueDate) {
        this.dueDate = dueDate;
    }

    public int getVersion() {
        return version;
    }

    public void setVersion(int version) {
        this.version = version;
    }

    /**
     * 指定したユーザーの持ち物かどうかを返す（業務ルール B03 用）。
     * @param username ユーザー名
     * @return 持ち主が同じなら true
     */
    public boolean isOwnedBy(String username) {
        return this.username != null && this.username.equals(username);
    }

    /**
     * 期限切れかどうかを返す（Day20 追加課題）。未完了で、期限日が today より前なら期限切れ。
     * 今日の日付を引数で受け取るのは、テストで日付を決めて確かめられるようにするため。
     * @param today 今日の日付
     * @return 期限切れなら true
     */
    public boolean isOverdue(LocalDate today) {
        return !finished && dueDate != null && dueDate.isBefore(today);
    }
}
```

### `src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<!-- namespace は Repository インタフェースの完全修飾名と同じにする -->
<mapper namespace="com.example.todo.domain.repository.todo.TodoRepository">

    <!-- 列（todo_id）と Todo のフィールド（todoId）の対応 -->
    <resultMap id="todoResultMap" type="Todo">
        <id property="todoId" column="todo_id" />
        <result property="todoTitle" column="todo_title" />
        <result property="finished" column="finished" />
        <result property="createdAt" column="created_at" />
        <result property="username" column="username" />
        <result property="todoDescription" column="todo_description" />
        <result property="version" column="version" />
        <result property="dueDate" column="due_date" />
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username,
        todo_description,
        version,
        due_date
    </sql>

    <!-- 検索条件。件数取得と一覧取得で同じ条件を使うので、共通にしておく（Day19） -->
    <sql id="whereByCriteria">
        <where>
            username = #{criteria.username}
            <if test="criteria.todoTitle != null and criteria.todoTitle != ''">
                <!-- %や_を含むタイトルでも正しく部分一致検索できるよう、TERASOLUNAの部品でエスケープする -->
                <bind name="todoTitleContaining"
                    value="@org.terasoluna.gfw.common.query.QueryEscapeUtils@toContainingCondition(criteria.todoTitle)" />
                AND todo_title LIKE #{todoTitleContaining} ESCAPE '~'
            </if>
            <if test="criteria.createdFrom != null">
                AND created_at >= #{criteria.createdFrom}
            </if>
            <if test="criteria.createdTo != null">
                AND created_at &lt; (CAST(#{criteria.createdTo} AS date) + 1)
            </if>
            <if test="criteria.finished != null">
                AND finished = #{criteria.finished}
            </if>
        </where>
    </sql>

    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        WHERE
            todo_id = #{todoId}
    </select>

    <select id="findPageByCriteria" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        <include refid="whereByCriteria" />
        ORDER BY
            created_at DESC, todo_id
        LIMIT #{pageable.pageSize}
        OFFSET #{pageable.offset}
    </select>

    <select id="countByCriteria" resultType="_long">
        SELECT
            COUNT(*)
        FROM
            todo
        <include refid="whereByCriteria" />
    </select>

    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at,
            username,
            todo_description,
            version,
            due_date
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt},
            #{username},
            #{todoDescription},
            1,
            #{dueDate}
        )
    </insert>

    <!-- 楽観ロック（Day18）：画面を開いたときの version と一致したときだけ更新し、version を1増やす。
         ほかの画面で先に更新されていると、0件更新になる（戻り値は false） -->
    <update id="update" parameterType="Todo">
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            todo_description = #{todoDescription},
            due_date = #{dueDate},
            finished = #{finished},
            version = version + 1
        WHERE
            todo_id = #{todoId}
            AND version = #{version}
    </update>

    <delete id="delete" parameterType="Todo">
        DELETE FROM
            todo
        WHERE
            todo_id = #{todoId}
    </delete>

    <select id="countByUsernameAndFinished" resultType="_long">
        SELECT
            COUNT(*)
        FROM
            todo
        WHERE
            username = #{username}
            AND finished = #{finished}
    </select>
</mapper>
```

### `src/main/java/com/example/todo/domain/service/todo/TodoServiceImpl.java`

```java
package com.example.todo.domain.service.todo;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoCriteria;
import com.example.todo.domain.repository.todo.TodoRepository;

@Service
@Transactional
public class TodoServiceImpl implements TodoService {

    /** 業務ルール B01：未完了のToDoの上限。 */
    static final long MAX_UNFINISHED_COUNT = 5;

    private final TodoRepository todoRepository;

    private final AccountRepository accountRepository;

    public TodoServiceImpl(TodoRepository todoRepository, AccountRepository accountRepository) {
        this.todoRepository = todoRepository;
        this.accountRepository = accountRepository;
    }

    @Override
    @Transactional(readOnly = true)
    public Page<Todo> findPage(TodoCriteria criteria, Pageable pageable) {
        long total = todoRepository.countByCriteria(criteria);
        List<Todo> todos = total == 0 ? List.of()
                : todoRepository.findPageByCriteria(criteria, pageable);
        return new PageImpl<>(todos, pageable, total);
    }

    @Override
    @Transactional(readOnly = true)
    public Todo findOne(String todoId, String username) {
        // B03：他人のToDoのときも「見つからない」と同じ扱いにする（他人のToDoがあることを教えない）
        return todoRepository.findById(todoId)
                .filter(todo -> todo.isOwnedBy(username))
                .orElseThrow(() -> new ResourceNotFoundException(
                        ResultMessages.error().add("e.td.todo.5001", todoId)));
    }

    @Override
    public Todo create(Todo todo) {
        checkUnfinishedCount(todo.getUsername());

        // IDと作成日時は、画面から受け取らずにここで決める
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setCreatedAt(LocalDateTime.now());
        todo.setFinished(false);
        todo.setVersion(1);
        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo update(Todo todo) {
        Todo current = findOne(todo.getTodoId(), todo.getUsername());
        current.setTodoTitle(todo.getTodoTitle());
        current.setTodoDescription(todo.getTodoDescription());
        current.setDueDate(todo.getDueDate()); // Day20 追加課題
        // version は画面から受け取った値を使う（画面を開いたあとに誰かが更新していたら、ここで食い違う）
        current.setVersion(todo.getVersion());
        return save(current);
    }

    @Override
    public Todo finish(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        // B02：完了済みのToDoは完了にできない
        if (todo.isFinished()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8002"));
        }
        todo.setFinished(true);
        return save(todo);
    }

    @Override
    public Todo unfinish(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        // B04：未完了のToDoは未完了に戻せない
        if (!todo.isFinished()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8003"));
        }
        checkUnfinishedCount(username);
        todo.setFinished(false);
        return save(todo);
    }

    @Override
    public void delete(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        todoRepository.delete(todo);
    }

    /**
     * 業務ルール B01 のチェック。
     * 件数を数える前にアカウント行をロックして、同じアカウントの処理が同時に進まないようにする。
     */
    private void checkUnfinishedCount(String username) {
        accountRepository.findByIdForUpdate(username)
                .orElseThrow(() -> new IllegalStateException("account not found: " + username));
        long unfinishedCount = todoRepository.countByUsernameAndFinished(username, false);
        if (unfinishedCount >= MAX_UNFINISHED_COUNT) {
            throw new BusinessException(
                    ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT));
        }
    }

    /** 更新して、楽観ロックに失敗したら業務エラーにする（B05）。 */
    private Todo save(Todo todo) {
        if (!todoRepository.update(todo)) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8004"));
        }
        todo.setVersion(todo.getVersion() + 1);
        return todo;
    }
}
```

### `src/main/java/com/example/todo/app/todo/TodoForm.java`

```java
package com.example.todo.app.todo;

import java.io.Serializable;
import java.time.LocalDate;

import jakarta.validation.constraints.FutureOrPresent;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import org.springframework.format.annotation.DateTimeFormat;

/**
 * ToDoの入力値。作成・完了・削除（Todoチュートリアル）と、更新・未完了に戻す（教材で追加）で同じ Form を使い、
 * 入力チェックはグループで切り替える。
 */
public class TodoForm implements Serializable {

    /** 作成のときだけチェックするグループ。 */
    public static interface TodoCreate {
    }

    /** 完了のときだけチェックするグループ。 */
    public static interface TodoFinish {
    }

    /** 削除のときだけチェックするグループ。 */
    public static interface TodoDelete {
    }

    /** 更新のときだけチェックするグループ（Day18）。 */
    public static interface TodoUpdate {
    }

    /** 未完了に戻すときだけチェックするグループ（Day18）。 */
    public static interface TodoUnfinish {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class, TodoUnfinish.class })
    private String todoId;

    @NotNull(groups = { TodoCreate.class, TodoUpdate.class })
    @Size(min = 1, max = 30, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoTitle;

    /** 説明（Day18）。 */
    @Size(max = 1000, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoDescription;

    /**
     * 期限日（Day20 追加課題）。なくてもよい。
     * 画面の <input type="date"> は「2026-12-24」の形で送るので、ISO 形式（yyyy-MM-dd）で受け取る。
     * B08：作成するときは、過去の日付にできない（更新では、期限を過ぎたToDoの内容を直せるようにチェックしない）。
     */
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    @FutureOrPresent(groups = { TodoCreate.class })
    private LocalDate dueDate;

    /** 更新画面を開いたときのバージョン番号。hidden で持ち回る（Day18、楽観ロック用）。 */
    @NotNull(groups = { TodoUpdate.class })
    private Integer version;

    public String getTodoId() {
        return todoId;
    }

    public void setTodoId(String todoId) {
        this.todoId = todoId;
    }

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
    }

    public LocalDate getDueDate() {
        return dueDate;
    }

    public void setDueDate(LocalDate dueDate) {
        this.dueDate = dueDate;
    }

    public Integer getVersion() {
        return version;
    }

    public void setVersion(Integer version) {
        this.version = version;
    }
}
```

### `src/main/java/com/example/todo/app/todo/TodoController.java`

```java
package com.example.todo.app.todo;

import java.time.LocalDate;

import jakarta.validation.groups.Default;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.WebDataBinder;
import org.springframework.web.bind.annotation.InitBinder;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.app.todo.TodoForm.TodoCreate;
import com.example.todo.app.todo.TodoForm.TodoDelete;
import com.example.todo.app.todo.TodoForm.TodoFinish;
import com.example.todo.app.todo.TodoForm.TodoUnfinish;
import com.example.todo.app.todo.TodoForm.TodoUpdate;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoCriteria;
import com.example.todo.domain.service.todo.TodoService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

@Controller
@RequestMapping("todo")
public class TodoController {

    /** 一覧の1ページの件数。 */
    private static final int PAGE_SIZE = 10;

    private final TodoService todoService;

    private final TodoMapper beanMapper;

    public TodoController(TodoService todoService, TodoMapper beanMapper) {
        this.todoService = todoService;
        this.beanMapper = beanMapper;
    }

    /** 画面の入力欄で使う Form を用意する。 */
    @ModelAttribute
    public TodoForm setUpForm() {
        return new TodoForm();
    }

    @ModelAttribute
    public TodoSearchForm setUpSearchForm() {
        return new TodoSearchForm();
    }

    @InitBinder("todoSearchForm")
    public void initSearchBinder(WebDataBinder binder) {
        binder.addValidators(new TodoSearchFormValidator());
    }

    @GetMapping("list")
    public String list(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated TodoSearchForm todoSearchForm, BindingResult errors,
            @PageableDefault(size = PAGE_SIZE) Pageable pageable,
            Model model) {
        if (errors.hasErrors()) {
            return "todo/list";
        }
        return showPage(userDetails, todoSearchForm, pageable, model);
    }

    private String showPage(AccountUserDetails userDetails, TodoSearchForm todoSearchForm,
            Pageable pageable, Model model) {
        TodoCriteria criteria = beanMapper.map(todoSearchForm);
        criteria.setUsername(userDetails.getUsername());

        Page<Todo> page = todoService.findPage(criteria, pageable);
        model.addAttribute("page", page);
        // 期限切れの判定に使う今日の日付（Day20 追加課題）
        model.addAttribute("today", LocalDate.now());
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、検索条件なしの1ページ目で一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return showPage(userDetails, new TodoSearchForm(), PageRequest.of(0, PAGE_SIZE), model);
    }

    @PostMapping("create")
    public String create(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoCreate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        Todo todo = beanMapper.map(todoForm);
        todo.setUsername(userDetails.getUsername());
        try {
            todoService.create(todo);
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0001"));
        return "redirect:/todo/list";
    }

    @PostMapping("finish")
    public String finish(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoFinish.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        try {
            todoService.finish(form.getTodoId(), userDetails.getUsername());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0002"));
        return "redirect:/todo/list";
    }

    @PostMapping("delete")
    public String delete(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoDelete.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        todoService.delete(form.getTodoId(), userDetails.getUsername());

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0003"));
        return "redirect:/todo/list";
    }

    /** Day18：更新画面を表示する。 */
    @GetMapping("updateForm")
    public String updateForm(@AuthenticationPrincipal AccountUserDetails userDetails,
            @RequestParam("todoId") String todoId, Model model) {
        Todo todo = todoService.findOne(todoId, userDetails.getUsername());

        TodoForm todoForm = new TodoForm();
        todoForm.setTodoId(todo.getTodoId());
        todoForm.setTodoTitle(todo.getTodoTitle());
        todoForm.setTodoDescription(todo.getTodoDescription());
        todoForm.setDueDate(todo.getDueDate()); // Day20 追加課題
        todoForm.setVersion(todo.getVersion());
        model.addAttribute(todoForm);
        return "todo/updateForm";
    }

    /** Day18：ToDoを更新する。 */
    @PostMapping("update")
    public String update(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUpdate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return "todo/updateForm";
        }

        Todo todo = beanMapper.map(todoForm);
        todo.setUsername(userDetails.getUsername());
        try {
            todoService.update(todo);
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return "todo/updateForm";
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0004"));
        return "redirect:/todo/list";
    }

    /** Day18：未完了に戻す。 */
    @PostMapping("unfinish")
    public String unfinish(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUnfinish.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        try {
            todoService.unfinish(form.getTodoId(), userDetails.getUsername());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0005"));
        return "redirect:/todo/list";
    }
}
```

### `src/main/webapp/WEB-INF/views/todo/list.jsp`

```jsp
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Todo List</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>Todo List</h1>

        <%-- 処理結果のメッセージ（成功・業務エラー）を表示する --%>
        <t:messagesPanel />

        <%-- 作成フォーム（Todoチュートリアルと同じく一覧画面に置く。説明欄は Day18 で追加） --%>
        <div id="todoForm">
            <form:form action="${pageContext.request.contextPath}/todo/create" method="post" modelAttribute="todoForm">
                <table>
                    <tr>
                        <th><form:label path="todoTitle">タイトル</form:label></th>
                        <td>
                            <form:input path="todoTitle" size="40" />
                            <form:errors path="todoTitle" cssClass="text-error" element="div" />
                        </td>
                    </tr>
                    <tr>
                        <th><form:label path="todoDescription">説明</form:label></th>
                        <td>
                            <form:textarea path="todoDescription" rows="2" cols="40" />
                            <form:errors path="todoDescription" cssClass="text-error" element="div" />
                        </td>
                    </tr>
                    <%-- 期限日（Day20 追加課題）。type="date" でブラウザのカレンダーから選べる --%>
                    <tr>
                        <th><form:label path="dueDate">期限日</form:label></th>
                        <td>
                            <form:input path="dueDate" type="date" />
                            <form:errors path="dueDate" cssClass="text-error" element="div" />
                        </td>
                    </tr>
                </table>
                <form:button>Create Todo</form:button>
            </form:form>
        </div>
        <hr />

        <%-- 検索フォーム（Day19）。検索条件を URL に残すため GET で送る --%>
        <form:form action="${pageContext.request.contextPath}/todo/list" method="get"
            modelAttribute="todoSearchForm" cssClass="search">
            <form:label path="todoTitle">タイトル</form:label>
            <form:input path="todoTitle" />
            <form:label path="finished">状態</form:label>
            <form:select path="finished">
                <form:option value="">すべて</form:option>
                <form:option value="false">未完了</form:option>
                <form:option value="true">完了</form:option>
            </form:select>
            <form:label path="createdFrom">作成日（開始）</form:label>
            <form:input path="createdFrom" type="date" />
            <form:errors path="createdFrom" cssClass="error" />
            <form:label path="createdTo">作成日（終了）</form:label>
            <form:input path="createdTo" type="date" />
            <form:errors path="createdTo" cssClass="error" />
            <form:button>検索</form:button>
        </form:form>

        <div id="todoList">
            <c:choose>
                <c:when test="${empty page}">
                    <p>検索条件を確かめてください。</p>
                </c:when>
                <c:when test="${page.totalElements == 0}">
                    <p>ToDoはありません。</p>
                </c:when>
                <%-- 最後のページより後ろ（例：10件しかないのに2ページ目）を開いたとき。件数表示が「10件中 11〜10件」のように
                     逆転しないよう、件数ではなくメッセージと1ページ目へのリンクを出す --%>
                <c:when test="${page.numberOfElements == 0}">
                    <p>このページにはToDoがありません（全${f:h(page.totalElements)}件）。
                        <a href="${pageContext.request.contextPath}/todo/list?page=0&amp;size=${f:h(page.size)}&amp;${f:query(todoSearchForm)}">1ページ目に戻る</a>
                    </p>
                </c:when>
                <c:otherwise>
                    <p>${f:h(page.totalElements)}件中 ${f:h(page.number * page.size + 1)}〜${f:h(page.number * page.size + page.numberOfElements)}件</p>
                    <table class="todo-list">
                        <tr>
                            <th>タイトル</th>
                            <th>説明</th>
                            <th>期限日</th>
                            <th>作成日時</th>
                            <th>操作</th>
                        </tr>
                        <c:forEach items="${page.content}" var="todo">
                            <tr>
                                <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                                <td class="${todo.finished ? 'strike' : ''}">${f:h(todo.todoTitle)}</td>
                                <td>${f:h(todo.todoDescription)}</td>
                                <%-- spring:eval は Todo の @DateTimeFormat に従って日時を整形し、HTMLエスケープもする --%>
                                <%-- 期限日（Day20 追加課題）。期限切れ（未完了で今日より前）なら目立たせる --%>
                                <td>
                                    <spring:eval expression="todo.dueDate" />
                                    <c:if test="${todo.isOverdue(today)}"><span class="overdue">期限切れ</span></c:if>
                                </td>
                                <td><spring:eval expression="todo.createdAt" /></td>
                                <td>
                                    <a href="${pageContext.request.contextPath}/todo/updateForm?todoId=${f:u(todo.todoId)}">Edit</a>
                                    <c:choose>
                                        <c:when test="${todo.finished}">
                                            <form:form action="${pageContext.request.contextPath}/todo/unfinish" method="post"
                                                modelAttribute="todoForm" cssClass="inline">
                                                <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                                <form:button>Unfinish</form:button>
                                            </form:form>
                                        </c:when>
                                        <c:otherwise>
                                            <form:form action="${pageContext.request.contextPath}/todo/finish" method="post"
                                                modelAttribute="todoForm" cssClass="inline">
                                                <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                                <form:button>Finish</form:button>
                                            </form:form>
                                        </c:otherwise>
                                    </c:choose>
                                    <form:form action="${pageContext.request.contextPath}/todo/delete" method="post"
                                        modelAttribute="todoForm" cssClass="inline" onsubmit="return confirm('Delete this Todo?');">
                                        <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                        <form:button>Delete</form:button>
                                    </form:form>
                                </td>
                            </tr>
                        </c:forEach>
                    </table>

                    <%-- ページ切り替えのリンク（Day19）。criteriaQuery で検索条件もリンクに付ける --%>
                    <t:pagination page="${page}" outerElementClass="pagination"
                        criteriaQuery="${f:query(todoSearchForm)}" />
                </c:otherwise>
            </c:choose>
        </div>
        <p><a href="${pageContext.request.contextPath}/">Home</a></p>
    </div>
</body>
</html>
```

### `src/main/webapp/WEB-INF/views/todo/updateForm.jsp`

```jsp
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Update Todo</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>Update Todo</h1>

        <%-- 業務エラー（ほかの画面で更新済み）のメッセージ --%>
        <t:messagesPanel />

        <form:form action="${pageContext.request.contextPath}/todo/update" method="post" modelAttribute="todoForm">
            <table>
                <tr>
                    <th><form:label path="todoTitle">タイトル</form:label></th>
                    <td>
                        <form:input path="todoTitle" size="40" />
                        <form:errors path="todoTitle" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="todoDescription">説明</form:label></th>
                    <td>
                        <form:textarea path="todoDescription" rows="5" cols="40" />
                        <form:errors path="todoDescription" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <%-- 期限日（Day20 追加課題） --%>
                <tr>
                    <th><form:label path="dueDate">期限日</form:label></th>
                    <td>
                        <form:input path="dueDate" type="date" />
                        <form:errors path="dueDate" cssClass="text-error" element="div" />
                    </td>
                </tr>
            </table>
            <%-- どのToDoを更新するかと、楽観ロック用のバージョン番号を送り返す --%>
            <form:hidden path="todoId" />
            <form:hidden path="version" />
            <form:button>Update</form:button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/list">一覧に戻る</a></p>
    </div>
</body>
</html>
```

### `src/main/resources/i18n/application-messages.properties`

```properties
e.xx.fw.5001 = Resource not found.

e.xx.fw.7001 = Illegal screen flow detected!
e.xx.fw.7002 = CSRF attack detected!
e.xx.fw.7003 = Access Denied detected!
e.xx.fw.7004 = Missing CSRF detected!

e.xx.fw.8001 = Business error occurred!

e.xx.fw.9001 = System error occurred!
e.xx.fw.9002 = Data Access error!

# typemismatch
typeMismatch="{0}" is invalid.
typeMismatch.int="{0}" must be an integer.
typeMismatch.double="{0}" must be a double.
typeMismatch.float="{0}" must be a float.
typeMismatch.long="{0}" must be a long.
typeMismatch.short="{0}" must be a short.
typeMismatch.boolean="{0}" must be a boolean.
typeMismatch.java.lang.Integer="{0}" must be an integer.
typeMismatch.java.lang.Double="{0}" must be a double.
typeMismatch.java.lang.Float="{0}" must be a float.
typeMismatch.java.lang.Long="{0}" must be a long.
typeMismatch.java.lang.Short="{0}" must be a short.
typeMismatch.java.lang.Boolean="{0}" is not a boolean.
typeMismatch.java.time.LocalDateTime="{0}" is not a date.
typeMismatch.java.lang.Enum="{0}" is not a valid value.
# ---------------------------------------------------------------------------
# ToDoアプリのメッセージ（Day17。アカウントのものは発展A。コードの付け方は統一仕様の 5.6 を参照）
# ---------------------------------------------------------------------------
i.td.todo.0001 = ToDoを作成しました。
i.td.todo.0002 = ToDoを完了にしました。
i.td.todo.0003 = ToDoを削除しました。
i.td.todo.0004 = ToDoを更新しました。
i.td.todo.0005 = ToDoを未完了に戻しました。
e.td.todo.5001 = ToDoが見つかりません。（ID：{0}）
e.td.todo.8001 = 未完了のToDoは{0}件までです。どれかを完了にしてから操作してください。
e.td.todo.8002 = このToDoはすでに完了しています。
e.td.todo.8003 = このToDoはまだ完了していません。
e.td.todo.8004 = ほかの画面で先に更新されました。一覧からやり直してください。

# ---------------------------------------------------------------------------
# 入力チェックのメッセージ
# {0} には項目名が入る（下の「項目名」で定義）。{1}以降にはアノテーションの属性値が
# 属性名のアルファベット順に入る（@Size なら {1}=max、{2}=min）。
# ---------------------------------------------------------------------------
NotNull = {0}を入力してください。
NotEmpty = {0}を入力してください。
NotBlank = {0}を入力してください。
Size.todoForm.todoTitle = {0}は{2}〜{1}文字で入力してください。
Size.todoForm.todoDescription = {0}は{1}文字以内で入力してください。

# 項目名（エラーメッセージの {0} に入る）
todoTitle = タイトル
todoDescription = 説明

FutureOrPresent.todoForm.dueDate = {0}には今日以降の日付を入力してください。
typeMismatch.todoForm.dueDate = {0}は日付で入力してください。
dueDate = 期限日

e.td.todo.8005 = 終了日は開始日以降の日付を入力してください。
typeMismatch.todoSearchForm.createdFrom = 開始日を正しい日付で入力してください。
typeMismatch.todoSearchForm.createdTo = 終了日を正しい日付で入力してください。
```

### `src/test/java/com/example/todo/domain/model/TodoTest.java`

```java
package com.example.todo.domain.model;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;

import org.junit.jupiter.api.Test;

/**
 * Todo の期限切れの判定（Day20 追加課題）のテスト。データベースも Spring も使わない。
 */
class TodoTest {

    static final LocalDate TODAY = LocalDate.of(2026, 12, 2);

    @Test
    void 未完了で期限日が今日より前なら期限切れ() {
        assertTrue(todo(false, TODAY.minusDays(1)).isOverdue(TODAY));
    }

    @Test
    void 期限日が今日なら期限切れではない() {
        assertFalse(todo(false, TODAY).isOverdue(TODAY));
    }

    @Test
    void 完了済みや期限日なしなら期限切れではない() {
        assertFalse(todo(true, TODAY.minusDays(1)).isOverdue(TODAY));
        assertFalse(todo(false, null).isOverdue(TODAY));
    }

    private Todo todo(boolean finished, LocalDate dueDate) {
        Todo todo = new Todo();
        todo.setFinished(finished);
        todo.setDueDate(dueDate);
        return todo;
    }
}
```

### `src/test/java/com/example/todo/domain/repository/todo/TodoRepositoryDueDateTest.java`

```java
package com.example.todo.domain.repository.todo;

import static com.example.todo.domain.repository.TestData.account;
import static com.example.todo.domain.repository.TestData.todo;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import java.time.LocalDate;
import java.time.LocalDateTime;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;

/**
 * 期限日（Day20 追加課題）の登録・更新のテスト。
 */
@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class TodoRepositoryDueDateTest {

    static final LocalDateTime NOW = LocalDateTime.of(2026, 4, 1, 9, 0);

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    AccountRepository accountRepository;

    @BeforeEach
    void setUp() {
        account(accountRepository, "due_me");
    }

    @Test
    void 期限日なしで登録できる() {
        Todo todo = todo(todoRepository, "due_me", "期限なし", false, NOW);

        assertNull(todoRepository.findById(todo.getTodoId()).orElseThrow().getDueDate());
    }

    @Test
    void 期限日を更新して取得できる() {
        Todo todo = todo(todoRepository, "due_me", "期限あり", false, NOW);
        todo.setDueDate(LocalDate.of(2026, 12, 24));

        todoRepository.update(todo);

        assertEquals(LocalDate.of(2026, 12, 24),
                todoRepository.findById(todo.getTodoId()).orElseThrow().getDueDate());
    }
}
```

### `src/test/java/com/example/todo/app/todo/TodoDueDateControllerTest.java`

```java
package com.example.todo.app.todo;

import static com.example.todo.domain.repository.TestData.account;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.time.LocalDate;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

/**
 * 期限日（Day20 追加課題）の画面のテスト。
 */
class TodoDueDateControllerTest extends WebTestSupport {

    @Autowired
    AccountRepository accountRepository;

    Account me;

    @BeforeEach
    void setUp() {
        me = account(accountRepository, "due_web_me");
    }

    RequestPostProcessor loginAs(Account account) {
        return user(new AccountUserDetails(account));
    }

    @Test
    void 期限日を付けて作成できる() throws Exception {
        LocalDate tomorrow = LocalDate.now().plusDays(1);
        // <input type="date"> と同じ「yyyy-MM-dd」の形で送る
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限あり").param("dueDate", tomorrow.toString()))
                .andExpect(redirectedUrl("/todo/list"));

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me))).andReturn();
        Page<?> page = (Page<?>) result.getModelAndView().getModel().get("page");
        assertEquals(tomorrow, ((Todo) page.getContent().get(0)).getDueDate());
    }

    @Test
    void 過去の期限日では作成できない_B08() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限切れ").param("dueDate", LocalDate.now().minusDays(1).toString()))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "dueDate", "FutureOrPresent"));
    }

    @Test
    void 日付でない値はエラーになる() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限").param("dueDate", "あした"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "dueDate", "typeMismatch"));
    }
}
```

## 演習6: 振り返り

決まった答えはありません。書いた内容を、講師や先輩と話す材料にしてください。書くときは、次のように **具体的に** 書くと、次に何をすればよいかが見えやすくなります。

- 「Spring が分かった」ではなく、「Controller・Service・Repository に何を書くかを説明できるようになった。Service に業務ルールを書く理由は、画面が変わってもルールは変わらないから」
- 「SQL が苦手」ではなく、「JOIN は書けるが、GROUP BY と HAVING の違いがあいまい。Day8 の課題1の「3. 専用の棚を作るカテゴリ」をやり直す」
