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

```xml
<sql id="whereByCriteria">
    <where>
        username = #{criteria.username}
        <if test="criteria.todoTitle != null and criteria.todoTitle != ''">
            AND todo_title LIKE #{todoTitleContaining} ESCAPE '~'
        </if>
        <if test="criteria.finished != null">
            AND finished = #{criteria.finished}
        </if>
    </where>
</sql>
```

| タグ | 意味 |
|---|---|
| `<if test="条件">` | 条件が正しいときだけ、中の SQL を入れる |
| `<where>` | 中に条件があれば `WHERE` を付ける。先頭の余分な `AND`・`OR` は取り除く |
| `<sql id="…">` と `<include refid="…" />` | SQL の一部に名前を付けて、何か所かで使い回す。件数を数える SQL と、1ページ分を取り出す SQL で、**同じ条件** を使うために使う |

### 1.3 LIKE のエスケープ

部分一致は `todo_title LIKE '%牛乳%'` のように書きますが、`%` と `_` は `LIKE` の特別な文字です（`%` は「何文字でも」、`_` は「どれか1文字」）。利用者が「100%」と入力したときに、`%` をそのまま `LIKE` に入れると、「100 で始まるすべて」に一致してしまいます。

TERASOLUNA の `QueryEscapeUtils.toContainingCondition(値)` は、値の中の `%`・`_` の前にエスケープ文字 `~` を付け、前後に `%` を付けてくれます（`100%` → `%100~%%`）。SQL には `ESCAPE '~'` を付けて、「`~` の次の文字は普通の文字」と指定します。

```xml
<bind name="todoTitleContaining"
    value="@org.terasoluna.gfw.common.query.QueryEscapeUtils@toContainingCondition(criteria.todoTitle)" />
AND todo_title LIKE #{todoTitleContaining} ESCAPE '~'
```

`<bind>` は、式の結果に名前を付けて、SQL の中で `#{名前}` として使えるようにするタグです。値は `#{…}` で渡すので、SQL インジェクションの心配はありません。

## 2. ページ切り替え

### 2.1 Pageable と Page

Spring Data の部品（TERASOLUNA に入っています）を使います。

| クラス | 意味 |
|---|---|
| `Pageable` | 「何ページ目（0から数える）を、何件ずつ」という指定。`getPageSize()`・`getOffset()`（何件飛ばすか） |
| `Page<T>` | 1ページ分のデータと、全体の件数などを持つ。`getContent()`（そのページのデータ）、`getTotalElements()`（全件数）、`getNumber()`（ページ番号） |
| `PageImpl` | `Page` の実装。`new PageImpl<>(1ページ分のリスト, pageable, 全件数)` で作る |

Controller の引数に `Pageable` を書くと、リクエストの `page`（ページ番号）と `size`（1ページの件数）から作って渡してくれます（ブランクプロジェクトの `SpringMvcConfig` に設定があります）。`@PageableDefault(size = 10)` で、指定がないときの件数を決めます。

### 2.2 SQL

1ページ分を取り出す SQL と、全件数を数える SQL の **2つ** を実行します。

```sql
-- 1ページ分（例：2ページ目 = 10件飛ばして10件）
SELECT … FROM todo WHERE … ORDER BY created_at DESC, todo_id LIMIT 10 OFFSET 10;
-- 全件数（ページ切り替えのリンクと「N件中」の表示に使う）
SELECT COUNT(*) FROM todo WHERE …;
```

- `ORDER BY` を必ず付けます。並び順が決まっていないと、ページごとに同じ行が出たり、出ない行があったりします。`created_at` が同じ行のために、2番目の条件に `todo_id` を入れます（Day13 と同じ理由）。
- Repository のメソッドの引数が2つ（検索条件と `Pageable`）あるので、`@Param("criteria")`・`@Param("pageable")` で名前を付け、XML では `#{criteria.username}`・`#{pageable.pageSize}`・`#{pageable.offset}` と書きます。

### 2.3 画面：`t:pagination`

TERASOLUNA の `<t:pagination>` タグに `Page` を渡すと、ページ切り替えのリンク（« ‹ 1 2 3 › »）を作ってくれます。`criteriaQuery="${f:query(todoSearchForm)}"` を付けると、検索条件（`todoTitle=…&finished=…`）もリンクに付くので、ページを切り替えても検索条件が保たれます。

**最後のページより後ろを開いたとき**：10件しかないのに URL で `page=1`（2ページ目）を開くと、データが0件のページになります。件数を「10件中 11〜10件」のように表示すると数字が逆転するので、統一仕様の F01 のとおり、「このページにはToDoがありません」と1ページ目へのリンクを表示します。

## 3. 5件の上限を守る行ロックと、未完了に戻す

### 3.1 Day14 の6件を、5件で止める：行ロック（B01）

Day14 では、A も B も「4件」と数えてから登録したので、6件になりました。B が数えるのを、**A の登録が確定するまで待たせる** ことができれば、B は「5件」と数えて、作成をやめられます。

そこで、未完了の件数を数える **前に**、自分の `account` の行を `SELECT … FOR UPDATE` でロックします（**悲観ロック**、Day10）。

```xml
<select id="findByIdForUpdate" parameterType="String" resultMap="accountResultMap">
    SELECT username, password, first_name, last_name
    FROM account
    WHERE username = #{username}
    FOR UPDATE
</select>
```

{% include figure.html src="phase3/count-lock.svg" alt="未完了が4件ある。Aがaccountのdemoの行をロックし、4件と数える。Bも同じ行をロックしようとして待つ。Aが登録して確定し、5件になる。ロックが外れてBが進み、5件と数えるので、作成しない。" caption="数える前に同じ行をロックすると、あとの処理は、先の登録を数えられる" %}

- 同じユーザーの処理は、ロックで1つずつ順番に進むので、必ず相手の作成を数えたうえで判定できます。
- 別のユーザーは別の行をロックするので、お互いを待たせません。
- ロックは、トランザクション（Service のメソッド）が終わるとき（コミットかロールバック）に外れます。`@Transactional` が付いていないと、`SELECT` が終わった瞬間にロックが外れてしまい、意味がありません。

> なぜ `todo` ではなく `account` の行をロックするのか：「未完了の件数」は複数の `todo` の行にまたがる値で、まだ存在しない行（これから作る ToDo）はロックできません。「このユーザーの未完了を増やす処理は、このユーザーの `account` の行を先にロックする」と決めておくと、同じユーザーの処理を1つずつにできます。

### 3.2 未完了に戻す（F08）

完了済みの ToDo を未完了に戻すと、未完了の件数が1つ増えます。そのため、**作成と同じく B01（5件まで）を確かめる** 必要があります。件数を数える前のロックも、作成と同じように行います。また、未完了の ToDo を「未完了に戻す」ことはできません（B04）。

---

## 実践課題（演習）

> **今日は、古いメソッドを残したまま新しいメソッドを足し、使わなくなってから消します。** 一覧を取り出す `findAllByUsername`（Repository）と `findAll`（Service）は、検索とページ切り替えのメソッドに置き換わります。先に消すと、それを使っている上の層がコンパイルエラーになり、全部の層を直すまでテストを動かせません。残しておけば、演習2・3の終わりにもテストで確かめられます。消すのは、演習4の②で Controller を直したあとです。

### 演習1: 検索条件（難易度：基本）

#### 課題

次の2つのクラスを作ってください。どちらも、フィールドとゲッター・セッターだけのクラスです。

**`com.example.todo.domain.repository.todo.TodoCriteria`**

```java
package com.example.todo.domain.repository.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索条件（Day18）。
 */
public class TodoCriteria implements Serializable {

    private static final long serialVersionUID = 1L;

    // TODO: 次の3つのフィールドと、ゲッター・セッターを作る
    //   username  （String）必須。自分のToDoだけを探すため
    //   todoTitle （String）部分一致。空なら条件にしない
    //   finished  （Boolean）null なら条件にしない（boolean ではなく Boolean にするのは、null＝「指定なし」を表すため）
}
```

**`com.example.todo.app.todo.TodoSearchForm`**

```java
package com.example.todo.app.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索フォーム（Day18）。GET で送られてくる。
 */
public class TodoSearchForm implements Serializable {

    private static final long serialVersionUID = 1L;

    // TODO: todoTitle（String、タイトルの部分一致）と finished（Boolean、未選択なら null）のフィールドと、
    //       ゲッター・セッターを作る（持ち主は画面から受け取らないので、ここには作らない）
}
```

**`TodoMapper.java`** に、`TodoSearchForm` を `TodoCriteria` に詰め替えるメソッドを足します。

```java
    /** 検索条件の詰め替え（Day18）。持ち主は Controller でログイン中のユーザーを入れる。 */
    // TODO: TodoCriteria にあって TodoSearchForm にない username は、詰め替えない（ignore）と指定する
    TodoCriteria map(TodoSearchForm form);
```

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

**② `TodoRepository.xml`**：次を足します。`findAllByUsername` の `<select>` は、まだ消しません。

```xml
    <!-- 検索条件。件数取得と一覧取得で同じ条件を使うので、共通にしておく（Day18） -->
    <sql id="whereByCriteria">
        <where>
            username = #{criteria.username}
            <!-- TODO: タイトルが null でも空文字でもなければ、QueryEscapeUtils.toContainingCondition でエスケープした値で
                       部分一致の条件を足す（「1.3 LIKE のエスケープ」） -->
            <!-- TODO: 完了状態が null でなければ、完了状態の条件を足す -->
        </where>
    </sql>

    <select id="findPageByCriteria" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        <include refid="whereByCriteria" />
        <!-- TODO: 新しい順（同じ作成日時なら todo_id 順）に並べ、pageable の件数（pageSize）だけ、
                   pageable の offset 件を飛ばして取り出す -->
    </select>

    <select id="countByCriteria" resultType="_long">
        <!-- TODO: whereByCriteria の条件に合う件数を数える -->
    </select>
```

**③ `AccountRepository.java` と XML**：`findByIdForUpdate(String username)`（`Optional<Account>` を返す）を足し、XML に「3.1 Day14 の6件を、5件で止める：行ロック（B01）」の SQL を書きます。

**④ テスト：`TodoRepositoryTest`**

Day17 の「自分のToDoだけを新しい順に取得できる」を消して、次の2つのテストを足します（雛形のままだと `fail` で失敗します）。足す import は、`org.springframework.data.domain.PageRequest` と、`static org.junit.jupiter.api.Assertions.fail` です。

```java
    @Test
    void 検索条件で自分のToDoだけを絞り込める() {
        todo(todoRepository, "repo_me", "牛乳を買う", false, NOW);
        todo(todoRepository, "repo_me", "報告書を書く", true, NOW);
        todo(todoRepository, "repo_me", "100%の確認", false, NOW);
        todo(todoRepository, "repo_other", "牛乳を買う（他人）", false, NOW);

        TodoCriteria criteria = new TodoCriteria();
        criteria.setUsername("repo_me");
        assertEquals(3, todoRepository.countByCriteria(criteria));

        // TODO: タイトルを「牛乳」にすると 1件（他人の「牛乳を買う（他人）」は数えない）
        // TODO: タイトルを「%」にすると 1件（% を文字として検索できている。エスケープしていなければ3件になる）
        // TODO: タイトルを null、完了状態を true にして findPageByCriteria で1ページ目（PageRequest.of(0, 10)）を取り出すと、
        //       「報告書を書く」の1件だけ
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void ページ単位で新しい順に取得できる() {
        for (int i = 1; i <= 12; i++) {
            todo(todoRepository, "repo_me", "ToDo" + i, false, NOW.plusMinutes(i));
        }
        TodoCriteria criteria = new TodoCriteria();
        criteria.setUsername("repo_me");

        // TODO: 1ページ目（10件ずつ）は10件で、先頭が「ToDo12」（いちばん新しい）
        // TODO: 2ページ目は2件で、2件目（最後）が「ToDo1」（いちばん古い）
        fail("未実装：テストを書いたら、この行を消す");
    }
```

`AccountRepositoryTest` の「登録したアカウントを取得できる」にも、`findByIdForUpdate` で取得できることの確認（`assertTrue(accountRepository.findByIdForUpdate("new_user").isPresent());`）を足します。

#### 動かし方

PostgreSQL が動いていることを確かめて、`（リポジトリ）\todo` フォルダで次を実行します。

```
mvn test -Dtest=AccountRepositoryTest,TodoRepositoryTest
```

`Tests run: 10, Failures: 0, Errors: 0`（`AccountRepositoryTest` 3・`TodoRepositoryTest` 7）になれば、今日の SQL は正しく動いています。続けて `mvn test` を実行すると、全部で `Tests run: 34, Failures: 0, Errors: 0` になります。Service から上は変えていないので、画面もまだ Day17 と同じように動きます。

> **件数が34より多いとき**：失敗がなければ、そのまま進めて構いません。Day17 の `TodoControllerTest` に、1周目の「タイトルが31文字だと作成できない」「存在しないToDoを削除しようとすると404」を残していると、その分だけ多くなります（2つとも残していれば36件）。以前の Day17 の課題文では、この2つを消すことを書いていませんでした。このあとの件数も、同じ数だけ多くなります。

### 演習3: Service（難易度：応用）

#### 課題

**① `TodoService`**：次の2つを足します。`findAll(String username)` は、まだ消しません。

```java
    /** Day18：検索条件に合うToDoを1ページ分取得する。 */
    Page<Todo> findPage(TodoCriteria criteria, Pageable pageable);

    /** Day18：B01、B03、B04。 */
    Todo unfinish(String todoId, String username);
```

**② `TodoServiceImpl`**：次のように変えます。`findAll` は、まだ消しません。

```java
    private final TodoRepository todoRepository;

    // TODO: AccountRepository もコンストラクタで受け取る（行ロックに使う）
    private final AccountRepository accountRepository;

    @Override
    @Transactional(readOnly = true)
    public Page<Todo> findPage(TodoCriteria criteria, Pageable pageable) {
        // TODO: 件数を数え、0件なら空のリスト、そうでなければ1ページ分を取り出して、PageImpl にして返す
        //       （0件のときに一覧の SQL を実行しないのは、むだな SQL を減らすため）
        return null;
    }

    @Override
    public Todo unfinish(String todoId, String username) {
        // TODO: findOne で取り出す（B03）
        // TODO: B04：未完了なら BusinessException（e.td.todo.8003）
        // TODO: B01：checkUnfinishedCount で未完了の件数を確かめる
        // TODO: 未完了にして save で更新し、返す
        return null;
    }

    /**
     * 業務ルール B01 のチェック。
     * 件数を数える前にアカウント行をロックして、同じアカウントの処理が同時に進まないようにする。
     */
    private void checkUnfinishedCount(String username) {
        // TODO: accountRepository.findByIdForUpdate(username) でアカウント行をロックする
        //       （見つからないのはプログラムの誤りなので、IllegalStateException を投げる）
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

**③ `application-messages.properties`** に、未完了に戻すときのメッセージを足します（`i.td.todo.0005`、`e.td.todo.8003`。文言は統一仕様の「5.6 メッセージ」）。

**④ テスト：`TodoServiceImplTest`**

`TodoServiceImpl` が `AccountRepository` も使うようになったので、テストにもモックを足します。行をロックする処理が、アカウントを返すように設定するメソッドも作ります。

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

`lockAccount()` は、**行ロックまで進むテストだけ** で、最初に呼びます。作成の2つを直し、未完了に戻すテストを3つ足してください。

| テスト | `lockAccount()` | 確かめること |
|---|---|---|
| `create_未完了が4件なら作成でき_アカウント行をロックしてから数える`（Day17 の `create_未完了が4件なら作成できる` を直す） | 呼ぶ | 今までの確認に加えて、件数を数える前にロックしている（下の `InOrder`） |
| `create_未完了が5件なら作成できない_B01`（Day17 から） | 呼ぶ | 今までと同じ |
| `unfinish_完了済みを未完了に戻せる`（足す） | 呼ぶ | 未完了が4件なら、未完了に戻る |
| `unfinish_未完了が5件なら戻せない_B01`（足す） | 呼ぶ | コード `e.td.todo.8001`、`update` は呼ばれない |
| `unfinish_未完了のToDoは戻せない_B04`（足す） | **呼ばない** | コード `e.td.todo.8003` |

> **B04 のテストで呼ばない理由**：未完了の ToDo は、行をロックする前にエラーになるので、`findByIdForUpdate` は呼ばれません。`when` で設定したのに一度も呼ばれないと、Mockito が `UnnecessaryStubbingException` というエラーにします（Day14）。取得・更新・完了・削除のテストも、ロックしないので呼びません。

作成のテストで、**件数を数える前にロックしている** ことは、Mockito の `InOrder` で確かめます。最後の `verify(todoRepository).create(todo);` を、次に置き換えます。

```java
        // 件数を数える前にアカウント行をロックしていること（B01 を確実に守るため）
        InOrder order = inOrder(accountRepository, todoRepository);
        order.verify(accountRepository).findByIdForUpdate(ME);
        order.verify(todoRepository).countByUsernameAndFinished(ME, false);
        order.verify(todoRepository).create(todo);
```

足す import は、次のとおりです。

```java
import static org.mockito.Mockito.inOrder;

import org.mockito.InOrder;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;
```

#### 動かし方

`（リポジトリ）\todo` フォルダで次を実行し、`Tests run: 12, Failures: 0, Errors: 0` になれば成功です。PostgreSQL は使いません。

```
mvn test -Dtest=TodoServiceImplTest
```

続けて `mvn test` を実行すると、全部で `Tests run: 37, Failures: 0, Errors: 0` になります（演習2の終わりに34件より多かった人は、その分だけ多くなります）。

### 演習4: Controller と画面（難易度：応用）

#### 課題

**① `TodoForm.java`**：未完了に戻すときだけチェックするグループ `TodoUnfinish` を足し、`todoId` の `@NotEmpty` のグループに加えます。

**② `TodoController.java`**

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
        // TODO: 検索フォームを TodoCriteria に詰め替え、持ち主にログイン中のユーザー名を入れる
        // TODO: todoService.findPage で1ページ分を取り出し、Model に "page" で入れる
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、検索条件なしの1ページ目で一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return list(userDetails, new TodoSearchForm(), PageRequest.of(0, PAGE_SIZE), model);
    }

    // TODO: POST /todo/unfinish を受け付ける unfinish メソッドを作る（finish と同じ形。グループは TodoUnfinish、
    //       Service は unfinish、成功メッセージは i.td.todo.0005）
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

**③ `todo/list.jsp`**

1. 作成フォームと一覧の間に、検索フォームを置きます。

   ```jsp
           <%-- 検索フォーム（Day18）。検索条件を URL に残すため GET で送る --%>
           <form:form action="${pageContext.request.contextPath}/todo/list" method="get"
               modelAttribute="todoSearchForm" cssClass="search">
               <form:label path="todoTitle">タイトル</form:label>
               <form:input path="todoTitle" />
               <form:label path="finished">状態</form:label>
               <%-- TODO: finished を選ぶ <form:select>。「すべて」（value=""）・「未完了」（false）・「完了」（true）の3つ --%>
               <form:button>検索</form:button>
           </form:form>
   ```

   `<form:select>` は、選択肢から1つを選ぶ入力欄です。`path` に Form のフィールド名を書き、選択肢を `<form:option>` で1つずつ中に並べます。`value` が送られる値、タグで囲んだ文字が画面に出る文字です。

   ```jsp
               <form:select path="finished">
                   <form:option value="false">未完了</form:option>
                   ...（ほかの選択肢）...
               </form:select>
   ```

   「すべて」の `value` を空にすると、`finished` は `null` になり、完了状態では絞り込みません。

2. 一覧の部分を、`todos` ではなく `page` を使う形に変えます。

   ```jsp
               <c:choose>
                   <c:when test="${page.totalElements == 0}">
                       <p>ToDoはありません。</p>
                   </c:when>
                   <%-- TODO: 最後のページより後ろ（page.numberOfElements が 0）を開いたときは、
                        「このページにはToDoがありません（全N件）。」と、1ページ目に戻るリンクを表示する。
                        リンクの URL：${pageContext.request.contextPath}/todo/list?page=0&amp;size=${f:h(page.size)}&amp;${f:query(todoSearchForm)} --%>
                   <c:otherwise>
                       <%-- TODO: 「N件中 A〜B件」を表示する（A = page.number * page.size + 1、B = page.number * page.size + page.numberOfElements） --%>
                       <table class="todo-list">
                           ...（Day17 と同じ。c:forEach の items を ${page.content} にする）...
                       </table>

                       <%-- ページ切り替えのリンク（Day18）。criteriaQuery で検索条件もリンクに付ける --%>
                       <t:pagination page="${page}" outerElementClass="pagination"
                           criteriaQuery="${f:query(todoSearchForm)}" />
                   </c:otherwise>
               </c:choose>
   ```

3. 完了済みの ToDo には、「Finish」の代わりに「Unfinish」ボタン（`/todo/unfinish` に `todoId` を送るフォーム）を表示します（`<c:choose>` で切り替える）。

**④ テスト：`TodoControllerTest`**

- 「作成すると一覧に表示される」：一覧の Model の `todos` の代わりに `page`（`Page<?>`）を取り出し、`getTotalElements()` と `getContent()` で確かめる形に変えます。
- 「完了にできる」を「完了と未完了に戻すができる」にして、完了にしたあと `/todo/unfinish` で未完了に戻せることも確かめます。
- Day17 の「一覧には自分のToDoだけが表示される_B03」は、Repository のテスト（検索条件で自分のToDoだけ）で確かめているので、消します。
- `todosOnList` メソッドを使っている人は、メソッドの中で `todos` を取り出しているところを、次のように変えます。変えないと、このメソッドを使うテストが `NullPointerException` で失敗します。ただし、`todosOnList` が返すのは1ページ分のToDoだけで、全件数は分かりません。「作成すると一覧に表示される」では `todosOnList` を使わず、上のとおり `page` を取り出して、`getTotalElements()` も確かめてください。

  ```java
          Page<Todo> page = (Page<Todo>) result.getModelAndView().getModel().get("page");
          return page.getContent();
  ```

`Page` の import は `org.springframework.data.domain.Page` です。

#### 動かし方

`（リポジトリ）\todo` フォルダで `mvn test` を実行し、`Tests run: 36, Failures: 0, Errors: 0` になれば成功です（`AccountRepositoryTest` 3・`TodoRepositoryTest` 7・`TodoServiceImplTest` 12・`TodoControllerTest` 8・`LoginTest` 5・`AccountControllerTest` 1）。演習3の終わりより1件少ないのは、④で「一覧には自分の…」のテストを消したからです。

演習2の終わりに34件より多かった人は、36件より、その分だけ多くなります。失敗がなければ、そのまま進めて構いません。1周目から残している「タイトルが31文字だと作成できない」「存在しないToDoを削除しようとすると404」を消すと、36件になります。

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
5. A で `COMMIT;` を実行し、2つのタブに出たメッセージを書きます。
6. 「始める前に」の3の SQL をもう一度実行し、未完了の件数を確かめます。

#### 3. アプリで、「作成」と「未完了に戻す」を同時に行う

未完了の件数が増える操作は、作成だけではありません。「未完了に戻す」でも、同じルールが守られることを確かめます。

1. 未完了の ToDo を1件完了にして、**未完了4件** に戻します。
2. ブラウザの2つのタブで、一覧を開き直します。片方は、作成するタイトルを入力しておきます。もう片方は、完了済みの ToDo の「Unfinish」ボタンが見えるようにしておきます。
3. 「2. アプリで、「作成」と「作成」を同時に行う」の手順3〜6と同じように進めます。手順4では、片方のタブで作成のボタンを、もう片方のタブで「Unfinish」を押します。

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
