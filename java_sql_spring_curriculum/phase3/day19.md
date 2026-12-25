---
layout: default
title: "Day 19: 検索、ページ切り替え、作成日の相関チェック"
---
# Day 19: 検索、ページ切り替え、作成日の相関チェック

## 学習の目的

「4月に作った完了済みの買い物だけ見たい」。タイトルと状態に、作成日の範囲を加えます。11件以上あれば、同じ条件で続きを表示します。ログイン中の人以外のデータを件数にも含めないことが大切です。

Day18 の41件が成功したら、作業ブランチ `day19` を作ります。今日はデータベースの列は変えません。`mvn` のコマンドは `todo` フォルダで実行します。

## 1. 検索

### 1.1 検索フォームと検索条件

今日は、検索条件を入れるクラスを2つ作ります。**Criteria**（クライテリア）は「条件」という意味の言葉で、`TodoCriteria` は、検索条件を1つにまとめたクラスです。現場でも、検索条件のクラスによく使われる名前です。

前からある `Todo` と並べると、違いは次のとおりです。

| クラス | 層 | 誰が値を入れるか | 何に使うか |
|---|---|---|---|
| `TodoSearchForm` | アプリケーション層（`app.todo`） | **利用者が画面から**。URL のパラメータを、Spring MVC が入れる | 画面から送られた検索条件（タイトル、完了状態、作成日）を受け取る。検索フォームに、入力した値を残す |
| `TodoCriteria` | ドメイン層（`domain.repository.todo`） | **Controller**。画面の検索条件は `TodoSearchForm` から詰め替え、**持ち主** は、ログイン中の人の情報から入れる | Repository に渡して、SQL の条件にする |
| `Todo` | ドメイン層（`domain.model`） | 検索では、**データベースから**。見つかった行の値を、MyBatis が入れる | 見つかった ToDo 1件分。一覧に表示する |

`TodoSearchForm` と `TodoCriteria` は、よく似ています。それでも1つにまとめず、Controller で詰め替えるのは、次の2つのためです。

- **画面が変わっても、Repository を直さずに済む**：例えば、作成日の入力欄を「今月」「先月」から選ぶ形に変えても、詰め替えるときに開始日と終了日に直せば、`TodoCriteria` と SQL はそのまま使えます。Repository が `TodoSearchForm` を受け取る作りだと、画面を変えるたびに Repository も直すことになります。
- **画面から受け取ってはいけない値を、受け取る入れ物に置かずに済む**：Form に置いたフィールドには、画面に入力欄がなくても、利用者が URL で値を送れば入ります（[Day15 の3.1節「Form」](day15#31-form)）。持ち主は `TodoCriteria` にだけ置き、利用者が書き換えられないログイン中の人の情報から入れます（[Day16 の4.2節「ログイン中の人の情報は、どこにあるのか」](day16#42-ログイン中の人の情報はどこにあるのか)）。

Day15 で `TodoForm` を `Todo` に詰め替えたのも、同じ2つの理由です。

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

自分で SQL を書く条件は次の3つです。作成日の範囲は演習2の雛形に入れました。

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

リンク先のパスは、`pathTmpl="${pageContext.request.contextPath}/todo/list"` で、いつも一覧にします。省くと、リンクは `?page=1&size=10` だけになり、今開いている URL に付きます。作成や完了などに失敗して一覧を表示し直したとき、URL は `/todo/create` などの POST 用のままです。そこでリンクを押すと、POST しか受け付けない URL に GET を送ることになり、405（その URL では使えないメソッド）のエラーになります。

**最後のページより後ろを開いたとき**：10件しかないのに URL で `page=1`（2ページ目）を開くと、データが0件のページになります。件数を「10件中 11〜10件」のように表示すると数字が逆転するので、統一仕様の F01 のとおり、「このページにはToDoがありません」と1ページ目へのリンクを表示します。

### 2.4 検索の1回のリクエストで、値が通る道

`demo` でログインしている人が、タイトルに「買い物」、作成日（開始）に2026年4月1日を入れて、「検索」を押したとします。値は、次の順に渡っていきます。演習で迷ったら、今どこを作っているのかを、ここで確かめてください。

1. **URL のパラメータ**：ブラウザが `GET /todo/todo/list?todoTitle=買い物&createdFrom=2026-04-01` を送ります（先頭の `/todo` は、アプリ名のコンテキストパスです。入力していない項目は、省いて書いています）。
2. **`TodoSearchForm`**：Spring MVC が、URL のパラメータを、同じ名前のフィールドに入れます。ページの指定（`page`・`size`）は、`Pageable` に入ります。今は指定がないので、1ページ目の10件です。
3. **`TodoCriteria`**：Controller が、`TodoSearchForm` の値を詰め替えます。**ここで、ログイン中の人のユーザー名（`demo`）が、`username` に加わります。** URL には、なかった値です。
4. **SQL の `#{…}`**：Service を通って Repository に渡り、`TodoCriteria` の値が SQL に入ります。例えば `#{criteria.createdFrom}` には、2026年4月1日が入ります。
5. **`Page`**：見つかった行は、MyBatis が1行ずつ `Todo` に入れます。Service が、1ページ分の `Todo` と全件数を、1つの `Page` にまとめて返します。
6. **Model**：Controller が、`Page` を `page` という名前で Model に入れます。`TodoSearchForm` は、`addAttribute` を書かなくても、2の前に `todoSearchForm` という名前で Model に入っています（`@ModelAttribute` を付けたメソッドの働きです。Day15 の `setUpForm` と同じです）。
7. **JSP の `${…}`**：`${page.totalElements}` で全件数を、`${page.content}` を1件ずつ繰り返して、ToDo を表示します。

**2ページ目のリンクを押したとき**

HTTP は、前のリクエストを覚えていません（Day11 の1.5節「HTTPはステートレス：Cookieとセッション」）。リンクに `page=1` しかなければ、検索条件のない2ページ目になってしまいます。

そこで、2.3節「画面：`t:pagination`」の `${f:query(todoSearchForm)}` で、Model の `todoSearchForm` の値を、URL の形に戻してリンクに付けます。リンクは `/todo/todo/list?page=1&size=10&createdFrom=2026-04-01&…` のようになり、押すと、同じ検索条件で、もう一度1から始まります。**リンクに `username` は付きません。** 2ページ目でも、3でログイン中の人の情報から入れ直します。

## 3. 開始日と終了日を比べる（B09）

### 3.1 終了日は、どこまで含めるか

「4月に作った買い物」を探すには、終了日の欄に4月30日を入れます。画面から届くのは日付だけですが、`created_at` には時刻もあります。日付だけの値を日時と比べると、データベースは、その日の0時0分0秒として扱います。

短くして、4月1日の1日分で試します。開始日も終了日も4月1日にして、終了日の条件を「4月1日 **以下**」と書いたのが、次の SQL です。`VALUES` は、その場で書いた値を表のように使う書き方です。テーブルは読まず、データも変えないので、今の ToDo が何件あっても同じ結果になります。

```sql
SELECT created_at
FROM (VALUES
    (TIMESTAMP '2026-04-01 00:00:00'),
    (TIMESTAMP '2026-04-01 12:00:00'),
    (TIMESTAMP '2026-04-01 23:59:59'),
    (TIMESTAMP '2026-04-02 00:00:00')
) AS sample(created_at)
WHERE created_at >= DATE '2026-04-01'
  AND created_at <= DATE '2026-04-01'
ORDER BY created_at;
```

**動かす前に予想します。** 欲しいのは、4月1日の3件です。4件のうち、どれが出て、どれが落ちるでしょうか。

予想したら、`psql -h localhost -U todo -d todo` で接続し、SQL を貼り付けて実行します。

<details markdown="1">
<summary>SQL を実行したら開く：結果と、条件の直し方</summary>

```text
     created_at
---------------------
 2026-04-01 00:00:00
(1 row)
```

出たのは、0時ちょうどの1件だけです。終了日の条件が「4月1日0時0分0秒以下」になるので、昼の12時も、夜の23時59分59秒も落ちました。4月30日を指定したときも、30日の0時を過ぎてから作った買い物が、同じように落ちます。

そこで、終了日の条件を「翌日の0時 **未満**」に変えます。`DATE '2026-04-01' + 1` は、翌日の4月2日です。

```sql
SELECT created_at
FROM (VALUES
    (TIMESTAMP '2026-04-01 00:00:00'),
    (TIMESTAMP '2026-04-01 12:00:00'),
    (TIMESTAMP '2026-04-01 23:59:59'),
    (TIMESTAMP '2026-04-02 00:00:00')
) AS sample(created_at)
WHERE created_at >= DATE '2026-04-01'
  AND created_at < DATE '2026-04-01' + 1
ORDER BY created_at;
```

もう一度実行すると、4月1日の3件がそろい、4月2日0時の1件は入りません。

```text
     created_at
---------------------
 2026-04-01 00:00:00
 2026-04-01 12:00:00
 2026-04-01 23:59:59
(3 rows)
```

「23時59分59秒以下」と書く方法では、23時59分59.5秒のような、秒より細かい時刻が落ちます。「翌日の0時未満」なら、それも入ります。演習2の雛形にある `createdTo` の条件も、この形です。件数と一覧の両方で、同じ条件を使います。

</details>

確かめ終わったら、`\q` で psql を終わります。

### 3.2 開始日と終了日の順序を確かめる

「2月30日」は1つの日付だけで誤りが分かります。これに対して、4月2日から4月1日という指定は、どちらも正しい日付でも順序が逆です。複数の項目を組み合わせて判定することを **相関チェック** といいます。

| 開始日 | 終了日 | 探す範囲 |
|---|---|---|
| 空 | 空 | 全期間 |
| 4月2日 | 空 | 4月2日の始まりから後ろ全部 |
| 空 | 4月2日 | 4月2日の終わりまで全部 |
| 4月2日 | 4月2日 | 4月2日の丸一日 |
| 4月2日 | 4月1日 | 終了日欄にエラーを出し、検索しない |

Spring の `Validator` は、`supports` で担当するクラスを示し、`validate` で入力を調べます。たとえば人数の下限が上限を超えていたら、`errors.rejectValue("maximum", "range.invalid")` で上限欄にエラーを付けます。日付への変換でエラーがあれば、先にそれを直してもらいます。

## 実践課題

### 演習1：検索条件

次の2クラスを新しく作ります。`TodoCriteria` は `domain.repository.todo`、`TodoSearchForm` は `app.todo` に置きます。`Boolean` の `null` は状態を指定しなかったときの値です。`@DateTimeFormat` で HTML の日付欄と Java の `LocalDate` を相互に変換します。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoCriteria.java</summary>

```java
package com.example.todo.domain.repository.todo;

import java.io.Serializable;
import java.time.LocalDate;

/**
 * ToDo一覧の検索条件（Day19）。
 */
public class TodoCriteria implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 必須。自分のToDoだけを探すため。 */
    private String username;

    /** 部分一致。空なら条件にしない。 */
    private String todoTitle;

    /** null なら条件にしない。 */
    private Boolean finished;

    private LocalDate createdFrom;

    private LocalDate createdTo;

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

    public LocalDate getCreatedFrom() {
        return createdFrom;
    }

    public void setCreatedFrom(LocalDate createdFrom) {
        this.createdFrom = createdFrom;
    }

    public LocalDate getCreatedTo() {
        return createdTo;
    }

    public void setCreatedTo(LocalDate createdTo) {
        this.createdTo = createdTo;
    }
}
```

</details>
</div>

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoSearchForm.java</summary>

```java
package com.example.todo.app.todo;

import java.io.Serializable;
import java.time.LocalDate;

import org.springframework.format.annotation.DateTimeFormat;

/**
 * ToDo一覧の検索条件の入力値（Day19）。
 */
public class TodoSearchForm implements Serializable {

    private static final long serialVersionUID = 1L;

    /** タイトル（部分一致）。 */
    private String todoTitle;

    /** 完了状態。未選択なら null。 */
    private Boolean finished;

    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate createdFrom;

    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate createdTo;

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

    public LocalDate getCreatedFrom() {
        return createdFrom;
    }

    public void setCreatedFrom(LocalDate createdFrom) {
        this.createdFrom = createdFrom;
    }

    public LocalDate getCreatedTo() {
        return createdTo;
    }

    public void setCreatedTo(LocalDate createdTo) {
        this.createdTo = createdTo;
    }
}
```

</details>
</div>

**③ `TodoMapper.java`**

`TodoSearchForm` を `TodoCriteria` に詰め替えるメソッドを、今あるメソッドの下に足します。`username` は Form にないので、詰め替えない（`ignore`）と指定します。`com.example.todo.domain.repository.todo.TodoCriteria` の import も足します。

```java
    /** 検索条件の詰め替え（Day19）。持ち主は Controller でログイン中のユーザーを入れる。 */
    @Mapping(target = "username", ignore = true)
    TodoCriteria map(TodoSearchForm form);
```

**④ 見比べる**

`TodoCriteria` と `TodoSearchForm` を見比べて、次の2つをメモに1〜2行で書いてください。

1. `TodoSearchForm` にないフィールドはどれですか。
2. そのフィールドを画面から受け取る作り（`TodoSearchForm` に置き、その値で検索する作り）にすると、統一仕様のどの業務ルールを守れなくなりますか。業務ルールの番号（B01 など）と、守れなくなる理由を書きます。

### 演習2: Repository（難易度：応用）

#### 課題

**① `TodoRepository.java`**：次の2つを足します。Day17 の `findAllByUsername` は、まだ消しません。

```java
    /** Day19：検索条件に合うToDoを1ページ分取得する。 */
    List<Todo> findPageByCriteria(@Param("criteria") TodoCriteria criteria,
            @Param("pageable") Pageable pageable);

    /** Day19：検索条件に合うToDoの件数。 */
    long countByCriteria(@Param("criteria") TodoCriteria criteria);
```

`Pageable` は `org.springframework.data.domain.Pageable` です（`java.awt.print.Pageable` を選ばないように注意してください）。

`TodoCriteria` は同じパッケージにあるので、import は要りません。

**② `TodoRepository.xml`**：次を足して、`TODO` を埋めます。`findAllByUsername` の `<select>` は、まだ消しません。

```xml
    <!-- 検索条件。件数取得と一覧取得で同じ条件を使うので、共通にしておく（Day19） -->
    <sql id="whereByCriteria">
        <where>
            <!-- TODO: 「1.2 動的 SQL」の3つの条件を書く。タイトルの % と _ は、文字として検索できるようにする（「1.3 LIKE のエスケープ」） -->
            <if test="criteria.createdFrom != null">
                AND created_at >= #{criteria.createdFrom}
            </if>
            <if test="criteria.createdTo != null">
                AND created_at &lt; (CAST(#{criteria.createdTo} AS date) + 1)
            </if>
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

**③ テスト：`TodoRepositoryTest`**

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

#### 動かし方

PostgreSQL が動いていることを確かめて、`（リポジトリ）\todo` フォルダで次を実行します。`-Dtest=` に書いた2つのクラスのテストだけが動くので、件数は、全部を動かしたときより少なくて正しい状態です。

```
mvn test -Dtest=AccountRepositoryTest,TodoRepositoryTest
```

`Tests run: 10, Failures: 0, Errors: 0`（`AccountRepositoryTest` 3・`TodoRepositoryTest` 7）になれば、今日の SQL は正しく動いています。続けて、クラスを指定しない `mvn test` を実行すると、全部で `Tests run: 42, Failures: 0, Errors: 0` になります。Service から上は変えていないので、画面もまだ Day18 と同じように動きます。

### 演習3：1ページ分をまとめる

`TodoService` に `Page<Todo> findPage(TodoCriteria criteria, Pageable pageable);` を追加し、`TodoServiceImpl` に次のメソッドを追加します。既存の `findAll` はまだ使います。必要な型は `org.springframework.data.domain` の `Page`、`Pageable`、`PageImpl` と、演習1の `TodoCriteria` です。

```java
    @Override
    @Transactional(readOnly = true)
    public Page<Todo> findPage(TodoCriteria criteria, Pageable pageable) {
        // TODO: 件数と1ページ分のリストを Page にまとめる。0件なら一覧のSQLは実行しない。
        return null;
    }
```

`mvn test` は引き続き42件です。まだ画面はこのメソッドを使っていません。

### 演習4：入力チェックと画面

**① `app.todo.TodoSearchFormValidator` を作る。** 両方の日付が変換できたら、B09 を自分で実装します。`LocalDate` の `isAfter` で日付を比べられます。逆順なら `createdTo` に `e.td.todo.8005` を付けます。

```java
package com.example.todo.app.todo;

import org.springframework.validation.Errors;
import org.springframework.validation.Validator;

public class TodoSearchFormValidator implements Validator {

    @Override
    public boolean supports(Class<?> clazz) {
        return TodoSearchForm.class.isAssignableFrom(clazz);
    }

    @Override
    public void validate(Object target, Errors errors) {
        if (errors.hasFieldErrors("createdFrom") || errors.hasFieldErrors("createdTo")) {
            return;
        }
        TodoSearchForm form = (TodoSearchForm) target;
        // TODO: 未入力と同日を許し、逆順の場合だけ終了日にエラーを付ける。
    }
}
```

Day17 の `application-messages.properties` の最後に次を足します。

```properties
e.td.todo.8005 = 終了日は開始日以降の日付を入力してください。
typeMismatch.todoSearchForm.createdFrom = 開始日を正しい日付で入力してください。
typeMismatch.todoSearchForm.createdTo = 終了日を正しい日付で入力してください。
```

**② `TodoController`**　既存の `list` と `showListAgain` を次に置き換えます。`@InitBinder` は指定したフォームだけにチェックを登録します。`@Validated` の直後の引数 `BindingResult` に結果が入ります。入力エラーなら一覧を取得せずフォームを再表示します。作成などに失敗したときは条件なしの先頭ページに戻します。

```java
    private static final int PAGE_SIZE = 10;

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
        // TODO: ログイン中の人の ToDo だけを検索できるようにする。

        Page<Todo> page = todoService.findPage(criteria, pageable);
        model.addAttribute("page", page);
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、検索条件なしの1ページ目で一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return showPage(userDetails, new TodoSearchForm(), PageRequest.of(0, PAGE_SIZE), model);
    }
```

追加する import は次のとおりです。

```java
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.web.bind.WebDataBinder;
import org.springframework.web.bind.annotation.InitBinder;
import com.example.todo.domain.repository.todo.TodoCriteria;
```

**ここで、古いメソッドを消します。** Controller が `findPage` を使うようになったので、次のメソッドは、もう要りません。使っている側の、上の層から順に消します。

1. `TodoService.java` と `TodoServiceImpl.java` の `findAll(String username)`（片方だけを消した間は赤い印が出るので、続けて消す）
2. `TodoRepository.java` の `findAllByUsername` と、`TodoRepository.xml` の `<select id="findAllByUsername" …>`

消したあとに赤い印が出たら、古いメソッドをまだ使っているところが残っています。そこを新しいメソッドに変えます。使わなくなった `java.util.List` などの import も消します。`mvn test` は、④でテストを直してから実行します（今の `TodoControllerTest` は、Model の `todos` を見ているので失敗します）。

**③ `todo/list.jsp`**：ファイルの中身を全部、次に置き換えます。画面の部品は今日の狙いではないので、完成したコードを渡します。Day18 で自分の書いた形と違っていても、`TodoForm` と `Todo` の項目名が同じなら、そのまま動きます。

| 今日の変更 | 何のためか |
|---|---|
| 検索フォーム（`<form:form … method="get">`） | 検索条件を URL に残すため、GET で送る。「状態」の「すべて」は値が空なので、`finished` が `null` になり、絞り込まない |
| `todos` の代わりに `page` を使う（`page.totalElements`・`page.content`） | 1ページ分だけを表示し、全件数も出すため |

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
                </table>
                <form:button>Create Todo</form:button>
            </form:form>
        </div>
        <hr />

        <%-- 検索フォーム（Day19）。検索条件を URL に残すため GET で送る --%>
        <form:form action="${pageContext.request.contextPath}/todo/list" method="get"
            modelAttribute="todoSearchForm" cssClass="search">
            <label for="searchTitle">タイトル</label>
            <form:input path="todoTitle" id="searchTitle" />
            <form:label path="finished">状態</form:label>
            <form:select path="finished">
                <form:option value="">すべて</form:option>
                <form:option value="false">未完了</form:option>
                <form:option value="true">完了</form:option>
            </form:select>
            <form:label path="createdFrom">作成日（開始）</form:label>
            <form:input path="createdFrom" type="date" />
            <form:errors path="createdFrom" cssClass="text-error" />
            <form:label path="createdTo">作成日（終了）</form:label>
            <form:input path="createdTo" type="date" />
            <form:errors path="createdTo" cssClass="text-error" />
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

                    <%-- ページ切り替えのリンク（Day19）。作成などのエラーで表示し直したときも一覧を開くよう、
                         pathTmpl でリンク先を決める。criteriaQuery で検索条件もリンクに付ける --%>
                    <t:pagination page="${page}" outerElementClass="pagination"
                        pathTmpl="${pageContext.request.contextPath}/todo/list"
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

**貼り付けたら、読む**：次は、貼り付けた `list.jsp` から、4か所を抜き出したものです（間の行は省いています）。

```jsp
<p>${f:h(page.totalElements)}件中 …件</p>

<c:forEach items="${page.content}" var="todo">

<td class="${todo.finished ? 'strike' : ''}">${f:h(todo.todoTitle)}</td>

<t:pagination page="${page}" outerElementClass="pagination"
    pathTmpl="${pageContext.request.contextPath}/todo/list"
    criteriaQuery="${f:query(todoSearchForm)}" />
```

次の3つの値は、`TodoController` のどこで Model に入れたものですか。②のコードから探して、メモに書いてください。

1. `${f:h(page.totalElements)}` の `page`
2. `${f:h(todo.todoTitle)}` の `todo`（この名前は、`TodoController` にはありません。上の4か所の中から、先に探します）
3. `${f:query(todoSearchForm)}` の `todoSearchForm`（`model.addAttribute` と書いた行は、ありません。Model に入れる所と、URL の値を入れる所の、2つを探します）

迷ったら、「2.4 検索の1回のリクエストで、値が通る道」の5〜7を見直します。

**④ `TodoControllerTest`**　作成直後の一覧が `List` から `Page` に変わります。`import java.util.List;` を `import org.springframework.data.domain.Page;` に替え、「作成すると一覧に表示される」を次に置き換えます。「一覧には自分のToDoだけが表示される_B03」は、他人のデータを用意する下の日付テストにまとめるので削除します。**更新・未完了などのテストは残します。**

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoControllerTest.java の「作成すると一覧に表示される」と置き換えるテスト</summary>

```java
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
```

</details>
</div>

続けて同じクラスの末尾に、変換エラーと境界を調べるテストを足します。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoControllerTest.java の最後に足すテスト</summary>

```java
    @Test
    void 不正な日付なら変換エラーで検索しない() throws Exception {
        mockMvc.perform(get("/todo/list").with(loginAs(me)).param("createdFrom", "2026-02-30"))
                .andExpect(model().attributeHasFieldErrors("todoSearchForm", "createdFrom"))
                .andExpect(model().attributeDoesNotExist("page"));
    }

    @Test
    void 作成日の両端を含めて自分の分だけを検索できる_B09() throws Exception {
        LocalDateTime start = LocalDateTime.of(2026, 4, 1, 0, 0);
        todo(todoRepository, "web_me", "前日", false, start.minusSeconds(1));
        todo(todoRepository, "web_me", "当日朝", false, start);
        todo(todoRepository, "web_me", "当日夜", true, start.plusDays(1).minusSeconds(1));
        todo(todoRepository, "web_me", "翌日", false, start.plusDays(1));
        todo(todoRepository, "web_other", "他人", false, start);

        assertEquals(2, search("2026-04-01", "2026-04-01").getTotalElements());
        assertEquals(3, search("2026-04-01", "").getTotalElements());
        assertEquals(3, search("", "2026-04-01").getTotalElements());
        assertEquals(4, search("", "").getTotalElements());
    }

    private Page<?> search(String from, String to) throws Exception {
        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me))
                .param("createdFrom", from).param("createdTo", to))
                .andExpect(model().hasNoErrors()).andReturn();
        return (Page<?>) result.getModelAndView().getModel().get("page");
    }
```

</details>
</div>

逆順のテストは自分で書きます。`model().attributeHasFieldErrorCode(フォーム名, 項目名, コード)` と `model().attributeDoesNotExist("page")` を使います。URL は `/todo/list`、フォーム名は `todoSearchForm` です。

```java
    @Test
    void 開始日が終了日より後なら検索しない_B09() throws Exception {
        // TODO: web_me で 2026-04-02 から 2026-04-01 を指定し、エラーと検索結果の有無を確認する。
        throw new UnsupportedOperationException("実装したら消す");
    }
```

`mvn test` で **44件** 成功します。42件から1件をまとめて3件を追加した数です。

### 演習5：検索条件が次のページに残るか

次を `src/main/resources/database/search-test-data.sql` として保存します。完了済みの練習データを追加するので、未完了の上限には影響しません。決めた ID がある場合はその行を変更しません。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：search-test-data.sql</summary>

```sql
INSERT INTO account (username, password, first_name, last_name)
SELECT 'hanako', password, 'Hanako', 'Sato' FROM account WHERE username = 'demo'
ON CONFLICT (username) DO NOTHING;

INSERT INTO todo (todo_id, username, todo_title, finished, created_at)
SELECT 'search-day19-' || n, CASE WHEN n = 13 THEN 'hanako' ELSE 'demo' END,
       '買い物19_% ' || n, true, TIMESTAMP '2026-04-01 23:59:59' + (n - 1) * INTERVAL '1 day'
FROM generate_series(1, 13) AS sample(n)
ON CONFLICT (todo_id) DO NOTHING;
```

</details>
</div>

1. `psql -h localhost -U todo -d todo -f src/main/resources/database/search-test-data.sql` で登録します。Tomcat に反映し（war の人は再作成・再配置）、`demo` でログインします。
2. タイトルに `買い物19_%`、状態に「完了」、作成日に2026年4月1日から30日を指定します。1ページ目に10件、次に2件です。2ページ目でも日付とタイトルが残り、他人の13件目が混ざらないことを確認します。冒頭の「4月に作った完了済みの買い物だけ見たい」への答えは、この練習データでは、2ページ合わせた12件です。
3. 開始日・終了日ともに4月1日にします。23時59分59秒の1件が残ります。3.1節「終了日は、どこまで含めるか」の1つ目の SQL で落ちた時刻です。画面の検索では、終了日の夜に作った買い物も落ちないことが分かります。続けて、開始日だけを4月2日に変えると終了日にエラーが出て、一覧は出ません。開始日を消して再検索すると1件です。
4. 同じタイトルで「未完了」を選び、0件と入力エラーの表示が異なることを確認します。確認結果を記録し、コミットします。
