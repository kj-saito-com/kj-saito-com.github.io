---
layout: default
title: "Day 17: 2周目の始まり（メッセージ、ToDoの持ち主、更新と楽観ロック）"
---
# Day 17: 2周目の始まり（メッセージ、ToDoの持ち主、更新と楽観ロック）

## 学習の目的と背景

Day16 で、公式チュートリアルの範囲（1周目）が完成しました。今日から **2周目** です。1周目のアプリには、業務で使うには足りないところがありました。2周目では、それを1つずつ直していきます。

| Day | 足すもの |
|---|---|
| **17（今日）** | メッセージをファイルに移す。ToDo に **持ち主** を付け、自分の ToDo だけを扱う。ToDo の **更新**（説明欄の追加）と、同時に更新したときの **楽観ロック** |
| 18 | 検索とページ切り替え、未完了に戻す、行ロックで業務ルール B01 を確実に守る |
| 19 | アカウント登録、パスワードのハッシュ化、入力の相関チェック |

2周目では、1つの機能を足すたびに **テーブル → Repository → Service → Controller → 画面** の全部の層を直します。1周目で作った各層の役割を思い出しながら進めてください。今日は直すファイルが多いので、「どの層の、何のための変更か」を意識することが大切です。

**今日の業務ルール**（[カリキュラム統一仕様](../spec.md)の「5.2 業務ルール」）

| No | ルール | 違反したとき |
|---|---|---|
| B01 | 未完了の ToDo は、**ユーザーごとに** 5件まで（今日から「ユーザーごと」に数える） | 作成できない |
| B03 | 他人の ToDo は、見る・更新・完了・削除のどれもできない | 「見つからない」（404）と同じ扱いにする |
| B05 | 画面を開いたあとに、ほかの画面で先に更新されていたら、更新しない（楽観ロック） | 業務エラー |

**前提**

- Day16 の演習が終わっていること（1周目の完成）
- Day10 のロストアップデート、Day11 の Cookie とセッション
- 今日の作業用のブランチ（`day17`）を作っておくこと（前の日のプルリクエストがまだマージされていないときは、[Gitによる資産管理](../phase0/git.md)の「8.2 前の日のレビューを待っているときの始め方」の手順で作ります）

---

## 1. メッセージをファイルに移す

1周目では、Todoチュートリアルと同じく、Service の中に英語の文言を直接書いていました。

```java
messages.add(ResultMessage.fromText("[E002] The requested Todo is already finished."));
```

この書き方には、次の問題があります。

- 文言を直すたびに Java のコードを直し、ビルドし直す必要がある
- 同じ文言があちこちに散らばり、言い回しがそろわない
- テストで文言そのものを比べると、文言を少し直しただけでテストが壊れる

そこで、文言は **メッセージファイル**（`src/main/resources/i18n/application-messages.properties`）に書き、コードでは **メッセージコード**（文言につけた名前）だけを使います。

```properties
e.td.todo.8002 = このToDoはすでに完了しています。
```

```java
throw new BusinessException(ResultMessages.error().add("e.td.todo.8002"));
```

- `ResultMessages.error().add(コード)` は、`ResultMessage.fromText(…)` の代わりに **コード** でメッセージを入れる書き方です。画面の `<t:messagesPanel />` が、表示するときにメッセージファイルから文言を探します。
- 文言の中に `{0}` と書いておくと、`add("e.td.todo.8001", 5)` のように渡した値が入ります。

**メッセージコードの付け方**（統一仕様「5.6 メッセージ」）：`種類.システム.機能.番号`

| 部分 | 例 | 意味 |
|---|---|---|
| 種類 | `i`・`e` | `i` は情報（成功など）、`e` はエラー |
| システム | `td` | このアプリ（ToDo）の略 |
| 機能 | `todo`・`account` | どの機能のメッセージか |
| 番号 | `0001`・`5001`・`8001` | `0001`〜：成功、`5001`〜：見つからない、`8001`〜：業務エラー |

**日本語を書くための設定**

今回の演習では、メッセージファイルを UTF-8 で保存し、日本語をそのまま書きます。

```properties
i.td.todo.0001 = ToDoを作成しました。
```

そのために、`ApplicationContextConfig` の `messageSource` に `setDefaultEncoding("UTF-8")` を足します（演習1「メッセージをファイルに移す」の①）。足さないと、日本語を表せない昔からの文字コード（ISO-8859-1）で読まれ、画面の日本語が文字化けします。

> **古いプロジェクトで `\u3053` のような文字を見かけたら**
>
> `.properties` ファイルは、もともと ISO-8859-1 で読む決まりだったので、日本語は、`\u` で始まる番号に置き換えて書いていました。この書き方を **Unicode エスケープ** といいます。たとえば `\u3053` は「こ」、`\u306e` は「の」を表すので、次の2行は同じ文言になります。
>
> ```properties
> message1 = この
> message2 = \u3053\u306e
> ```
>
> 今回の演習では、`message1` のように書きます。`\u3053` のような書き方は、使いません。

**入力チェックのメッセージも、分かりやすい日本語にする**

Bean Validation のもともとのメッセージ（「1 から 30 の間のサイズにしてください」など。ブラウザの言語が英語なら `size must be between 1 and 30`）も、同じファイルで、項目名の入った文に変えられます。

```properties
NotNull = {0}を入力してください。
Size.todoForm.todoTitle = {0}は{2}〜{1}文字で入力してください。
todoTitle = タイトル
```

- キーは `アノテーション名`、または `アノテーション名.Form名.項目名`（その項目だけの文言）です。
- `{0}` には **項目名** が入ります。項目名も同じファイルに `todoTitle = タイトル` のように書きます。
- `{1}` 以降には、アノテーションの属性の値が **属性名のアルファベット順** に入ります。`@Size(min = 1, max = 30)` なら、`max` → `min` の順なので `{1}` が 30、`{2}` が 1 です。

## 2. ToDo の持ち主

### 2.1 テーブルを変える

`todo` テーブルに、次の3つの列を足します。

| 列 | 型 | 意味 |
|---|---|---|
| `username` | `VARCHAR(128) NOT NULL`、`account` への外部キー | 持ち主のユーザー名 |
| `todo_description` | `VARCHAR(1000)` | 説明（空でもよい） |
| `version` | `INTEGER NOT NULL DEFAULT 1` | 楽観ロック用のバージョン番号（「3. 更新と楽観ロック」） |

1周目で作った ToDo が入っている `todo` テーブルに、いきなり `NOT NULL` の `username` 列は足せません（既存の行の値が空になるため）。統一仕様の「5.4 データベース」にある手順（`migration-day17.sql`）で、既存の ToDo を `demo` のものにしてから `NOT NULL` と外部キーを付けます。

### 2.2 自分の ToDo だけを扱う（B03）

- **一覧**：ログイン中のユーザーの ToDo だけを取り出します。
- **作成**：持ち主には、ログイン中のユーザー名を入れます。**画面から送られてきた値は使いません**（書き換えれば、他人の ToDo を作れてしまうため）。
- **更新・完了・削除**：ID で探した ToDo の持ち主が、ログイン中のユーザーと違ったら、「見つからない」（`ResourceNotFoundException`、404）と同じ扱いにします。

> **なぜ「権限がない」（403）ではなく「見つからない」（404）にするのか**：403 を返すと、「その ID の ToDo は存在する（が、あなたのものではない）」ことを教えてしまいます。他人のデータがあることすら分からないようにするのが安全です。

ログイン中のユーザーは、Controller の引数に `@AuthenticationPrincipal AccountUserDetails userDetails` と書いて受け取ります（Day16）。ユーザー名は `userDetails.getUsername()` です。

## 3. 更新と楽観ロック

### 3.1 説明だけを保存したら、タイトルはどうなる？ {#stale-update}

今日は、登録した ToDo を編集できるようにします。まずは、送られてきた内容で、そのまま上書きするだけの更新を作ったとします。次の操作をすると、どうなるでしょうか。

1. 「牛乳を買う」という ToDo の編集画面を、2つのタブで開く。
2. タブ1で、タイトルを「牛乳を2本買う」に変えて保存する。
3. タブ2は、開いたままになっていた。タイトルには触らず、説明に「スーパーで」と書いて保存する。

**一覧を開き直すと、タイトルと説明は、それぞれどうなっているでしょうか。** 予想と、そう考えた理由を、メモに書いてください。

<details markdown="1">
<summary>予想を書いたら開く：タイトルと説明がどうなるか</summary>

説明には「スーパーで」が入ります。ところが、タイトルは「牛乳を買う」に **戻ります**。

タブ2の画面には、開いたときのタイトル「牛乳を買う」が残っています。説明だけを書き換えたつもりでも、フォームは **タイトルと説明の両方** を送るので、古いタイトルで上書きされます。

{% include figure.html src="phase3/update-overwrite.svg" alt="タブ1とタブ2には最初、牛乳を買うと表示される。タブ1で牛乳を2本買うと保存する。そのあとタブ2が古いタイトルと新しい説明を送り、データベースのタイトルが牛乳を買うに戻る。" caption="説明だけを直したつもりでも、古いタイトルも送られる" %}

このように、先に保存した変更が、あとの保存で失われることを **ロストアップデート** といいます（[Day 10](../phase2/day10) の2節「トランザクション管理」）。業務のアプリでも、たとえば顧客情報の編集画面を2人の担当者が同時に開くと、同じことが起きます。

本当にこうなるかは、演習8「変更が消える場面と、守られる場面を比べる」で、自分のアプリを動かして確かめます。

</details>

### 3.2 楽観ロック（B05）

**楽観ロック** は、「ほとんどの場合、同時に更新されることはない」と楽観的に考え、更新するときに **「画面を開いたときから変わっていないか」を確かめる** 方法です。

1. `todo` テーブルに `version`（バージョン番号）の列を持たせます。登録したときは 1 です。
2. 更新画面を開いたときの `version` を、画面の隠し項目（`<form:hidden path="version" />`）に入れておき、更新のときに送り返してもらいます。
3. 更新の SQL で、`version` が画面を開いたときと同じ行だけを更新し、同時に `version` を1増やします。

   ```sql
   UPDATE todo
   SET todo_title = #{todoTitle}, todo_description = #{todoDescription}, finished = #{finished},
       version = version + 1
   WHERE todo_id = #{todoId}
     AND version = #{version}
   ```

4. 先に誰かが更新していると `version` が増えているので、条件に合う行がなく、**更新件数が 0** になります。Repository の `update` は `false` を返し、Service は業務エラー（`e.td.todo.8004`）にします。

3.1節「説明だけを保存したら、タイトルはどうなる？」の操作では、タブ1の保存で、データベースの `version` が 1 から 2 になります。タブ2から届くのは、画面を開いたときの `version = 1` です。条件に合わないので更新されず、「ほかの画面で先に更新されました。一覧からやり直してください。」と表示されます。

> **悲観ロック** との違い：`SELECT … FOR UPDATE` で行をロックする方法（**悲観ロック**。Day18 で使う）は、ロックしている間ほかの人を待たせます。更新画面を開いてから送信するまでの間（数分かかることもある）ずっとロックし続けるわけにはいかないので、画面をまたぐ更新には楽観ロックを使います。

### 3.3 更新画面

| HTTPメソッド | URL | 処理 |
|---|---|---|
| GET | `/todo/updateForm?todoId=…` | 更新画面を表示する。ToDo のタイトル・説明・ID・`version` を Form に入れる |
| POST | `/todo/update` | 更新する。成功：一覧へリダイレクト。入力エラー・業務エラー：更新画面にメッセージを出す |

---

## 実践課題（演習）

完成版のコードは、[`reference-app/final`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/final)（Day19 まで終えた形）です。今日の時点の形は、解答ページに載せています。

> **今日の作業の大半は、演習3〜6です。** 演習1・2はその準備、演習7・8は、できあがったアプリを動かして確かめる演習です。演習3〜6では、Repository → Service → Controller・画面の順に、コードとテストを書き換えます。中でも演習6は、直すファイルがいちばん多い演習です。
>
> 演習3で Repository のメソッドを変えると、それを使う Service・Controller・テストに、**演習6の③（`TodoController.java`）が終わるまで赤い印（コンパイルエラー）が残ります**。演習3〜5の終わりに赤い印が残っていても、間違えたわけではないので、そのまま次の演習へ進んでください。
>
> **テストを初めて動かすのは、演習6の最後です。** 演習3〜6で書いたコードを、演習6の「動かし方」でまとめて確かめます。一度で全部通らなくても、おかしくありません。どこを見直せばよいかは、そのすぐ下の「テストが通らないとき」にまとめています。

### 演習1: メッセージをファイルに移す（難易度：基本）

#### 課題

**① `ApplicationContextConfig.java`（`src/main/java/com/example/todo/config/app/`）**

`messageSource` メソッドに、メッセージファイルを UTF-8 で読む設定を足します（Day16 までに足してある場合は、そのままで構いません）。

```java
    @Bean
    public MessageSource messageSource() {
        ResourceBundleMessageSource bean = new ResourceBundleMessageSource();
        bean.setBasenames("i18n/application-messages");
        // TODO: メッセージファイルを UTF-8 で読む設定を足す（setDefaultEncoding）
        return bean;
    }
```

**② `src/main/resources/i18n/application-messages.properties`**

ファイルの最後に、次を足します。`// TODO:` の部分は、統一仕様の「5.6 メッセージ」の表を見て埋めてください（今日使うのは、`i.td.todo.0001`〜`0004`、`e.td.todo.5001`・`8001`・`8002`・`8004` の8つです）。

```properties
# ---------------------------------------------------------------------------
# ToDoアプリのメッセージ（Day17。アカウントのものは Day19。コードの付け方は統一仕様の 5.6 を参照）
# ---------------------------------------------------------------------------
i.td.todo.0001 = ToDoを作成しました。
# TODO: i.td.todo.0002（完了）、0003（削除）、0004（更新）
e.td.todo.5001 = ToDoが見つかりません。（ID：{0}）
# TODO: e.td.todo.8001（未完了の上限。{0} に上限の件数が入る）、8002（完了済み）、8004（楽観ロック）

# ---------------------------------------------------------------------------
# 入力チェックのメッセージ
# {0} には項目名が入る（下の「項目名」で定義）。{1}以降にはアノテーションの属性値が
# 属性名のアルファベット順に入る（@Size なら {1}=max、{2}=min）。
# ---------------------------------------------------------------------------
NotNull = {0}を入力してください。
NotEmpty = {0}を入力してください。
NotBlank = {0}を入力してください。
Size.todoForm.todoTitle = {0}は{2}〜{1}文字で入力してください。
# TODO: Size.todoForm.todoDescription（説明は1000文字以内。「{0}は{1}文字以内で入力してください。」）

# 項目名（エラーメッセージの {0} に入る）
todoTitle = タイトル
# TODO: todoDescription の項目名「説明」
```

> 演習5・6で、Service と Controller の `ResultMessage.fromText(…)` を、すべてコードを使う `add(コード)` に書き換えます。

### 演習2: テーブルを変える（難易度：基本）

#### 課題

1. **移行の前に、引き継がれたことを確かめるための ToDo を1件作ります。** Day16 の演習1で `schema.sql` を実行したので、今は ToDo が1件もないかもしれません。アプリを起動して `demo` でログインし、タイトル「移行前のToDo」の ToDo を作成してください（演習1でメッセージファイルを変えただけなので、アプリは Day16 と同じように動きます）。アプリを起動できないときは、次の SQL で入れても構いません。

   ```sql
   INSERT INTO todo (todo_id, todo_title, finished, created_at)
   VALUES ('before-day17', '移行前のToDo', false, CURRENT_TIMESTAMP);
   ```

   作ったら、アプリを止めておきます。
2. 統一仕様の「5.4 データベース」にある「Day17 のテーブル変更」の SQL を、`src/main/resources/database/migration-day17.sql` として保存します。
3. Day12 と同じ方法で、`todo` ユーザーで実行します。

   ```
   psql -h localhost -U todo -d todo -f src/main/resources/database/migration-day17.sql
   ```

4. `schema.sql` も、統一仕様の「5.4 データベース」の完成形の `todo` テーブル（`username`・`todo_description`・`version` と外部キー、インデックス入り）に書き換えます。これからテーブルを作り直すときは、`schema.sql` → `data.sql` を実行すれば、今日の形になります。
5. 次の SQL で、手順1で作った「移行前のToDo」が残っていて、`username` が `demo`、`version` が 1、`todo_description` が空（`NULL`）になっていることを確かめます。

```sql
SELECT todo_title, username, version, todo_description FROM todo WHERE todo_title = '移行前のToDo';
```

   1行も出てこないときは、移行の前に ToDo がなかったか、移行の SQL がエラーで取り消されています。ここで原因を確かめておくと、後の演習でうまく動かないときに、データの問題かコードの問題かを切り分けやすくなります。

#### 実装ヒント

1. 移行の SQL は、`BEGIN` 〜 `COMMIT` の1つのトランザクションです。途中でエラーになったら何も変わらないので、原因を直してからもう一度実行できます。
2. `schema.sql` で作り直すと、それまでの ToDo は消えます。1周目のデータを残したいときは、`migration-day17.sql` を使います。

### 演習3: Model と Repository（難易度：基本）

#### 課題

**① `Todo.java`**：次のフィールド・メソッドを足します（ゲッター・セッターも作る）。

```java
    /** 画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd HH:mm")      // TODO: createdAt に、このアノテーションを付ける
    private LocalDateTime createdAt;

    // TODO: 持ち主のユーザー名 username（String）、説明 todoDescription（String）、
    //       楽観ロック用のバージョン番号 version（int）を足し、ゲッターとセッターを作る

    /** この ToDo の持ち主が username かどうか（B03 のチェックに使う）。 */
    public boolean isOwnedBy(String username) {
        // TODO: 持ち主が null でなく、引数の username と同じなら true
        return false;
    }
```

`@DateTimeFormat` は `org.springframework.format.annotation.DateTimeFormat` です。

**② `TodoRepository.java`**：次のように変えます。

```java
    // TODO: findAll() を消して、代わりに「自分のToDoを新しい順に全件取得する」メソッドを宣言する
    List<Todo> findAllByUsername(String username);

    // TODO: countByFinished(boolean) を消して、代わりに「ユーザーごとに数える」メソッドを宣言する。
    //       引数が2つあるので、XML で名前で参照できるよう @Param を付ける（org.apache.ibatis.annotations.Param）
    long countByUsernameAndFinished(@Param("username") String username,
            @Param("finished") boolean finished);
```

`findById`・`create`・`update`・`delete` はそのままです（中の SQL は XML で直します）。

**③ `TodoRepository.xml`**：次のように変えます。

- `resultMap` に、`username`・`todo_description`・`version` の3つの対応を足す
- `SELECT` する列が何か所にも出てくるので、`<sql id="selectColumns">` に7つの列をまとめ、`<include refid="selectColumns" />` で使う
- `findAll` を消し、`findAllByUsername`（`WHERE username = #{username}`、並び順は今までと同じ）を作る
- `create`：`username`・`todo_description` も登録し、`version` は `1` を入れる
- `update`：「3.2 楽観ロック」の SQL にする
- `countByFinished` を消し、`countByUsernameAndFinished`（`WHERE username = #{username} AND finished = #{finished}`）を作る

**④ `AccountRepository.java` と XML**：アカウントを登録する `create(Account account)` を足します（`INSERT INTO account …`）。今日はテストで「2人目のユーザー」を作るのに使い、Day19 ではアカウント登録画面から使います。

### 演習4: テスト用のデータを作る部品（難易度：基本）

#### 課題

「他人の ToDo は扱えない」ことを確かめるには、テストの中で別のユーザーと、そのユーザーの ToDo を作る必要があります。何度も書くことになるので、テスト用のデータを作るクラスを用意します。`src/test/java` の `com.example.todo.domain.repository` パッケージに作ってください（完成版です）。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TestData.java</summary>

```java
package com.example.todo.domain.repository;

import java.time.LocalDateTime;
import java.util.UUID;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * テスト用のデータを登録する。テストは @Transactional でロールバックするので、データベースには残らない。
 */
public final class TestData {

    private TestData() {
    }

    public static Account account(AccountRepository repository, String username) {
        Account account = new Account();
        account.setUsername(username);
        account.setPassword("{pbkdf2}dummy");
        account.setFirstName("First");
        account.setLastName("Last");
        repository.create(account);
        return account;
    }

    public static Todo todo(TodoRepository repository, String username, String title, boolean finished,
            LocalDateTime createdAt) {
        Todo todo = new Todo();
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setUsername(username);
        todo.setTodoTitle(title);
        todo.setFinished(finished);
        todo.setCreatedAt(createdAt);
        todo.setVersion(1); // create は version=1 で登録する
        repository.create(todo);
        return todo;
    }
}
```

</details>
</div>

`TodoRepositoryTest` を、`TestData` を使う形に書き換えてください。`@BeforeEach` で `repo_me` と `repo_other` の2つのアカウントを作り、次の6つのテストにします（解答ページに完成形があります）。

| テスト | 確かめること |
|---|---|
| `createしたToDoをfindByIdで取得できる` | 登録した値（持ち主、`version` = 1 を含む）が取り出せる |
| `自分のToDoだけを新しい順に取得できる` | `findAllByUsername` が、他人の ToDo を含まず、新しい順に返す |
| `ユーザーごとに未完了の件数を数えられる` | 他人の ToDo を数えない |
| `バージョンが一致すれば更新でき_バージョンが1増える` | 更新後の `version` が 2 |
| `バージョンが古ければ更新されない_楽観ロック` | 同じ ToDo を2回読み、1回目で更新したあと、2回目（古い `version`）の更新が `false` になり、内容が変わらない |
| `削除できる` | 削除後は見つからない |

> 1周目の `@BeforeEach` の `DELETE FROM todo` は要らなくなります。テストのデータは、テストの中で作ったユーザー（`repo_me`）のものだけを見るからです。

続けて、演習3の④で足した `AccountRepository` の `create` のテストも作ります。`src/test/java` に `com.example.todo.domain.repository.account` パッケージを作り、その中に `AccountRepositoryTest` を作ってください。クラスに付けるアノテーションは `TodoRepositoryTest` と同じです。アカウントを登録するときは、`TestData` の `account` を使います（解答ページに完成形があります）。

| テスト | 確かめること |
|---|---|
| `初期データのdemoユーザーを取得できる` | `demo` の名前が `Taro` で、パスワードが `{pbkdf2}` で始まる |
| `登録したアカウントを取得できる` | 登録する前は見つからず、登録したあとは見つかる |
| `同じユーザー名は登録できない` | 同じユーザー名で2回登録すると、2回目が `DuplicateKeyException`（`org.springframework.dao` パッケージ）になる |

### 演習5: Service（難易度：応用）

#### 課題

`TodoService` と `TodoServiceImpl` を、次のように変えてください。

```java
public interface TodoService {

    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え）。 */
    List<Todo> findAll(String username);

    /** Day17：自分のものでなければ ResourceNotFoundException（B03）。 */
    Todo findOne(String todoId, String username);

    /** Todoチュートリアル：B01。 */
    Todo create(Todo todo);

    /** Day17：B03、B05。 */
    Todo update(Todo todo);

    /** Todoチュートリアル：B02（Day17 から B03 も）。 */
    Todo finish(String todoId, String username);

    /** Todoチュートリアル（Day17 から B03 も）。 */
    void delete(String todoId, String username);
}
```

```java
@Service
@Transactional
public class TodoServiceImpl implements TodoService {

    /** 業務ルール B01：未完了のToDoの上限。 */
    static final long MAX_UNFINISHED_COUNT = 5;

    private final TodoRepository todoRepository;

    public TodoServiceImpl(TodoRepository todoRepository) {
        this.todoRepository = todoRepository;
    }

    @Override
    @Transactional(readOnly = true)
    public List<Todo> findAll(String username) {
        // TODO: Repository の findAllByUsername の結果を返す
        return null;
    }

    @Override
    @Transactional(readOnly = true)
    public Todo findOne(String todoId, String username) {
        // TODO: ID で探し、持ち主が username でなければ「見つからない」と同じ扱いにする（B03）。
        //       Optional の filter と orElseThrow を使い、ResourceNotFoundException を投げる。
        //       メッセージは ResultMessages.error().add("e.td.todo.5001", todoId)
        return null;
    }

    @Override
    public Todo create(Todo todo) {
        checkUnfinishedCount(todo.getUsername());

        todo.setTodoId(UUID.randomUUID().toString());
        todo.setCreatedAt(LocalDateTime.now());
        todo.setFinished(false);
        // TODO: version を 1 にする
        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo update(Todo todo) {
        // TODO: findOne で今の ToDo を取り出し（B03）、タイトルと説明を画面の値に変える。
        //       version は「画面を開いたときの値」（todo.getVersion()）を入れる。最後に save で更新して返す
        return null;
    }

    @Override
    public Todo finish(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        if (todo.isFinished()) {
            // TODO: メッセージをコード（e.td.todo.8002）に変える
            throw new BusinessException(ResultMessages.error().add(
                    ResultMessage.fromText("[E002] The requested Todo is already finished. (id=" + todoId + ")")));
        }
        todo.setFinished(true);
        return save(todo);
    }

    @Override
    public void delete(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        todoRepository.delete(todo);
    }

    /** 業務ルール B01 のチェック。Day17 から、ユーザーごとに数える。 */
    private void checkUnfinishedCount(String username) {
        // TODO: countByUsernameAndFinished で数え、上限以上なら BusinessException（e.td.todo.8001、引数は MAX_UNFINISHED_COUNT）
    }

    /** 更新して、楽観ロックに失敗したら業務エラーにする（B05）。 */
    private Todo save(Todo todo) {
        // TODO: Repository の update が false なら BusinessException（e.td.todo.8004）を投げる。
        //       成功したら、todo の version を1増やして返す（データベースの version と同じ値にそろえる）
        return null;
    }
}
```

#### 実装ヒント

1. 1周目の `finish` は、`todo.setFinished(true)` のあと `todoRepository.update(todo)` を呼んでいました。今日からは `save(todo)` を通すので、完了するときも `WHERE version = …` で確かめます。ただし、**更新画面とは、比べる `version` が違います。**
   - 更新（`update`）：更新画面を **開いたとき** の `version`（画面の隠し項目から送られてくる）と比べる。画面を開いてから送信するまでに、ほかの画面で更新されていれば失敗する。
   - 完了（`finish`）：一覧の Finish ボタンは `version` を送らないので、Service が `findOne` で **読み込んだとき** の `version` と比べる。失敗するのは、読み込んでから `UPDATE` するまでの短い間に、ほかのリクエストが同じ ToDo を更新した場合だけで、一覧を開いたあとにほかの画面で更新されていても、完了にはできる。

   完了は「完了にする」だけの操作で、`UPDATE` するタイトルや説明は直前に読み込んだ最新の値なので、ほかの画面の変更を消してしまうことはありません。そのため、画面を開いた時点の `version` までは比べていません。
2. `findOne` を `public` にしたのは、Controller の更新画面（`updateForm`）でも、持ち主のチェック付きで ToDo を取り出すためです。

**テスト：`TodoServiceImplTest`**

1周目のテストを、次の9個のテストにします（解答ページに完成形があります）。モックの `todo` を作る `private` メソッドには、`username` と `version` も設定します。

| テスト | 確かめること |
|---|---|
| `findOne_自分のToDoなら取得できる` | 自分の ToDo が返る |
| `findOne_他人のToDoは見つからない扱いになる_B03` | `ResourceNotFoundException` |
| `create_未完了が4件なら作成できる` | ID・作成日時・未完了・`version` = 1・持ち主が入り、`create` が呼ばれる |
| `create_未完了が5件なら作成できない_B01` | 業務エラーのコードが `e.td.todo.8001`、`create` は呼ばれない |
| `update_成功するとバージョンが1増える` | 画面の `version` が 3 なら、戻り値の `version` が 4 |
| `update_バージョンが合わなければ業務エラー_B05` | `update` が `false` を返すと、コード `e.td.todo.8004` |
| `finish_未完了なら完了にできる` | 完了になる |
| `finish_完了済みなら業務エラー_B02` | コード `e.td.todo.8002` |
| `delete_他人のToDoは削除できない_B03` | `ResourceNotFoundException`、`delete` は呼ばれない |

メッセージのコードは、`e.getResultMessages().getList().get(0).getCode()` で取り出せます。**文言ではなくコードで比べる** ので、メッセージファイルの文言を直してもテストは壊れません。

### 演習6: Controller と画面（難易度：応用）

#### 課題

**① `TodoForm.java`**

- 更新のときだけチェックするグループ `TodoUpdate` を足し、`todoId`（空でない）・`todoTitle`（`@NotNull`、1〜30文字）のチェックを、更新のときにも行うようにする
- 説明 `todoDescription`（作成・更新のとき、1000文字以内）と、`version`（`Integer`。更新のとき `@NotNull`）を足す

**② `TodoMapper.java`**：`Todo` に増えた `username` は画面から受け取らないので、`@Mapping(target = "username", ignore = true)` を足します。

**③ `TodoController.java`**

```java
    /** Day17：ログイン中のユーザーのToDoだけを表示する。 */
    @GetMapping("list")
    public String list(@AuthenticationPrincipal AccountUserDetails userDetails, Model model) {
        // TODO: todoService.findAll(ログイン中のユーザー名) を Model に "todos" で入れ、一覧を表示する
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return list(userDetails, model);
    }
```

- `create`・`finish`・`delete` の引数に `@AuthenticationPrincipal AccountUserDetails userDetails` を足します。
  - `create`：`beanMapper.map(todoForm)` で作った `Todo` に、`todo.setUsername(userDetails.getUsername())` で持ち主を入れる
  - `finish`・`delete`：Service に `userDetails.getUsername()` も渡す
  - エラーのときは `return showListAgain(userDetails, model);`
  - `delete` の `try` 〜 `catch (BusinessException e)` は消して、`todoService.delete` の呼び出しだけを残す。Service の `delete` が投げるのは `ResourceNotFoundException` だけで、これは Controller で `catch` せず、共通の設定が 404 の画面にする（Day15）。残しても動きは変わらない
  - 成功メッセージは `ResultMessages.success().add("i.td.todo.0001")` のように **コード** に変える
- 更新画面を表示する `updateForm` と、更新する `update` を足します。`updateForm` の `@RequestParam("todoId") String todoId` は、URL の `?todoId=…` の値を、引数で受け取る書き方です。

```java
    /** Day17：更新画面を表示する。 */
    @GetMapping("updateForm")
    public String updateForm(@AuthenticationPrincipal AccountUserDetails userDetails,
            @RequestParam("todoId") String todoId, Model model) {
        // TODO: todoService.findOne で ToDo を取り出し（他人のものなら 404 になる）、
        //       新しい TodoForm に ID・タイトル・説明・version を入れて Model に入れ、todo/updateForm を表示する
        return "todo/updateForm";
    }

    /** Day17：ToDoを更新する。 */
    @PostMapping("update")
    public String update(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUpdate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        // TODO: 入力エラーなら更新画面をもう一度表示する（"todo/updateForm"）
        // TODO: Form を Todo に詰め替えて持ち主を入れ、todoService.update を呼ぶ。
        //       業務エラー（楽観ロック）なら、メッセージを Model に入れて更新画面を表示する
        // TODO: 成功したら i.td.todo.0004 をフラッシュ属性に入れて、一覧へリダイレクトする
        return "redirect:/todo/list";
    }
```

新しく使う import は、次の5つです。`findAll` の戻り値が `Collection` から `List` に変わったので、`java.util.Collection` の代わりに `java.util.List` を使います。

```java
import java.util.List;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.RequestParam;

import com.example.todo.app.todo.TodoForm.TodoUpdate;
import com.example.todo.domain.service.userdetails.AccountUserDetails;
```

**④ `styles.css` と `todo/list.jsp`**

- 画面の見た目の指定を、ほかの画面からも使えるように、`list.jsp` から `styles.css` に移す。`src/main/webapp/resources/app/css/styles.css` の **最後に** 次の内容を足し、`list.jsp` の `<style>` から `</style>` までを消す（`.pagination` は Day18 のページ切り替えで使う）

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：styles.css の最後に足す内容</summary>

```css
/* ---- ToDoアプリで追加したスタイル ---- */
.header { margin-bottom: 20px; }
.header .app-name { font-weight: 700; margin-right: 20px; }
.header .login-user { margin-right: 10px; }
form.inline { display: inline; margin: 0; }
.alert { padding: 8px 12px; margin-bottom: 20px; border: 1px solid; }
.alert-error, .alert-danger { color: #a94442; border-color: #ebccd1; background: #f2dede; }
.alert-success { color: #3c763d; border-color: #d6e9c6; background: #dff0d8; }
.text-error { color: #a94442; }
.note { font-size: 12px; color: #999; }
.strike { text-decoration: line-through; }
.pagination { list-style: none; padding: 0; }
.pagination li { display: inline; margin-right: 6px; }
```

</details>
</div>

- `list.jsp` の `<body>` から `</body>` までを、次の雛形に置き換えて、`TODO` を埋める。1周目の `list.jsp` にある作成・Finish・Delete のフォームは、書き写して使えるので、置き換える前の内容を別のファイルに控えておく

```jsp
<body>
    <div id="wrapper">
        <h1>Todo List</h1>

        <%-- 処理結果のメッセージ（成功・業務エラー）を表示する --%>
        <t:messagesPanel />

        <%-- 作成フォーム --%>
        <div id="todoForm">
            <form:form action="${pageContext.request.contextPath}/todo/create" method="post" modelAttribute="todoForm">
                <table>
                    <tr>
                        <th><form:label path="todoTitle">タイトル</form:label></th>
                        <td>
                            <%-- TODO: todoTitle の入力欄（size="40"）と、入力エラーのメッセージ（cssClass="text-error" element="div"）を置く --%>
                        </td>
                    </tr>
                    <%-- TODO: 上と同じ形で、説明（todoDescription）の行を足す。入力欄は form:textarea を使う --%>
                </table>
                <form:button>Create Todo</form:button>
            </form:form>
        </div>
        <hr />

        <div id="todoList">
            <c:choose>
                <%-- TODO: todos が空のときは「ToDoはありません。」と表示する（c:when） --%>
                <c:otherwise>
                    <table class="todo-list">
                        <tr>
                            <th>タイトル</th>
                            <th>説明</th>
                            <th>作成日時</th>
                            <th>操作</th>
                        </tr>
                        <c:forEach items="${todos}" var="todo">
                            <tr>
                                <%-- TODO: タイトルの列。完了済みなら、td の class を strike にする（取り消し線） --%>
                                <%-- TODO: 説明の列 --%>
                                <%-- TODO: 作成日時の列 --%>
                                <td>
                                    <%-- TODO: 更新画面を開く「Edit」のリンク --%>
                                    <%-- TODO: 未完了のときだけ、1周目と同じ「Finish」のフォームを表示する（c:if） --%>
                                    <%-- TODO: 1周目と同じ「Delete」のフォーム --%>
                                </td>
                            </tr>
                        </c:forEach>
                    </table>
                </c:otherwise>
            </c:choose>
        </div>
        <p><a href="${pageContext.request.contextPath}/">Home</a></p>
    </div>
</body>
```

雛形を埋めるときに使う書き方は、次のとおりです。

| 書くもの | 書き方 |
|---|---|
| 入力欄の名前 | `<form:label path="todoTitle">タイトル</form:label>`。HTML の `<label>` になり、文字をクリックすると、同じ `path` の入力欄にカーソルが移る |
| 説明の入力欄 | `<form:textarea path="todoDescription" rows="2" cols="40" />`。複数行を入力できる |
| ToDo が1件もないときの条件 | `<c:when test="${empty todos}">`。`empty` は、一覧が空なら true になる |
| 完了済みのときだけ付ける class | `class="${todo.finished ? 'strike' : ''}"` |
| 未完了のときだけ表示する | `<c:if test="${!todo.finished}">` 〜 `</c:if>` |
| タイトルと説明 | 1周目のタイトルと同じく、`f:h()` でエスケープする。説明も利用者が入力した値なので、忘れずに囲む |
| 作成日時 | `<spring:eval expression="todo.createdAt" />`。`Todo` の `@DateTimeFormat` の形式で表示され、HTML エスケープもされる |
| Edit のリンク先 | `${pageContext.request.contextPath}/todo/updateForm?todoId=${f:u(todo.todoId)}`。`f:u()` は URL に入れる値をエンコードする |

**⑤ `todo/updateForm.jsp`（新しく作る）**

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
            <%-- TODO: list.jsp の作成フォームと同じ形の table で、タイトルの入力欄と説明の入力欄（textarea。rows は 5）、それぞれのエラーメッセージを置く --%>

            <%-- TODO: どのToDoを更新するか（todoId）と、楽観ロック用のバージョン番号（version）を hidden で送り返す --%>
            <form:button>Update</form:button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/list">一覧に戻る</a></p>
    </div>
</body>
</html>
```

**⑥ テスト：`TodoControllerTest`**

`TestData` で `web_me` と `web_other` のアカウントを作り、`loginAs(アカウント)` でログインした状態にする形に書き換えます。次の9つのテストにします（解答ページに完成形があります）。

| テスト | 1周目から | 確かめること |
|---|---|---|
| `作成すると一覧に表示される` | 残す（持ち主の確認を足す） | 一覧に1件表示され、持ち主（`getUsername()`）が `web_me` になっている |
| `未完了が5件あると作成できない_B01` | 残す | 6件目で業務エラーになる |
| `完了にできる` | 残す（名前を変える） | 完了になる。完了済みのときの確認（B02）は、`TodoServiceImplTest` にあるので消してよい |
| `削除できる` | 残す | 削除後は見つからない |
| `CSRFトークンがないPOSTは受け付けない` | 残す | 403 になる |
| `タイトルが空なら作成できない` | 足す | `todoTitle` を送らない（`null` になる）と、`NotNull` の入力エラーになる |
| `更新できる_古いバージョンでは更新できない_B05` | 足す | 更新できる。同じ画面（`version` = 1）からもう一度送ると、楽観ロックでエラーになる |
| `一覧には自分のToDoだけが表示される_B03` | 足す | 他人の ToDo が一覧に入らない |
| `他人のToDoは表示も削除もできない_B03` | 足す | 他人の ToDo の更新画面と削除が、どちらも 404 になる |

1周目の `タイトルが31文字だと作成できない` と `存在しないToDoを削除しようとすると404` は消します。

**1周目から残す5つの直し方**

- `.with(demo())` を、すべて `.with(loginAs(me))` に変えます。`todosOnList` メソッドの中も同じです。
- 未完了が5件・完了・削除の3つは、`/todo/create` へ POST して ToDo を作っていたところを、`TestData` の `todo` で登録する形に変えます（書き方は、下の雛形の「更新できる」のテストと同じ）。ID は、一覧から取り出さずに、戻り値の `getTodoId()` を使います。未完了が5件のテストの最後にある `assertEquals(5, todosOnList().size());` は消します。
- `todosOnList` を使うのは、「作成すると」と「一覧には自分の」の2つのテストだけになります。Day18 で一覧の Model の中身を変えるときに、直すテストが少なくて済みます。解答例では、このメソッドを使わず、同じ処理を2つのテストの中に直接書いています。確かめることは同じなので、どちらの形でも構いません。
- `demo()`、`accountSharedService`、`jdbcTemplate` は消します。`DELETE FROM todo` が要らなくなった理由は、演習4の `TodoRepositoryTest` と同じです。

**クラスの先頭と、足す4つの雛形**

```java
class TodoControllerTest extends WebTestSupport {

    @Autowired
    AccountRepository accountRepository;

    @Autowired
    TodoRepository todoRepository;

    /** ログインするアカウント（web_me）。 */
    Account me;

    @BeforeEach
    void setUp() {
        // TODO: TestData の account で web_me と web_other を作り、web_me の戻り値を me に入れる
    }

    /** 指定したアカウントでログインしている状態にする。 */
    RequestPostProcessor loginAs(Account account) {
        return user(new AccountUserDetails(account));
    }

    // （ここに、1周目から残す5つのテストと todosOnList を置く）

    @Test
    void タイトルが空なら作成できない() throws Exception {
        // TODO: todoTitle を付けずに /todo/create へ POST する。
        //       todo/list が表示され、todoTitle の入力エラーのコードが NotNull になることを確かめる
        //       （1周目の「タイトルが31文字だと作成できない」と同じ attributeHasFieldErrorCode を使う）
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 更新できる_古いバージョンでは更新できない_B05() throws Exception {
        // TestData の todo で、ToDo を直接データベースに登録する（version は 1）
        Todo todo = todo(todoRepository, "web_me", "変更前", false, LocalDateTime.now());

        // TODO: /todo/updateForm に todoId を付けて GET すると、todo/updateForm が表示される
        // TODO: /todo/update に todoId・todoTitle・version（"1"）を POST すると、/todo/list へリダイレクトし、
        //       findById で取り出したタイトルが変わっている
        // TODO: もう一度 version に "1" を付けて POST すると、todo/updateForm が表示され、
        //       Model に resultMessages（業務エラーのメッセージ）がある
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 一覧には自分のToDoだけが表示される_B03() throws Exception {
        // TODO: web_me と web_other の ToDo を1件ずつ登録する
        // TODO: 一覧の todos が1件だけで、web_me の ToDo であることを確かめる（todosOnList を使う）
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 他人のToDoは表示も削除もできない_B03() throws Exception {
        // TODO: web_other の ToDo を1件登録する
        // TODO: me でログインし、その ToDo の /todo/updateForm（GET）と /todo/delete（POST）が、どちらも 404 になることを確かめる
        // TODO: その ToDo が、データベースに残っていることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
}
```

足す import は、次のとおりです。`fail` は、4つとも書き終えたら消します。

```java
import static com.example.todo.domain.repository.TestData.account;
import static com.example.todo.domain.repository.TestData.todo;
import static org.junit.jupiter.api.Assertions.fail;

import java.time.LocalDateTime;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;
```

> `todo(todoRepository, …)` は `TestData` の `todo` メソッドです。`import static` で取り込んだので、`TestData.` を付けずに呼べます。変数の名前も `todo` ですが、`(` が続くかどうかで区別されるので、同時に使えます。

#### 動かし方

`（リポジトリ）\todo` フォルダで `mvn test` を実行し、`Tests run: 33, Failures: 0, Errors: 0` になれば成功です（`AccountRepositoryTest` 3・`TodoRepositoryTest` 6・`TodoServiceImplTest` 9・`TodoControllerTest` 9・`LoginTest` 5・`AccountControllerTest` 1）。

#### テストが通らないとき

演習1〜6のファイルを、最初から全部見直す必要はありません。次の順番で進めると、見直すファイルを絞れます。

**手順1：コンパイルエラーをなくす**

`mvn test` の結果に `COMPILATION ERROR` と出たら、テストはまだ1つも動いていません。`[ERROR]` の行に出ているファイル名と行番号を見て、次の順番で直します。

1. Model と Repository（演習3）：`Todo.java`、`TodoRepository.java`、`AccountRepository.java`
2. Service（演習5）：`TodoService.java`、`TodoServiceImpl.java`
3. Controller（演習6の①〜③）：`TodoForm.java`、`TodoMapper.java`、`TodoController.java`
4. テスト（演習4、演習5、演習6の⑥）：`TestData.java` と、各テスト

下の層から直すのは、上の層が、下の層のメソッドを呼んでいるからです。たとえば、Repository のメソッド名を書き間違えると、正しく書いた Service の方にもエラーが出ます。

> `src/main/java` にエラーが残っている間は、`mvn test` の結果に、テストのコードのエラーは出ません。`src/main/java` を直したあとに、テストのエラーが新しく出てきても、直し方を間違えたわけではありません。続けて、4 のテストを直してください。

**手順2：テストクラスを、下の層から1つずつ通す**

コンパイルエラーがなくなったら、テストクラスを1つずつ動かします。`-Dtest=` のあとにクラス名を書くと、そのクラスのテストだけが動きます。`（リポジトリ）\todo` フォルダで、次を上から1行ずつ実行してください。**失敗したら、そのクラスが通るまで直してから、次の行に進みます。**

```
mvn test -Dtest=AccountRepositoryTest
mvn test -Dtest=TodoRepositoryTest
mvn test -Dtest=TodoServiceImplTest
mvn test -Dtest=TodoControllerTest
```

1つのクラスだけを動かすときも、コンパイルは全部のファイルに対して行われます。そのため、手順1を先に終わらせておきます。

**手順3：失敗したクラスから、見直すファイルを決める**

上から順に通してきたなら、見直すのは、主に次の表のファイルです。テストのコードの書き間違いでも失敗するので、そのテストクラスも見直します。

| 失敗したクラス | 件数 | 見直す演習 | 見直すファイル |
|---|---|---|---|
| `AccountRepositoryTest` | 3 | 演習3の④ | `AccountRepository.xml` の `create` |
| `TodoRepositoryTest` | 6 | 演習3の②・③、演習4 | `TodoRepository.xml`（SQL と、`id` がメソッド名と同じか）、`TestData.java` |
| `TodoServiceImplTest` | 9 | 演習5、演習3の① | `TodoServiceImpl.java`、`Todo.java` の `isOwnedBy` |
| `TodoControllerTest` | 9 | 演習6の①〜③、演習5 | `TodoForm.java`、`TodoController.java`、`TodoServiceImpl.java` の `findAll`（`TodoServiceImplTest` では確かめていないため） |

次のように失敗したときは、原因がほかの場所にあります。

| 失敗のしかた | 原因と、見直すところ |
|---|---|
| `AccountRepositoryTest` が3件とも失敗する | データベースへの接続か、アプリの設定の読み込みで止まっています。コンソールの `Caused by:` を見ます。`Connection to localhost:5432 refused` なら、PostgreSQL が動いていません。`SAXParseException` なら、XML のタグの閉じ忘れなどです。`TodoRepository.xml` の間違いでも、ここで失敗します |
| `AccountRepositoryTest` の `初期データのdemoユーザーを取得できる` だけが失敗する | まず、`SELECT username, password, first_name, last_name FROM account WHERE username = 'demo';` で、登録されている値を確かめます。1行も出なければ、`data.sql` を実行します（Day16 の演習1）。`data.sql` と違う値があれば、その列を `UPDATE` で直します。値が正しければ、`AccountRepository.xml` の `resultMap` と `findById` を見直します |
| `TodoRepositoryTest` が6件とも失敗し、`username` の列がないというエラーが出る | テーブルが Day16 の形のままです。演習2の `migration-day17.sql` を実行します |
| `TodoControllerTest` で `View name expected:<…> but was:<common/error/…>` と出る | 途中で例外が起きて、エラー画面になっています。コンソールを上に戻り、`level:ERROR` の行で例外の内容を確かめます |

4つとも通ったら、最後にもう一度 `mvn test` を実行し、全部で33件になることを確かめます。

> **テストで分からないこと**：JSP の書き間違いと、メッセージファイルの書き忘れは、`mvn test` では見つかりません。このテストでは JSP を表示せず、メッセージの文言も比べていないからです。この2つは、演習7でブラウザから確かめます。

### 演習7: ブラウザで動かす（難易度：基本）

#### 課題

1. `demo` でログインし、演習2で作った「移行前のToDo」が一覧に残っていることを確かめる（移行で `demo` のものとして引き継いだ）。
2. 説明付きで ToDo を作成し、メッセージが日本語（「ToDoを作成しました。」）で表示されることを確かめる。空のタイトルで作成すると「タイトルは1〜30文字で入力してください。」と表示される（ブラウザは空の文字列を送るので、`null` を調べる `@NotNull` ではなく、`@Size` のエラーになる）。
3. 「Edit」で更新画面を開き、タイトルと説明を変えて更新できることを確かめる。
4. **持ち主**：2人目のアカウントを作り（アカウント登録画面は Day19 で作るので、今日は SQL で入れる）、`demo` の ToDo が見えないことを確かめる。

```sql
-- パスワードは demo と同じ「demo」にする
INSERT INTO account SELECT 'hanako', password, 'Hanako', 'Sato' FROM account WHERE username = 'demo';
```

   `hanako` / `demo` でログインし、ToDo が1件も表示されないことを確かめる。さらに、`demo` の ToDo の更新画面の URL（`demo` でログインしているときに Edit のリンクからコピーしておく）を開くと、404 の画面になることを確かめる。

### 演習8: 変更が消える場面と、守られる場面を比べる（難易度：応用） {#compare-version}

3.1節「説明だけを保存したら、タイトルはどうなる？」の操作を、自分のアプリで2回行います。1回目は、楽観ロックの条件を **わざと外して**、2回目は元に戻して行います。

#### 始める前に

- 演習7までの変更を、コミットしておきます。`git status` で `nothing to commit, working tree clean` と出れば、大丈夫です。あとで、条件を外したファイルを、コミットした状態に戻すためです。
- `demo` でログインし、未完了の ToDo を4件以下にしておきます（5件あると、新しく作れません）。
- 次の表を、メモに写します。

| 見るところ | 1回目：条件を外した | 2回目：条件を戻した |
|---|---|---|
| タブ2で保存したあとに出たメッセージ | | |
| 一覧のタイトル | | |
| 一覧の説明 | | |

#### 1回目：条件を外して動かす

1. `TodoRepository.xml` の `update` にある `AND version = #{version}` を、次のようにコメントにして保存します。ほかの行は変えません。

   ```xml
   <!-- AND version = #{version} -->
   ```

2. Tomcat を再起動します。war ファイルを Tomcat に置いて動かしている人は、Tomcat を止める → `mvn package -DskipTests` で `todo.war` を作り直す → `webapps` フォルダの `todo.war` を置き換える → Tomcat を起動する、の順に進めます（条件を外すと失敗するテストがあるので、今回だけテストを飛ばします）。起動したら、`demo` でログインします。
3. タイトルが「牛乳を買う」、説明が空の ToDo を作ります。
4. その ToDo の「Edit」を、`Ctrl`（Mac は `Command`）を押しながら2回クリックし、編集画面を2つのタブで開きます。
5. タブ1で、タイトルを「牛乳を2本買う」に変えて「Update」を押します。
6. タブ2は **再読み込みせずに**、説明に「スーパーで」と書いて「Update」を押します。
7. 一覧を見て、表の「1回目」を埋めます。3.1 で書いた予想と比べてください。

#### 2回目：条件を戻して動かす

1. `（リポジトリ）\todo` フォルダで次を実行し、`TodoRepository.xml` をコミットした状態に戻します。

   ```
   git restore src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml
   git status
   ```

   `nothing to commit, working tree clean` と出れば、戻っています。Eclipse では、プロジェクトを右クリック →「リフレッシュ」で、戻した内容を読み込みます。
2. `mvn test` を実行し、`Tests run: 33, Failures: 0, Errors: 0` になることを確かめます。条件が外れたままだと、楽観ロックを確かめる2件が失敗します。
3. Tomcat を再起動し、`demo` でログインします。war ファイルの人は、1回目の手順2と同じ順番で進めます。今度はテストを飛ばさず、`mvn package` で作り直します。
4. 1回目の ToDo を削除してから、1回目の手順3〜6と同じ操作をします。
5. 一覧を別のタブで開き、表の「2回目」を埋めます。

<details markdown="1">
<summary>表を埋めたら開く：2回目に起きたこと</summary>

{% include figure.html src="phase3/update-version.svg" alt="2つのタブがバージョン1で開く。タブ1の保存でバージョン2になる。タブ2の保存はバージョン1を条件とするため0件になり、牛乳を2本買うというタイトルが残る。" caption="同じ操作でも、タブ1が保存したタイトルは消えない" %}

タブ2の保存は止められ、タブ1で保存したタイトルが残りました。ただし、説明の「スーパーで」は、まだ保存されていません。

</details>

#### 仕上げ

1. 「スーパーで」も保存します。タブ2の「一覧に戻る」から「Edit」を開き直し、タイトルが「牛乳を2本買う」になっていることを見てから、説明を書いて「Update」を押します。**タイトルと説明の両方が残る** ことを確かめてください。
2. 次の2つを、自分の言葉で説明してください。
   - 1回目のタブ2の利用者は、タブ1の変更を消したことに、気づけるでしょうか。表のメッセージを根拠にしてください。
   - 2回目にタブ2の保存が止められたのは、なぜですか。画面が送った `version` と、データベースの `version` を使ってください。

---

## 解説と補足

### 今日変えたところ（層ごと）

| 層 | ファイル | 変更 |
|---|---|---|
| テーブル | `migration-day17.sql`、`schema.sql` | `username`・`todo_description`・`version` |
| 設定・メッセージ | `ApplicationContextConfig`、`application-messages.properties` | 日本語のメッセージ、メッセージコード |
| Model | `Todo` | 持ち主・説明・バージョン、`isOwnedBy` |
| Repository | `TodoRepository`（XML）、`AccountRepository`（XML） | ユーザーごとの一覧・件数、楽観ロックの更新、アカウントの登録 |
| Service | `TodoService`、`TodoServiceImpl` | 持ち主のチェック（B03）、更新（B05）、メッセージコード |
| アプリケーション層 | `TodoForm`、`TodoMapper`、`TodoController` | ログイン中のユーザー、更新画面 |
| 画面 | `todo/list.jsp`、`todo/updateForm.jsp`、`styles.css` | 説明・作成日時、更新画面、見た目の指定 |
| テスト | `TestData`、各テスト | 2人目のユーザー、B03・B05 |

1つの機能（持ち主、更新）を足すために、全部の層を直したことを確かめてください。

### 楽観ロックと悲観ロック

| | 楽観ロック（今日） | 悲観ロック（Day18） |
|---|---|---|
| 考え方 | 同時に更新されることはめったにない。更新するときに確かめる | 同時に更新されるかもしれない。先にロックして、ほかを待たせる |
| 方法 | `version` 列。`UPDATE … WHERE version = ?` | `SELECT … FOR UPDATE` |
| ぶつかったとき | あとの人がエラー（やり直してもらう） | あとの人が待つ |
| 向いている場面 | 画面を開いてから送信するまで時間がかかる更新 | 1回のリクエストの中で、数えてから登録するような処理 |
