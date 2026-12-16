---
layout: default
title: "Day 18: 検索とページ切り替え、未完了に戻す、行ロック"
---
# Day 18: 検索と<span class="nowrap-phrase">ページ切り替え、</span>未完了に戻す、行ロック

## 学習の目的と背景

ToDo が増えてくると、一覧が長くなり、目的の ToDo を探しにくくなります。今日は、一覧に **検索** と **ページ切り替え** を付けます。あわせて、完了にした ToDo を **未完了に戻す** 機能を足します。

もう1つ、Day14 から残っている問題があります。テストが全部緑になったあと、2つの接続から同時に作成すると、5件までのはずの未完了が **6件** になりました（Day14 の演習4「テストが全部通っても、5件を守れるか」）。今日は、これを **行ロック** で直し、最後に同じ操作をもう一度行って、5件で止まることを確かめます。

| 足すもの | 層 | 内容 |
|---|---|---|
| 検索 | 全部 | タイトル（部分一致）と完了状態で絞り込む |
| ページ切り替え | 全部 | 10件ずつ表示し、ページを切り替えるリンクを出す |
| 未完了に戻す（F08） | 全部 | 完了済みの ToDo を未完了に戻す |
| 行ロック | Repository・Service | 未完了の件数を数える前に、自分のアカウントの行をロックする |

**今日の業務ルール**

| No | ルール | 違反したとき |
|---|---|---|
| B01 | 未完了の ToDo はユーザーごとに5件まで。**作成のときと、未完了に戻すときの両方** で確かめる。数える前にアカウントの行をロックし、同時に処理されても破れないようにする | 業務エラー |
| B04 | 未完了の ToDo は、未完了に戻せない | 業務エラー |

**前提**

- Day17 の演習が終わっていること
- Day6〜9 の SQL（`LIKE`、`LIMIT`・`OFFSET`、`COUNT`、インデックス）、Day10 のロック
- 今日の作業用のブランチ（`day18`）を作っておくこと（前の日のプルリクエストがまだマージされていないときは、[Gitによる資産管理](../phase0/git.md)の「8.2 前の日のレビューを待っているときの始め方」の手順で作ります）

---

## 1. 検索

### 1.1 検索フォームと検索条件

| クラス | 層 | 役割 |
|---|---|---|
| `TodoSearchForm` | アプリケーション層 | 画面から送られた検索条件（タイトル、完了状態）を受け取る |
| `TodoCriteria` | ドメイン層（`domain.repository.todo`） | Repository に渡す検索条件。画面の項目に加えて、**持ち主**（ログイン中のユーザー）を持つ |

画面の Form をそのまま Repository に渡さず、ドメイン層の `TodoCriteria` に詰め替えるのは、Day15 の `TodoForm` → `Todo` と同じ理由です。ドメイン層は画面のことを知らないようにします。持ち主は、画面からは受け取らず、Controller でログイン中のユーザー名を入れます。

**検索フォームは GET で送ります。** 検索はデータを変えない操作なので、GET でよく（Day11）、検索条件が URL のクエリ文字列に残るので、ブックマークしたり、ページ切り替えのリンクに条件を付けたりできます。

### 1.2 動的 SQL

「タイトルが入力されていればタイトルで絞り込む」「完了状態が選ばれていれば完了状態で絞り込む」のように、条件によって SQL を変えることを **動的 SQL** といいます。MyBatis では、XML のタグで書きます。

| タグ | 意味 |
|---|---|
| `<if test="条件">` | 条件が正しいときだけ、中の SQL を入れる。条件には `!=`・`and` と、空文字の `''`、`null` が使える（XML なので `&&` はそのまま書けない） |
| `<where>` | 中に条件があれば `WHERE` を付ける。先頭の余分な `AND`・`OR` は取り除く |
| `<sql id="…">` と `<include refid="…" />` | SQL の一部に名前を付けて、何か所かで使い回す |

**書き方の例**：Day6 の4節「PostgreSQLの基本操作」で使った `employees`（社員）テーブルを、給与（`salary`）の範囲で絞り込みます。下限と上限は、どちらも入力しなくて構いません。

```xml
<select id="findBySalary" resultType="map">
    SELECT
        id,
        last_name,
        salary
    FROM
        employees
    <where>
        <if test="minSalary != null">
            salary &gt;= #{minSalary}
        </if>
        <if test="maxSalary != null">
            AND salary &lt;= #{maxSalary}
        </if>
    </where>
</select>
```

XML では `<` をそのまま書けないので、`&lt;` と書きます（`>` は `&gt;`）。入力によって、実行される SQL は次のように変わります。

| 下限 | 上限 | `FROM employees` の後ろ |
|---|---|---|
| なし | なし | 何も付かない（全員） |
| 50000 | なし | `WHERE salary >= ?` |
| なし | 80000 | `WHERE salary <= ?`（先頭の `AND` は取り除かれる） |
| 50000 | 80000 | `WHERE salary >= ? AND salary <= ?` |

今日の検索条件は、次の3つです。

- **持ち主**：必ず絞り込む。他人の ToDo を見せないため（B03）
- **タイトル**：入力されているとき（`null` でも空文字でもないとき）だけ、部分一致で絞り込む
- **完了状態**：選ばれているとき（`null` でないとき）だけ絞り込む

この条件は、件数を数える SQL と、1ページ分を取り出す SQL の両方で使います。`<sql>` に1つだけ書いて使い回すと、片方だけを直し忘れて、件数と一覧が食い違うことを防げます。

### 1.3 LIKE のエスケープ

部分一致は `todo_title LIKE '%牛乳%'` のように書きますが、`%` と `_` は `LIKE` の特別な文字です（`%` は「何文字でも」、`_` は「どれか1文字」）。利用者が「100%」と入力したときに、`%` をそのまま `LIKE` に入れると、「100 で始まるすべて」に一致してしまいます。

そこで、入力された値の中の `%` と `_` の前に **エスケープ文字** を付けて、「次の文字は普通の文字」と伝えます。次の2つを組み合わせます。

| 書くもの | 役割 |
|---|---|
| `QueryEscapeUtils.toContainingCondition(値)`（TERASOLUNA の部品） | 値の中の `%`・`_` の前に `~` を付け、前後に部分一致の `%` を付ける（`100%` → `%100~%%`） |
| SQL の `ESCAPE '~'`（`LIKE` の条件のすぐ後ろに書く） | エスケープ文字が `~` であることを、データベースに伝える |

SQL の中で Java の部品を呼ぶには、MyBatis の `<bind name="名前" value="式" />` を使います。式の結果に名前を付けて、そのあとの SQL で `#{名前}` として使えるようにするタグです。式の中では、`static` メソッドを `@クラスの完全修飾名@メソッド名(引数)` の形で呼びます。`QueryEscapeUtils` の完全修飾名は `org.terasoluna.gfw.common.query.QueryEscapeUtils` です。値は `#{…}` で渡すので、SQL インジェクションの心配はありません。

**書き方の例**：部署が同じで、メールアドレスが入力した文字で **始まる** 社員を探します。前方一致なので、`toContainingCondition` ではなく `toStartingWithCondition`（後ろにだけ `%` を付ける）を使います。

```xml
<select id="findByEmailPrefix" resultType="map">
    <bind name="emailPrefix"
        value="@org.terasoluna.gfw.common.query.QueryEscapeUtils@toStartingWithCondition(email)" />
    SELECT
        id,
        last_name,
        email
    FROM
        employees
    WHERE
        department = #{department}
        AND email LIKE #{emailPrefix} ESCAPE '~'
</select>
```

`email` に「sato_」と入力すると、`emailPrefix` は `sato~_%` になります。`_` は文字として扱われるので、`sato_k@example.com` は見つかり、`satomi@example.com` は見つかりません。

## 2. ページ切り替え

### 2.1 Pageable と Page

Spring Data の部品（TERASOLUNA に入っています）を使います。

| クラス | 意味 |
|---|---|
| `Pageable` | 「何ページ目（0から数える）を、何件ずつ」という指定。`getPageSize()`・`getOffset()`（何件飛ばすか） |
| `Page<T>` | 1ページ分のデータと、全体の件数などを持つ。`getContent()`（そのページのデータ）、`getTotalElements()`（全件数）、`getNumber()`（ページ番号） |
| `PageRequest` | `Pageable` の実装。`PageRequest.of(ページ番号, 件数)` で作る |
| `PageImpl` | `Page` の実装。`new PageImpl<>(1ページ分のリスト, pageable, 全件数)` で作る |

Controller の引数に `Pageable` を書くと、リクエストの `page`（ページ番号）と `size`（1ページの件数）から作って渡してくれます（ブランクプロジェクトの `SpringMvcConfig` に設定があります）。`@PageableDefault(size = 10)` で、指定がないときの件数を決めます。

### 2.2 SQL

1ページ分を取り出す SQL と、全件数を数える SQL の **2つ** を実行します。全件数は、ページ切り替えのリンクと「N件中」の表示に使います。

- 1ページ分だけを取り出すには、`LIMIT` に取り出す件数、`OFFSET` に先頭から飛ばす件数を書きます。10件ずつの2ページ目なら、10件を飛ばして10件を取り出します。
- 並び順を必ず決めます。決まっていないと、ページごとに同じ行が出たり、出ない行があったりします。今日も Day13 と同じく、作成日時の新しい順で、作成日時が同じなら ID の順です。
- Repository のメソッドの引数が2つ（検索条件と `Pageable`）あるので、`@Param("criteria")`・`@Param("pageable")` で名前を付け、XML では `#{criteria.username}`・`#{pageable.pageSize}`・`#{pageable.offset}` と書きます。

**書き方の例**：社員を、部署ごとに、給与の高い順で、1ページ分だけ取り出します。

```xml
<select id="findPage" resultType="map">
    SELECT
        id,
        department,
        salary
    FROM
        employees
    ORDER BY
        department,
        salary DESC,
        id
    LIMIT #{pageable.pageSize}
    OFFSET #{pageable.offset}
</select>
```

並べる列は、優先する順に `,` で区切ります。`DESC`（大きい順・新しい順）は、付けた列だけに効きます。最後の `id` は、部署も給与も同じ社員の順番を決めるためのものです。

### 2.3 画面：`t:pagination`

TERASOLUNA の `<t:pagination>` タグに `Page` を渡すと、ページ切り替えのリンク（« ‹ 1 2 3 › »）を作ってくれます。`criteriaQuery="${f:query(todoSearchForm)}"` を付けると、検索条件（`todoTitle=…&finished=…`）もリンクに付くので、ページを切り替えても検索条件が保たれます。

**最後のページより後ろを開いたとき**：10件しかないのに URL で `page=1`（2ページ目）を開くと、データが0件のページになります。件数を「10件中 11〜10件」のように表示すると数字が逆転するので、統一仕様の F01 のとおり、「このページにはToDoがありません」と1ページ目へのリンクを表示します。

## 3. 5件の上限を守る行ロックと、未完了に戻す

### 3.1 Day14 の6件を、5件で止める：行ロック（B01）

Day14 では、A も B も「4件」と数えてから登録したので、6件になりました。B が数えるのを、**A の登録が確定するまで待たせる** ことができれば、B は「5件」と数えて、作成をやめられます。

そこで、未完了の件数を数える **前に**、自分の `account` の行をロックします。Day10 で使った、読む行をロックする `SELECT` です（**悲観ロック**）。

{% include figure.html src="phase3/count-lock.svg" alt="未完了が4件ある。Aがaccountのdemoの行をロックし、4件と数える。Bも同じ行をロックしようとして待つ。Aが登録して確定し、5件になる。ロックが外れてBが進み、5件と数えるので、作成しない。" caption="数える前に同じ行をロックすると、あとの処理は、先の登録を数えられる" %}

- 同じユーザーの処理は、ロックで1つずつ順番に進むので、必ず相手の作成を数えたうえで判定できます。
- 別のユーザーは別の行をロックするので、お互いを待たせません。
- ロックは、トランザクション（Service のメソッド）が終わるとき（コミットかロールバック）に外れます。`@Transactional` が付いていないと、`SELECT` が終わった瞬間にロックが外れてしまい、意味がありません。

> なぜ `todo` ではなく `account` の行をロックするのか：「未完了の件数」は複数の `todo` の行にまたがる値で、まだ存在しない行（これから作る ToDo）はロックできません。「このユーザーの未完了を増やす処理は、このユーザーの `account` の行を先にロックする」と決めておくと、同じユーザーの処理を1つずつにできます。

### 3.2 未完了に戻す（F08）

完了済みの ToDo を未完了に戻すと、未完了の件数が1つ増えます。そのため、**作成と同じく B01（5件まで）を確かめる** 必要があります。件数を数える前のロックも、作成と同じように行います。また、未完了の ToDo を「未完了に戻す」ことはできません（B04）。

---

## 実践課題（演習）

> **自分で書くのは `TODO` の部分です。** 今日の狙いは、検索条件とページの SQL、未完了に戻す処理、行ロックと、それを確かめるテストです。それ以外の部分は、「貼り付け用」として完成したコードを渡します。貼り付ける前に、「どこが今日の変更で、何のためか」を読んでください。
>
> **今日は、古いメソッドを残したまま新しいメソッドを足し、使わなくなってから消します。** 一覧を取り出す `findAllByUsername`（Repository）と `findAll`（Service）は、検索とページ切り替えのメソッドに置き換わります。先に消すと、それを使っている上の層がコンパイルエラーになり、全部の層を直すまでテストを動かせません。残しておけば、演習2・3の終わりにもテストで確かめられます。消すのは、演習4の②で Controller を直したあとです。

### 演習1: 検索条件（難易度：基本）

#### 課題

検索条件を受け取る Form と、Repository に渡す検索条件のクラスを作ります。どちらも、フィールドとゲッター・セッターだけのクラスなので、貼り付けて構いません。

**① `TodoCriteria.java`（新しく作る。`com.example.todo.domain.repository.todo` パッケージ）**

Repository に渡す検索条件です。`finished` を `boolean` ではなく `Boolean` にしているのは、`null` で「指定なし」を表すためです。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoCriteria.java</summary>

```java
package com.example.todo.domain.repository.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索条件（Day18）。
 */
public class TodoCriteria implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 必須。自分のToDoだけを探すため。 */
    private String username;

    /** 部分一致。空なら条件にしない。 */
    private String todoTitle;

    /** null なら条件にしない。 */
    private Boolean finished;

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public Boolean getFinished() {
        return finished;
    }

    public void setFinished(Boolean finished) {
        this.finished = finished;
    }
}
```

</details>
</div>

**② `TodoSearchForm.java`（新しく作る。`com.example.todo.app.todo` パッケージ）**

画面から送られてくる検索条件です。検索は GET で送られ、URL の `todoTitle`・`finished` の値が入ります。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoSearchForm.java</summary>

```java
package com.example.todo.app.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索条件の入力値（Day18）。
 */
public class TodoSearchForm implements Serializable {

    private static final long serialVersionUID = 1L;

    /** タイトル（部分一致）。 */
    private String todoTitle;

    /** 完了状態。未選択なら null。 */
    private Boolean finished;

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public Boolean getFinished() {
        return finished;
    }

    public void setFinished(Boolean finished) {
        this.finished = finished;
    }
}
```

</details>
</div>

**③ `TodoMapper.java`**

`TodoSearchForm` を `TodoCriteria` に詰め替えるメソッドを、今あるメソッドの下に足します。`username` は Form にないので、詰め替えない（`ignore`）と指定します。`com.example.todo.domain.repository.todo.TodoCriteria` の import も足します。

```java
    /** 検索条件の詰め替え（Day18）。持ち主は Controller でログイン中のユーザーを入れる。 */
    @Mapping(target = "username", ignore = true)
    TodoCriteria map(TodoSearchForm form);
```

**④ 見比べる**

`TodoCriteria` と `TodoSearchForm` を見比べて、`TodoSearchForm` にないフィールドはどれか、それを画面から受け取ると何が困るかを、メモに1〜2行で書いてください。

### 演習2: Repository（難易度：応用）

#### 課題

**① `TodoRepository.java`**：次の2つを足します。Day17 の `findAllByUsername` は、まだ消しません。

```java
    /** Day18：検索条件に合うToDoを1ページ分取得する。 */
    List<Todo> findPageByCriteria(@Param("criteria") TodoCriteria criteria,
            @Param("pageable") Pageable pageable);

    /** Day18：検索条件に合うToDoの件数。 */
    long countByCriteria(@Param("criteria") TodoCriteria criteria);
```

`Pageable` は `org.springframework.data.domain.Pageable` です（`java.awt.print.Pageable` を選ばないように注意してください）。

`TodoCriteria` は同じパッケージにあるので、import は要りません。

**② `TodoRepository.xml`**：次を足して、`TODO` を埋めます。`findAllByUsername` の `<select>` は、まだ消しません。

```xml
    <!-- 検索条件。件数取得と一覧取得で同じ条件を使うので、共通にしておく（Day18） -->
    <sql id="whereByCriteria">
        <where>
            <!-- TODO: 「1.2 動的 SQL」の3つの条件を書く。タイトルの % と _ は、文字として検索できるようにする（「1.3 LIKE のエスケープ」） -->
        </where>
    </sql>

    <select id="findPageByCriteria" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        <include refid="whereByCriteria" />
        <!-- TODO: 並び順を決めて、pageable で指定された1ページ分だけを取り出す（「2.2 SQL」） -->
    </select>

    <select id="countByCriteria" resultType="_long">
        SELECT
            COUNT(*)
        FROM
            todo
        <include refid="whereByCriteria" />
    </select>
```

**③ `AccountRepository.java` と `AccountRepository.xml`**

`AccountRepository.java` に、次を足します。

```java
    /** Day18：SELECT … FOR UPDATE でアカウント行をロックする（業務ルール B01 用）。 */
    Optional<Account> findByIdForUpdate(String username);
```

`AccountRepository.xml` に、次を足して、`TODO` を埋めます。

```xml
    <select id="findByIdForUpdate" parameterType="String" resultMap="accountResultMap">
        <!-- TODO: 「3.1 Day14 の6件を、5件で止める」のとおり、username の行をロックして取り出す -->
    </select>
```

> **ロックを書き忘れても、今日のテストは失敗しません。** テストは1つの接続だけで動くので、「ほかの処理を待たせているか」は分からないからです。演習6で、2つの接続から確かめます。

**④ テスト：`TodoRepositoryTest`**

Day17 の「自分のToDoだけを新しい順に取得できる」を消して、次の2つのテストを足し、`TODO` を埋めます（雛形のままだと `fail` で失敗します）。

```java
    @Test
    void 検索条件で自分のToDoだけを絞り込める() {
        todo(todoRepository, "repo_me", "牛乳を買う", false, NOW);
        todo(todoRepository, "repo_me", "報告書を書く", true, NOW);
        todo(todoRepository, "repo_me", "100%の確認", false, NOW);
        todo(todoRepository, "repo_other", "牛乳を買う（他人）", false, NOW);

        // TODO: 持ち主だけを指定すると、自分の ToDo を全部数えられることを確かめる
        // TODO: タイトル「牛乳」で、他人の ToDo を数えないことを確かめる
        // TODO: タイトル「%」で、% を文字として検索できていることを確かめる
        // TODO: 完了状態だけで絞り込んで1ページ目を取り出し、完了済みの ToDo だけが出ることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void ページ単位で新しい順に取得できる() {
        for (int i = 1; i <= 12; i++) {
            todo(todoRepository, "repo_me", "ToDo" + i, false, NOW.plusMinutes(i));
        }

        // TODO: 10件ずつのとき、1ページ目と2ページ目の、件数と並び順が正しいことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

足す import は、次の2つです。`fail` は、2つとも書き終えたら消します。

```java
import static org.junit.jupiter.api.Assertions.fail;

import org.springframework.data.domain.PageRequest;
```

`NOW` は、テストで使う日時の定数です。クラスの中になければ、`static final LocalDateTime NOW = LocalDateTime.of(2026, 4, 1, 9, 0);` を足します。

`AccountRepositoryTest` の「登録したアカウントを取得できる」にも、`findByIdForUpdate` で取得できることの確認（`assertTrue(accountRepository.findByIdForUpdate("new_user").isPresent());`）を足します。

#### 動かし方

PostgreSQL が動いていることを確かめて、`（リポジトリ）\todo` フォルダで次を実行します。

```
mvn test -Dtest=AccountRepositoryTest,TodoRepositoryTest
```

`Tests run: 10, Failures: 0, Errors: 0`（`AccountRepositoryTest` 3・`TodoRepositoryTest` 7）になれば、今日の SQL は正しく動いています。続けて `mvn test` を実行すると、全部で `Tests run: 34, Failures: 0, Errors: 0` になります。Service から上は変えていないので、画面もまだ Day17 と同じように動きます。

> **件数が34より多いとき**：失敗がなければ、そのまま進めて構いません。Day17 の `TodoControllerTest` に、1周目の「タイトルが31文字だと作成できない」「存在しないToDoを削除しようとすると404」を残していると、その分だけ多くなります（2つとも残していれば36件）。以前の Day17 の課題文では、この2つを消すことを書いていませんでした。演習3の終わりの件数も、同じ数だけ多くなります。演習4の④でテストを貼り替えると、違いはなくなります。

### 演習3: Service（難易度：応用）

#### 課題

**① `TodoService`**：次の2つを足します。`findAll(String username)` は、まだ消しません。

```java
    /** Day18：検索条件に合うToDoを1ページ分取得する。 */
    Page<Todo> findPage(TodoCriteria criteria, Pageable pageable);

    /** Day18：B01、B03、B04。 */
    Todo unfinish(String todoId, String username);
```

**② `TodoServiceImpl`**：次のように変えて、`TODO` を埋めます。`findAll` は、まだ消しません。

行ロックに使う `AccountRepository` も、コンストラクタで受け取るようにします。`todoRepository` のフィールドとコンストラクタを、次に置き換えます（すぐ上にある上限の定数 `MAX_UNFINISHED_COUNT` は、消さずに残します）。

```java
    private final TodoRepository todoRepository;

    private final AccountRepository accountRepository;

    public TodoServiceImpl(TodoRepository todoRepository, AccountRepository accountRepository) {
        this.todoRepository = todoRepository;
        this.accountRepository = accountRepository;
    }
```

次の2つのメソッドを足します。

```java
    @Override
    @Transactional(readOnly = true)
    public Page<Todo> findPage(TodoCriteria criteria, Pageable pageable) {
        // TODO: 検索条件に合う全件数と、1ページ分の ToDo を、Page にまとめて返す。
        //       全件数が0なら、一覧の SQL は実行しない（むだな SQL を減らすため）
        return null;
    }

    @Override
    public Todo unfinish(String todoId, String username) {
        // TODO: 自分の ToDo だけを（B03）、未完了に戻して更新する。
        //       業務ルールは B04 → B01 の順に確かめる（「3.2 未完了に戻す（F08）」）
        return null;
    }
```

`checkUnfinishedCount` を、次に置き換えます。

```java
    /**
     * 業務ルール B01 のチェック。
     * 件数を数える前にアカウント行をロックして、同じアカウントの処理が同時に進まないようにする。
     */
    private void checkUnfinishedCount(String username) {
        // TODO: username のアカウント行をロックする。
        //       行が見つからないのはプログラムの誤りなので、IllegalStateException を投げる
        long unfinishedCount = todoRepository.countByUsernameAndFinished(username, false);
        if (unfinishedCount >= MAX_UNFINISHED_COUNT) {
            throw new BusinessException(
                    ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT));
        }
    }
```

①・②で新しく使う import は、次のとおりです。`PageImpl` と `AccountRepository` は、`TodoServiceImpl` だけで使います。

```java
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.Pageable;

import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoCriteria;
```

**③ `application-messages.properties`**：未完了に戻したときの成功と、B04 の業務エラーのメッセージを、Day17 で足した ToDo のメッセージの下に足します。

```properties
i.td.todo.0005 = ToDoを未完了に戻しました。
e.td.todo.8003 = このToDoはまだ完了していません。
```

**④ テスト：`TodoServiceImplTest`**

`TodoServiceImpl` が `AccountRepository` も使うようになったので、テストにもモックを足します。モックの Repository は何もしないと「見つからない」を返すので、行ロックでアカウントが見つかるように設定するメソッド `lockAccount()` も足します。次を、`todoRepository` のモックの下に貼り付けてください。

```java
    @Mock
    AccountRepository accountRepository;

    /** 件数を数える前の行ロックで、アカウントが見つかるようにする。 */
    void lockAccount() {
        Account account = new Account();
        account.setUsername(ME);
        when(accountRepository.findByIdForUpdate(ME)).thenReturn(Optional.of(account));
    }
```

`ME` は、テストで使う自分のユーザー名の定数です。クラスの中になければ、`static final String ME = "me";` を足します。

`lockAccount()` は、**行ロックまで進むテストだけ** で、最初に呼びます。作成の2つを直し、未完了に戻すテストを3つ足します。

| テスト | `lockAccount()` | 確かめること |
|---|---|---|
| `create_未完了が4件なら作成でき_アカウント行をロックしてから数える`（Day17 の `create_未完了が4件なら作成できる` を直す） | 呼ぶ | 今までの確認に加えて、件数を数える前にロックしている（下の `InOrder`） |
| `create_未完了が5件なら作成できない_B01`（Day17 から） | 呼ぶ | 今までと同じ |
| `unfinish_完了済みを未完了に戻せる`（足す） | 呼ぶ | 未完了が4件なら、未完了に戻る |
| `unfinish_未完了が5件なら戻せない_B01`（足す） | 呼ぶ | コード `e.td.todo.8001`、`update` は呼ばれない |
| `unfinish_未完了のToDoは戻せない_B04`（足す） | **呼ばない** | コード `e.td.todo.8003` |

> **B04 のテストで呼ばない理由**：未完了の ToDo は、行をロックする前にエラーになるので、`findByIdForUpdate` は呼ばれません。`when` で設定したのに一度も呼ばれないと、Mockito が `UnnecessaryStubbingException` というエラーにします（Day14）。取得・更新・完了・削除のテストも、ロックしないので呼びません。

**作成の2つ**：Day17 の `create_…` の2つのテストを消して、次の2つに置き換えます。今日の変更は、`lockAccount()` を呼ぶことと、1つ目のテストの最後で **呼ばれた順番** を確かめることです。1つ目の `TODO` を埋めてください。

```java
    @Test
    void create_未完了が4件なら作成でき_アカウント行をロックしてから数える() {
        lockAccount();
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(4L);
        Todo todo = new Todo();
        todo.setUsername(ME);
        todo.setTodoTitle("新しいToDo");

        Todo created = todoService.create(todo);

        assertNotNull(created.getTodoId());
        assertNotNull(created.getCreatedAt());
        assertFalse(created.isFinished());
        assertEquals(1, created.getVersion());
        assertEquals(ME, created.getUsername());
        // TODO: 行ロック → 件数を数える → 登録 の順番で呼ばれたことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void create_未完了が5件なら作成できない_B01() {
        lockAccount();
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(5L);
        Todo todo = new Todo();
        todo.setUsername(ME);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.create(todo));

        assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).create(any());
    }
```

呼ばれた順番は、Mockito の `InOrder` で確かめます。`InOrder order = inOrder(モック1, モック2);` で作り、`order.verify(モック).メソッド(引数);` を、呼ばれるはずの順番に書きます。順番が違うと、テストは失敗します。

**未完了に戻す3つ**：次の3つを足して、`TODO` を埋めます。

```java
    @Test
    void unfinish_完了済みを未完了に戻せる() {
        // TODO: 完了済みの ToDo があり、未完了が4件のとき、未完了に戻せることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void unfinish_未完了が5件なら戻せない_B01() {
        // TODO: 完了済みの ToDo があり、未完了が5件のとき、業務エラーになり、更新されないことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void unfinish_未完了のToDoは戻せない_B04() {
        // TODO: 未完了の ToDo を戻そうとすると、業務エラーになることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

足す import は、次のとおりです。Day17 までに書いてあるものは、足さなくて構いません。`fail` は、全部書き終えたら消します。

```java
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.fail;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.inOrder;
import static org.mockito.Mockito.never;

import org.mockito.InOrder;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;
```

#### 動かし方

`（リポジトリ）\todo` フォルダで次を実行し、`Tests run: 12, Failures: 0, Errors: 0` になれば成功です。PostgreSQL は使いません。

```
mvn test -Dtest=TodoServiceImplTest
```

`create_未完了が5件なら作成できない_B01` が `UnnecessaryStubbingException` で失敗するときは、`checkUnfinishedCount` で行をロックしていません。`lockAccount()` で設定した `findByIdForUpdate` が、一度も呼ばれていないためです。

続けて `mvn test` を実行すると、全部で `Tests run: 37, Failures: 0, Errors: 0` になります（演習2の終わりに34件より多かった人は、その分だけ多くなります）。

### 演習4: Controller と画面（難易度：応用）

#### 課題

**① `TodoForm.java`**：未完了に戻すときは `todoId` だけを確かめるので、入力チェックのグループ `TodoUnfinish` を足します。`TodoUpdate` の下に、次を足してください。

```java
    /** 未完了に戻すときだけチェックするグループ（Day18）。 */
    public static interface TodoUnfinish {
    }
```

`todoId` の `@NotEmpty` に、`TodoUnfinish.class` を加えます。

```java
    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class, TodoUnfinish.class })
    private String todoId;
```

**② `TodoController.java`**：`list` と `showListAgain` を次に置き換え、ほかのメソッドは足して、`TODO` を埋めます。

- 一覧は、検索フォーム（`TodoSearchForm`）とページの指定（`Pageable`）を受け取り、1ページ分を `page` という名前で画面に渡します。
- エラーで一覧を表示し直すとき（`showListAgain`）は、検索条件なしの1ページ目を表示します。

```java
    /** 一覧の1ページの件数。 */
    private static final int PAGE_SIZE = 10;

    @ModelAttribute
    public TodoSearchForm setUpSearchForm() {
        return new TodoSearchForm();
    }

    @GetMapping("list")
    public String list(@AuthenticationPrincipal AccountUserDetails userDetails,
            TodoSearchForm todoSearchForm, @PageableDefault(size = PAGE_SIZE) Pageable pageable,
            Model model) {
        TodoCriteria criteria = beanMapper.map(todoSearchForm);
        // TODO: ログイン中のユーザーの ToDo だけを探すようにする

        Page<Todo> page = todoService.findPage(criteria, pageable);
        model.addAttribute("page", page);
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、検索条件なしの1ページ目で一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return list(userDetails, new TodoSearchForm(), PageRequest.of(0, PAGE_SIZE), model);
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
            // TODO: ログイン中のユーザーの ToDo として、未完了に戻す
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0005"));
        return "redirect:/todo/list";
    }
```

新しく使う import は、次のとおりです。

```java
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;

import com.example.todo.app.todo.TodoForm.TodoUnfinish;
import com.example.todo.domain.repository.todo.TodoCriteria;
```

**ここで、古いメソッドを消します。** Controller が `findPage` を使うようになったので、次のメソッドは、もう要りません。使っている側の、上の層から順に消します。

1. `TodoService.java` と `TodoServiceImpl.java` の `findAll(String username)`（片方だけを消した間は赤い印が出るので、続けて消す）
2. `TodoRepository.java` の `findAllByUsername` と、`TodoRepository.xml` の `<select id="findAllByUsername" …>`

消したあとに赤い印が出たら、古いメソッドをまだ使っているところが残っています。そこを新しいメソッドに変えます。使わなくなった `java.util.List` などの import も消します。`mvn test` は、④でテストを直してから実行します（今の `TodoControllerTest` は、Model の `todos` を見ているので失敗します）。

**③ `todo/list.jsp`**：ファイルの中身を全部、次に置き換えます。画面の部品は今日の狙いではないので、完成したコードを渡します。Day17 で自分の書いた形と違っていても、`TodoForm` と `Todo` の項目名が同じなら、そのまま動きます。

| 今日の変更 | 何のためか |
|---|---|
| 検索フォーム（`<form:form … method="get">`） | 検索条件を URL に残すため、GET で送る。「状態」の「すべて」は値が空なので、`finished` が `null` になり、絞り込まない |
| `todos` の代わりに `page` を使う（`page.totalElements`・`page.content`） | 1ページ分だけを表示し、全件数も出すため |
| `page.numberOfElements == 0` のときの表示 | 最後のページより後ろを開いたときに、「10件中 11〜10件」のような逆転した表示を出さないため（「2.3 画面：`t:pagination`」） |
| `<t:pagination … criteriaQuery="…" />` | ページを切り替えても、検索条件が消えないようにするため |
| 「Finish」と「Unfinish」の切り替え（`<c:choose>`） | 完了済みの ToDo を、未完了に戻せるようにするため |

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：list.jsp</summary>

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

        <%-- 作成フォーム（Todoチュートリアルと同じく一覧画面に置く。説明欄は Day17 で追加） --%>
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
                </table>
                <form:button>Create Todo</form:button>
            </form:form>
        </div>
        <hr />

        <%-- 検索フォーム（Day18）。検索条件を URL に残すため GET で送る --%>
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
            <form:button>検索</form:button>
        </form:form>

        <div id="todoList">
            <c:choose>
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
                            <th>作成日時</th>
                            <th>操作</th>
                        </tr>
                        <c:forEach items="${page.content}" var="todo">
                            <tr>
                                <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                                <td class="${todo.finished ? 'strike' : ''}">${f:h(todo.todoTitle)}</td>
                                <td>${f:h(todo.todoDescription)}</td>
                                <%-- spring:eval は Todo の @DateTimeFormat に従って日時を整形し、HTMLエスケープもする --%>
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

                    <%-- ページ切り替えのリンク（Day18）。criteriaQuery で検索条件もリンクに付ける --%>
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

</details>
</div>

**④ テスト：`TodoControllerTest`**：ファイルの中身を全部、次に置き換えます。Controller の動きを画面の外から確かめるテストで、今日の変更は次の3つです。

| テスト | 今日の変更 |
|---|---|
| `作成すると一覧に表示される` | Model の `todos` の代わりに `page` を取り出し、全件数と中身を確かめる。持ち主を入れ忘れると、一覧が0件になって失敗する |
| `完了と未完了に戻すができる`（Day17 の `完了にできる` から） | 完了にしたあと、`/todo/unfinish` で未完了に戻せることも確かめる |
| `一覧には自分のToDoだけが表示される_B03`（消す） | 演習2の Repository のテストで、自分の ToDo だけを取り出せることを確かめたため |

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoControllerTest.java</summary>

```java
package com.example.todo.app.todo;

import static com.example.todo.domain.repository.TestData.account;
import static com.example.todo.domain.repository.TestData.todo;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.flash;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.time.LocalDateTime;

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
import com.example.todo.domain.repository.todo.TodoRepository;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

class TodoControllerTest extends WebTestSupport {

    @Autowired
    AccountRepository accountRepository;

    @Autowired
    TodoRepository todoRepository;

    Account me;

    @BeforeEach
    void setUp() {
        me = account(accountRepository, "web_me");
        account(accountRepository, "web_other");
    }

    /** 指定したアカウントでログインしている状態にする。 */
    RequestPostProcessor loginAs(Account account) {
        return user(new AccountUserDetails(account));
    }

    @Test
    void 作成すると一覧に表示される() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "牛乳を買う").param("todoDescription", "2本"))
                .andExpect(redirectedUrl("/todo/list"))
                .andExpect(flash().attributeExists("resultMessages"));

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me)))
                .andExpect(status().isOk())
                .andExpect(view().name("todo/list"))
                .andReturn();
        Page<?> page = (Page<?>) result.getModelAndView().getModel().get("page");
        assertEquals(1, page.getTotalElements());
        Todo todo = (Todo) page.getContent().get(0);
        assertEquals("牛乳を買う", todo.getTodoTitle());
        assertEquals("web_me", todo.getUsername());
    }

    @Test
    void タイトルが空なら作成できない() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf()))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "todoTitle", "NotNull"));
    }

    @Test
    void 未完了が5件あると作成できない_B01() throws Exception {
        for (int i = 0; i < 5; i++) {
            todo(todoRepository, "web_me", "ToDo" + i, false, LocalDateTime.now());
        }
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf()).param("todoTitle", "6件目"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 更新できる_古いバージョンでは更新できない_B05() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "変更前", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", todo.getTodoId()))
                .andExpect(view().name("todo/updateForm"));

        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", todo.getTodoId()).param("todoTitle", "変更後").param("version", "1"))
                .andExpect(redirectedUrl("/todo/list"));
        assertEquals("変更後", todoRepository.findById(todo.getTodoId()).orElseThrow().getTodoTitle());

        // 同じ画面（version=1）からもう一度送ると、楽観ロックでエラーになる
        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", todo.getTodoId()).param("todoTitle", "古い画面から").param("version", "1"))
                .andExpect(view().name("todo/updateForm"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 完了と未完了に戻すができる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/finish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());

        mockMvc.perform(post("/todo/unfinish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());
    }

    @Test
    void 削除できる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/delete").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
    }

    @Test
    void 他人のToDoは表示も削除もできない_B03() throws Exception {
        Todo others = todo(todoRepository, "web_other", "他人のToDo", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", others.getTodoId()))
                .andExpect(status().isNotFound());
        mockMvc.perform(post("/todo/delete").with(loginAs(me)).with(csrf()).param("todoId", others.getTodoId()))
                .andExpect(status().isNotFound());
        assertTrue(todoRepository.findById(others.getTodoId()).isPresent());
    }

    @Test
    void CSRFトークンがないPOSTは受け付けない() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).param("todoTitle", "ToDo"))
                .andExpect(status().isForbidden());
    }
}
```

</details>
</div>

#### 動かし方

`（リポジトリ）\todo` フォルダで `mvn test` を実行し、`Tests run: 36, Failures: 0, Errors: 0` になれば成功です（`AccountRepositoryTest` 3・`TodoRepositoryTest` 7・`TodoServiceImplTest` 12・`TodoControllerTest` 8・`LoginTest` 5・`AccountControllerTest` 1）。演習3の終わりより少ないのは、④で `TodoControllerTest` を貼り替えて、「一覧には自分の…」のテストがなくなったからです。演習2・3の終わりに件数が多かった人も、ここで36件にそろいます。

> **貼り付けたテストが失敗したとき**：`TodoControllerTest` は完成したテストなので、見直すのは自分で書いた方です。「作成すると一覧に表示される」なら `TodoController.java` の `list`、「完了と未完了に戻すができる」なら `unfinish` を、先に見直します。一覧の画面の崩れや、ボタンの動きは、このテストでは分かりません。演習5でブラウザから確かめます。

### 演習5: ブラウザで動かす（難易度：基本）

#### 課題

1. 「買い物1」〜「買い物12」のように、**共通の語（「買い物」）を含むタイトル** の ToDo を12件作り（未完了は5件までなので、作っては完了にする）、一覧が10件ずつ表示され、ページ切り替えのリンクで2ページ目に進めることを確かめる。
2. タイトルに「買い物」と入れて検索し、12件が見つかることを確かめる。検索条件を付けたまま2ページ目に進めることを確かめる（URL に `todoTitle=…` が付いていて、2ページ目も「買い物」の ToDo だけが表示される）。検索結果が10件以下だと2ページ目のリンクが出ないので、共通の語で12件作っておくことが大切です。
3. タイトルに「%」を含む ToDo を作り、「%」で検索して、その ToDo だけが表示されることを確かめる。
4. URL を直接書き換えて `page=99` を開き、「このページにはToDoがありません」と1ページ目に戻るリンクが出ることを確かめる。
5. 完了済みの ToDo を「Unfinish」で未完了に戻せること、未完了が5件あるときは戻せないことを確かめる。

### 演習6: Day14 の6件が、5件で止まるか確かめる（難易度：応用）

#### 始める前に

1. Day14 の演習4と同じように、コマンドプロンプト（Mac はターミナル）を2つ開き、どちらも `psql -h localhost -U todo -d todo` でつなぎます（パスワードは `todo`）。この2つを A・B と呼びます。A5:SQL Mk-2 はトランザクションをメニューから操作する作りなので、ここでは使いません。
2. A で次の SQL を実行します。この演習を前に途中でやめていたときに、残っている練習用の ToDo を消すためです。初めてなら `DELETE 0` と出ます。

   ```sql
   DELETE FROM todo WHERE todo_id = 'race-a';
   ```

3. ブラウザで `demo` としてログインし、ToDo を **未完了4件・完了済み1件以上** にします。A で次の SQL を実行し、`finished` が `f`（未完了）の行が 4 になっていることを確かめます。

   ```sql
   SELECT finished, COUNT(*) FROM todo WHERE username = 'demo' GROUP BY finished;
   ```

#### 1. Day14 と同じ操作に、ロックを足す

Day14 の演習4の SQL に、`account` の行をロックする1行を足しました。今日はアプリでも続けて確かめるので、練習用の `todo_race` ではなく、アプリが使う `todo` で行います。`todo` に持ち主（`username`）が付いたので、`demo` の ToDo だけを数えます。

次の表をメモに写し、動かす前に「予想」を書いてください。

| 見るところ | Day14（ロックなし） | 今日の予想 | 今日の実際 |
|---|---|---|---|
| B が数えた件数 | 4 | | |
| 最後の未完了の件数 | 6 | | |

①から順に、A と B で交互に実行します。

**① A**：demo の行をロックしてから、未完了を数える

```sql
BEGIN;
SELECT username FROM account WHERE username = 'demo' FOR UPDATE;
SELECT COUNT(*) FROM todo WHERE username = 'demo' AND finished = false;
```

**② B**：同じように、demo の行をロックする → 結果が返ってこない。そのまま③へ進む

```sql
BEGIN;
SELECT username FROM account WHERE username = 'demo' FOR UPDATE;
```

**③ A**：4件なので、登録して確定する。B の画面も見ておく

```sql
INSERT INTO todo (todo_id, username, todo_title, finished, created_at) VALUES ('race-a', 'demo', 'ToDo A', false, now());
COMMIT;
```

**④ B**：未完了を数える

```sql
SELECT COUNT(*) FROM todo WHERE username = 'demo' AND finished = false;
```

⑤ B は、出た件数を見て、作成してよいかを判断します。5件以上なら、アプリでは業務エラーになるところなので、`ROLLBACK;` を実行します。4件以下だったら、途中の手順が違っています。A も B も `ROLLBACK;` を実行してから、「始める前に」の2からやり直します。

⑥ A で、最後の未完了の件数を数えて、表を埋めます。そのあと、次の確認のために、A が作成した ToDo を消して4件に戻します。

```sql
SELECT COUNT(*) FROM todo WHERE username = 'demo' AND finished = false;
DELETE FROM todo WHERE todo_id = 'race-a';
```

#### 2. アプリで、「作成」と「作成」を同時に行う

今度は、今日直したアプリで確かめます。2つのボタンを人の手で同時に押すのは難しいので、`psql` で `demo` の行を先にロックして、2つとも待たせてから、一度に進めます。

1. ブラウザのタブを2つ開き、どちらも `demo` の一覧を表示して、作成するタイトルを入力しておきます。
2. **どうなるかを、先に予想して書きます。** 2つの作成はそれぞれどうなるか、終わったあとの未完了は何件か。
3. A で、`demo` の行をロックします。

   ```sql
   BEGIN;
   SELECT username FROM account WHERE username = 'demo' FOR UPDATE;
   ```

4. 2つのタブで、作成のボタンを押します。どちらも、読み込み中のまま待つことを確かめます。

   > **待っただけでは、ロックが正しく書けているとは言えません。** `FOR UPDATE` を書き忘れていても、2つのタブは同じように待つことがあります。`todo` に登録するとき、PostgreSQL は、外部キーの相手である `account` の行も確かめようとして、A のロックが外れるのを待つからです。待ったことだけで安心せず、手順6の **件数** まで確かめます。

5. A で `COMMIT;` を実行し、2つのタブに出たメッセージを書きます。
6. 「始める前に」の3の SQL をもう一度実行し、未完了の件数を確かめます。**5件なら、期待どおりです。** 念のため、下の表の2つが書けていることも、コードを開いて確かめておきます（`@Transactional` がなくても、2つの作成のタイミングがたまたまずれると、5件で止まることがあります）。

**6件になったとき**は、アプリのロックが効いていません。次の2つを、上から順に見直してください。どちらも、書き忘れていても `mvn test` は全部成功するので、この演習で確かめます。

| 見直すところ | 書き忘れていると |
|---|---|
| `AccountRepository.xml` の `findByIdForUpdate` の SQL に、`FOR UPDATE` があるか（演習2） | 行を読むだけで、ロックしない。2つの作成が、どちらも4件と数える |
| `TodoServiceImpl` のクラスに、`@Transactional` が付いているか（Day14） | SQL が1つずつ別のトランザクションになる。ロックしても、その SQL が終わったところで外れてしまい、数えて登録するまで続かない |

直したら、アプリに反映します。未完了の ToDo を完了にして4件に戻し、手順1からやり直してください。

#### 3. アプリで、「作成」と「未完了に戻す」を同時に行う

未完了の件数が増える操作は、作成だけではありません。「未完了に戻す」でも、同じルールが守られることを確かめます。

1. 未完了の ToDo を1件完了にして、**未完了4件** に戻します。
2. ブラウザの2つのタブで、一覧を開き直します。片方は、作成するタイトルを入力しておきます。もう片方は、完了済みの ToDo の「Unfinish」ボタンが見えるようにしておきます。
3. 「2. アプリで、「作成」と「作成」を同時に行う」の手順3〜6と同じように進めます。手順4では、片方のタブで作成のボタンを、もう片方のタブで「Unfinish」を押します。ここでは、**「Unfinish」を押したタブも待つこと** と、**最後の件数が5件になること** の両方を確かめます。「Unfinish」だけがすぐに終わったら、未完了に戻す処理が `account` の行をロックしていません。`TodoServiceImpl` の `unfinish` が `checkUnfinishedCount` を呼んでいるかと、上の表の2つを見直します。

#### 説明する

1. Day14 では6件になり、今日は5件で止まりました。B が数えた件数が変わったのは、なぜですか。
2. もし `TodoServiceImpl` の `unfinish` が、行をロックせずに件数を数えていたら、どんな順番で進んだときに6件になりますか。

**時間があれば**：ロックされている間でも、待たされない操作があるかを確かめます。

1. A で、もう一度 `demo` の行をロックします。3 が終わるまで、A では `COMMIT;` も `ROLLBACK;` も実行しません。

   ```sql
   BEGIN;
   SELECT username FROM account WHERE username = 'demo' FOR UPDATE;
   ```

2. B で、`FOR UPDATE` を付けずに同じ行を読みます。待たされるでしょうか。

   ```sql
   SELECT username FROM account WHERE username = 'demo';
   ```

3. B で、別のユーザーの行をロックします（`hanako` は、Day17 で作ったユーザーです）。待たされるでしょうか。

   ```sql
   SELECT username FROM account WHERE username = 'hanako' FOR UPDATE;
   ```

4. A で `ROLLBACK;` を実行します。

---

## 解説と補足

### 今日変えたところ（層ごと）

| 層 | ファイル | 変更 |
|---|---|---|
| Repository | `TodoCriteria`、`TodoRepository`（XML）、`AccountRepository`（XML） | 動的 SQL、ページ単位の取得と件数、行ロック |
| Service | `TodoService`、`TodoServiceImpl` | `findPage`、`unfinish`（B01・B04）、B01 の前の行ロック |
| アプリケーション層 | `TodoSearchForm`、`TodoForm`、`TodoMapper`、`TodoController` | 検索フォーム、`Pageable`、未完了に戻す |
| 画面 | `todo/list.jsp` | 検索フォーム、件数表示、`t:pagination`、Unfinish ボタン |
| メッセージ | `application-messages.properties` | `i.td.todo.0005`、`e.td.todo.8003` |

### インデックス

統一仕様の `todo` テーブルには、`(username, finished)` のインデックスがあります（Day17 の `migration-day17.sql` で作りました）。今日の一覧の検索と、B01 の件数の数え方は、どちらも `WHERE username = ? AND finished = ?` の形です。ToDo が何万件にもなったときに、自分の ToDo だけを素早く探せるようにしています（Day9）。
