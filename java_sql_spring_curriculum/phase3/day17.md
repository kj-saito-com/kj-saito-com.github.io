---
layout: default
title: "Day 17: メッセージ、既存データの移行、持ち主と行ロック"
---
# Day 17: メッセージ、既存データの移行、持ち主と行ロック

## 今日の問い

Day16 でログインできるようになりました。では、別の人の ToDo も操作できるでしょうか。今日は「誰が使っているか」（認証）に加えて、「その人に許してよい操作か」（認可）も確かめます。さらに、同じ人が2つの画面から登録しても、未完了が5件で止まるようにします。

開始前に、Day16 の変更をコミットしてください。ファイル全体を差し替える指示では、自分で追加したテストやコメントも置き換わります。差分を確認し、独自の確認項目は新しい引数に合わせて残します。

**今日の業務ルール**（[カリキュラム統一仕様](../spec.md)の「5.2 業務ルール」）

| No | ルール | 違反したとき |
|---|---|---|
| B01 | 未完了の ToDo は、**ユーザーごとに** 5件まで（今日から「ユーザーごと」に数える） | 作成できない |
| B03 | 他人の ToDo は、見る・更新・完了・削除のどれもできない | 「見つからない」（404）と同じ扱いにする |

**前提**

- Day16 の演習が終わっていること（1周目の完成）
- Day10 の行ロック（`SELECT … FOR UPDATE`）、Day11 の Cookie とセッション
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
e.hr.employee.8001 = 社員番号{0}の社員は、すでに退職しています。
```

```java
throw new BusinessException(ResultMessages.error().add("e.hr.employee.8001", employeeId));
```

これは、社員を管理するアプリの例です。

- `ResultMessages.error().add(コード)` は、`ResultMessage.fromText(…)` の代わりに **コード** でメッセージを入れる書き方です。文言に変わるのは、画面を表示するときです（下の「メッセージコードが文言に変わるまで」）。
- 文言の中に `{0}` と書いておくと、コードの後ろに渡した値（上の例では `employeeId`）が入ります。値を入れない文言なら、コードだけを渡します。

**メッセージコードが文言に変わるまで**

Service はコードを渡すだけで、文言を知りません。未完了が5件あるときに作成した場合を例に、どこで文言に変わるのかを追います。

1. **Service**：`ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT)` で、**コードと引数（5）を持つオブジェクト** を作り、`BusinessException` に入れて投げます。文言は、まだどこにもありません。
2. **Controller**：例外を受け取り、`model.addAttribute(e.getResultMessages())` で Model に入れます。名前を省略しているので、クラス名から決まる `resultMessages` という名前になります。
3. **JSP**：`<t:messagesPanel />` が、`resultMessages` という名前のオブジェクトを取り出し、コードと引数を `messageSource` に渡します。
4. **`messageSource`**（`ApplicationContextConfig` の Bean）：メッセージファイルから `e.td.todo.8001` の行を探し、`{0}` に 5 を入れて、「未完了のToDoは5件までです。…」という **文言** を返します。どのファイルを探すかは、`setBasenames("i18n/application-messages")` で決まっています。

つまり、コードとメッセージファイルが結びつくのは、3 と 4、**画面を表示するとき** です。

2 の渡し方は、場合によって変わります。3 と 4 は、どれも同じです。

| 場合 | `resultMessages` を渡すところ | 表示する画面 |
|---|---|---|
| 業務エラー（`BusinessException`） | Controller が `catch` して、Model に入れる | 一覧など、もとの画面 |
| 成功 | Controller が、フラッシュ属性に入れる。リダイレクトをまたぐため（Day15 の5節「PRG パターン」） | リダイレクト先の一覧 |
| 見つからない（`ResourceNotFoundException`） | Controller は受け取らない。`SpringMvcConfig` の `SystemExceptionResolver` が、例外から取り出して渡す | 404 のエラー画面（`common/error/resourceNotFoundError.jsp`）。この JSP にも `<t:messagesPanel />` が書いてある |

**テストは、1 でできたオブジェクトを見ています。** 演習1の⑤に出てくる `e.getResultMessages().getList().get(0).getCode()` は、次のように、外側から順に取り出しています。

| 書き方 | 返すもの |
|---|---|
| `e.getResultMessages()` | 例外に入れた `ResultMessages`（メッセージの入れ物） |
| `.getList()` | 入れ物の中の、`ResultMessage` のリスト |
| `.get(0)` | リストの1つ目の `ResultMessage` |
| `.getCode()` | そのメッセージのコード。`"e.td.todo.8001"` という文字列 |

Service のテストは、画面を表示しないので、メッセージファイルを読みません。コードだけを比べるので、文言を直しても、テストは壊れません。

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

そのために、`ApplicationContextConfig` の `messageSource` に `setDefaultEncoding("UTF-8")` を足します（演習1「メッセージコードに書き換える」の①）。足さないと、日本語を表せない昔からの文字コード（ISO-8859-1）で読まれ、画面の日本語が文字化けします。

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
| `version` | `INTEGER NOT NULL DEFAULT 1` | 楽観ロック用のバージョン番号（Day18「更新と楽観ロック」） |

1周目で作った ToDo が入っている `todo` テーブルに、いきなり `NOT NULL` の `username` 列は足せません（既存の行の値が空になるため）。統一仕様の「5.4 データベース」にある手順（`migration-day17.sql`）で、既存の ToDo を `demo` のものにしてから `NOT NULL` と外部キーを付けます。

3つの列は、持ち主の区切り（区切り2）の最初に、まとめて足します。`todo_description` と `version` を使うのは、Day18です。

### 2.2 自分の ToDo だけを扱う（B03）

- **一覧**：ログイン中のユーザーの ToDo だけを取り出します。
- **作成**：持ち主には、ログイン中のユーザー名を入れます。**画面から送られてきた値は使いません**（書き換えれば、他人の ToDo を作れてしまうため）。`TodoForm` に持ち主のフィールドを置かないのも、同じ理由です。Form に置いたフィールドには、画面に入力欄がなくても、利用者が値を送れば入ります（[Day15](day15) の3.1節「Form」）。ログイン中のユーザー名は、サーバの中のセッションにあり、利用者には書き換えられません（[Day16 の4.2節「ログイン中の人の情報は、どこにあるのか」](day16#42-ログイン中の人の情報はどこにあるのか)）。
- **更新・完了・削除**：ID で探した ToDo の持ち主が、ログイン中のユーザーと違ったら、「見つからない」（`ResourceNotFoundException`、404）と同じ扱いにします。

> **なぜ「権限がない」（403）ではなく「見つからない」（404）にするのか**：403 を返すと、「その ID の ToDo は存在する（が、あなたのものではない）」ことを教えてしまいます。他人のデータがあることすら分からないようにするのが安全です。

ログイン中のユーザーは、Controller の引数に `@AuthenticationPrincipal AccountUserDetails userDetails` と書いて受け取ります（Day16 の4.3節「ログインした人の情報を使う」）。ユーザー名は `userDetails.getUsername()` です。

**書き方の例**：`Optional` の `filter` は、Phase1 の Day5 で使った Stream の `filter` と同じ考え方で、「条件に合わなければ、空の `Optional` にする」という意味です。次の例は、ID で探したユーザーが20歳以上で、利用中のときだけ、メールアドレスを取り出します。

```java
String email = userRepository.findById(userId)
        .filter(user -> user.getAge() >= 20 && user.isActive())
        .map(User::getEmail)
        .orElse("（連絡先なし）");
```

ID に合うユーザーがいないときも、条件に合わないときも、同じ「（連絡先なし）」になります。空のときに例外を投げる `orElseThrow` は、Day14 の `findOne` で使いました。

## 3. 未完了を5件までに保つ

### 3.1 Day14 の6件を、5件で止める：行ロック（B01）

Day14 では、A も B も「4件」と数えてから登録したので、6件になりました。B が数えるのを、**A の登録が確定するまで待たせる** ことができれば、B は「5件」と数えて、作成をやめられます。

そこで、未完了の件数を数える **前に**、自分の `account` の行をロックします。Day10 で使った、読む行をロックする `SELECT` です（**悲観ロック**）。

{% include figure.html src="phase3/count-lock.svg" alt="未完了が4件ある。Aがaccountのdemoの行をロックし、4件と数える。Bも同じ行をロックしようとして待つ。Aが登録して確定し、5件になる。ロックが外れてBが進み、5件と数えるので、作成しない。" caption="数える前に同じ行をロックすると、あとの処理は、先の登録を数えられる" %}

- 同じユーザーの処理は、ロックで1つずつ順番に進むので、必ず相手の作成を数えたうえで判定できます。
- 別のユーザーは別の行をロックするので、お互いを待たせません。
- ロックは、トランザクション（Service のメソッド）が終わるとき（コミットかロールバック）に外れます。`@Transactional` が付いていないと、`SELECT` が終わった瞬間にロックが外れてしまい、意味がありません。

> なぜ `todo` ではなく `account` の行をロックするのか：「未完了の件数」は複数の `todo` の行にまたがる値で、まだ存在しない行（これから作る ToDo）はロックできません。「このユーザーの未完了を増やす処理は、このユーザーの `account` の行を先にロックする」と決めておくと、同じユーザーの処理を1つずつにできます。

## 実践課題（演習）

完成版のコードは、[`reference-app/final`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/final)（Day19 まで終えた形）です。今日の時点の形は、区切りごとに、解答ページに載せています。

> **自分で書くのは `TODO` の部分です。** 今日の狙いは、持ち主のチェック（B03）、行ロック（B01）と、それを確かめるテストです。それ以外の部分は、「貼り付け用」として完成したコードを渡します。貼り付ける前に、「どこが今日の変更で、何のためか」を読んでください。

| 区切り | 演習 | 終わったときの `mvn test` |
|---|---|---|
| 1 メッセージをファイルに移す | 演習1 | 25件 |
| 2 ToDo の持ち主 | 演習2・3・4 | 30件 |
| 3 行ロック | 演習5 | 31件 |

- 演習の途中にも「ここまでの確認」を置いています。**失敗したら、次へ進む前に直してください。** 見直すファイルが少ないうちに直せます。どこを見直すかは、「テストが通らないとき」にまとめています。
- 区切りが終わるたびにコミットしておくと、次の区切りで分からなくなったときに、動いていた状態へ戻れます。
- 同じファイルを、区切りごとに何度か直します。2回目からは、足す部分だけを示します。
- `mvn` のコマンドは、どれも `（リポジトリ）\todo` フォルダで、PostgreSQL を動かした状態で実行します。
- `mvn test` は全部のテストを、`mvn test -Dtest=クラス名` は **そのクラスのテストだけ** を動かします。クラスを指定したときは、件数が上の表より少なくて正しい状態です（[Day13](day13) の1.5節「テストの動かし方」）。

> **ブラウザで確かめる前に、直したコードをアプリに反映してください。** `mvn test` が成功しても、動いているアプリは、起動したときのコードのままです。
>
> - Eclipse から動かしている人：Tomcat を再起動します。
> - war ファイルを Tomcat に置いて動かしている人：Tomcat を止める → `mvn package` で `todo.war` を作り直す → `webapps` フォルダの `todo.war` を置き換える → Tomcat を起動する、の順に進めます。再起動するだけでは、前の区切りの画面のままです。

## 区切り1：メッセージをファイルに移す

### 演習1: メッセージコードに書き換える（難易度：基本）

#### 課題

**① `ApplicationContextConfig.java`（`src/main/java/com/example/todo/config/app/`）**：`messageSource` メソッドを、次の形にします。今日の変更は、メッセージファイルを UTF-8 で読む `setDefaultEncoding` の行です。日本語の文言が文字化けしないようにします（Day16 までに足してある場合は、そのままで構いません）。

```java
    /**
     * Configure {@link MessageSource} bean.
     * @return Bean of configured {@link ResourceBundleMessageSource}
     */
    @Bean("messageSource")
    public MessageSource messageSource() {
        ResourceBundleMessageSource bean = new ResourceBundleMessageSource();
        bean.setBasenames("i18n/application-messages");
        // メッセージファイルは UTF-8 で書く（日本語をそのまま書けるようにする）
        bean.setDefaultEncoding("UTF-8");
        return bean;
    }
```

**② `src/main/resources/i18n/application-messages.properties`**：ファイルの **最後に**、次を足します。今日使うメッセージを、全部入れてあります。`0004`（更新）・`8004`（楽観ロック）と、説明（`todoDescription`）の文言は、Day18で使います。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：application-messages.properties の最後に足す内容</summary>

```properties
# ---------------------------------------------------------------------------
# ToDoアプリのメッセージ（Day17。アカウントのものは 発展A。コードの付け方は統一仕様の 5.6 を参照）
# ---------------------------------------------------------------------------
i.td.todo.0001 = ToDoを作成しました。
i.td.todo.0002 = ToDoを完了にしました。
i.td.todo.0003 = ToDoを削除しました。
i.td.todo.0004 = ToDoを更新しました。
e.td.todo.5001 = ToDoが見つかりません。（ID：{0}）
e.td.todo.8001 = 未完了のToDoは{0}件までです。どれかを完了にしてから操作してください。
e.td.todo.8002 = このToDoはすでに完了しています。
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
```

</details>
</div>

貼り付けたら、統一仕様の「5.6 メッセージ」の表と見比べて、`e.td.todo.8001` の `{0}` に何が入るかを確かめてください。

**③ `TodoServiceImpl.java`**：`findOne` と `create` を1つずつ置き換えます。2つの間にある `findAll` は残してください。今日の変更は、`ResultMessage.fromText(…)` の英語の文言を、メッセージコードに変えたことだけです。ID と上限の件数は、文言の `{0}` に入れる値として渡します。

```java
    private Todo findOne(String todoId) {
        return todoRepository.findById(todoId).orElseThrow(() -> new ResourceNotFoundException(
                ResultMessages.error().add("e.td.todo.5001", todoId)));
    }
```

次は `create` です。直前の `@Override` も含めて置き換えます。

```java
    @Override
    public Todo create(Todo todo) {
        // B01：未完了のToDoは5件まで
        long unfinishedCount = todoRepository.countByFinished(false);
        if (unfinishedCount >= MAX_UNFINISHED_COUNT) {
            throw new BusinessException(
                    ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT));
        }

        // IDと作成日時は、画面から受け取らずにここで決める
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setCreatedAt(LocalDateTime.now());
        todo.setFinished(false);

        todoRepository.create(todo);
        return todo;
    }
```

`finish` は、自分で書き換えます。

```java
        if (todo.isFinished()) {
            // TODO: 「すでに完了している」の業務エラーを、メッセージコードを使う形に書き換える
            ResultMessages messages = ResultMessages.error();
            messages.add(ResultMessage.fromText(
                    "[E002] The requested Todo is already finished. (id=" + todoId + ")"));
            throw new BusinessException(messages);
        }
```

書き換えると `ResultMessage` を使わなくなるので、`import org.terasoluna.gfw.common.message.ResultMessage;` を消します（`ResultMessages` の import は残します）。

**④ `TodoController.java`**：作成・完了・削除の成功メッセージ（`attributes.addFlashAttribute(…)` の文）を、次の1行にそれぞれ置き換えます。`ResultMessage` の import は、ここでも消します。

| メソッド | 置き換えたあとの行 |
|---|---|
| `create` | `attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0001"));` |
| `finish` | `attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0002"));` |
| `delete` | `attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0003"));` |

**⑤ テスト：`TodoServiceImplTest.java`**：業務エラーを確かめる2つのテストで、文言を比べている行（`….getText().startsWith("[E001]")` など）を、次の行に置き換えます。

| テスト | 置き換えたあとの行 |
|---|---|
| `create_未完了が5件なら作成できない_B01` | `assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());` |
| `finish_完了済みなら業務エラー_B02` | `assertEquals("e.td.todo.8002", e.getResultMessages().getList().get(0).getCode());` |

**文言ではなくコードで比べます。** 取り出し方は、1節「メッセージをファイルに移す」の「メッセージコードが文言に変わるまで」で説明しています。

#### 動かし方（区切り1の終わり）

`mvn test` を実行し、`Tests run: 25, Failures: 0, Errors: 0` になれば成功です。

次に、直したコードをアプリに反映し、`demo` でログインして、ブラウザで確かめます。未完了の ToDo を **3件以下** にしておいてください。ここで1件、演習2でもう1件作りますが、未完了が5件になると、新しく作れないためです（B01）。

1. ToDo を作成すると「ToDoを作成しました。」と表示される。
2. タイトルを空にして作成すると「タイトルは1〜30文字で入力してください。」と表示される（ブラウザは空の文字列を送るので、`null` を調べる `@NotNull` ではなく、`@Size` のエラーになります）。

`i.td.todo.0001` のようにコードがそのまま表示されたり、「ã」のような文字に化けたりしたら、①と②を見直します。この2つは、`mvn test` では見つかりません。

## 区切り2：ToDo の持ち主

### 演習2: テーブルを変える（難易度：基本）

#### 課題

1. **移行の前に、引き継がれたことを確かめるための ToDo を1件作ります。** Day16 の演習1で `schema.sql` を実行したので、今は ToDo が1件もないかもしれません。アプリを起動して `demo` でログインし、タイトル「移行前のToDo」の ToDo を作成してください（アプリの動きは、メッセージが日本語になったことのほかは Day16 と同じです）。アプリを起動できないときは、次の SQL で入れても構いません。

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

4. `schema.sql` も、今日の形にします。`todo` の部分だけでなく、**ファイル全体** を、統一仕様の「5.4 データベース」にある「DDL（完成形）」に置き換えてください。`todo` が `account` を指す外部キーを持つので、**`account` を先に** 作ります。これからテーブルを作り直すときは、`schema.sql` → `data.sql` を実行すれば、今日の形になります。
5. 次の SQL で、手順1で作った「移行前のToDo」が残っていて、`username` が `demo`、`version` が 1、`todo_description` が空（`NULL`）になっていることを確かめます。

```sql
SELECT todo_title, username, version, todo_description FROM todo WHERE todo_title = '移行前のToDo';
```

   1行も出てこないときは、移行の前に ToDo がなかったか、移行の SQL がエラーで取り消されています。ここで原因を確かめておくと、後の演習でうまく動かないときに、データの問題かコードの問題かを切り分けやすくなります。

> **ここから演習4が終わるまで、アプリでは ToDo を作成できません。** `username` 列が `NOT NULL` になったのに、プログラムはまだ `username` を登録しないからです。`mvn test` も、ToDo を登録するテストが失敗します。間違えたわけではないので、そのまま演習3へ進んでください。

#### 実装ヒント

1. 移行の SQL は、`BEGIN` 〜 `COMMIT` の1つのトランザクションです。途中でエラーになったら何も変わらないので、原因を直してからもう一度実行できます。
2. `schema.sql` で作り直すと、それまでの ToDo は消えます。1周目のデータを残したいときは、`migration-day17.sql` を使います。

### 演習3: Model と Repository（難易度：応用）

ToDo に持ち主を足し、「自分の ToDo だけ」を取り出す・数えるメソッドを作ります。

1周目の `findAll` と `countByFinished` は、**演習4の④まで残しておきます**。先に消すと、それを使っている `TodoServiceImpl` がコンパイルエラーになり、テストを動かせなくなるためです。

#### 課題

**① `Todo.java`**：`createdAt` のフィールドの下に、持ち主のフィールドを足します。

```java
    /** 持ち主のユーザー名（Day17）。 */
    private String username;
```

`setCreatedAt` の下（クラスの最後）に、ゲッター・セッターと、持ち主を確かめるメソッドを足し、`TODO` を埋めます。

```java
    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    /**
     * 指定したユーザーの持ち物かどうかを返す（業務ルール B03 用）。
     * @param username ユーザー名
     * @return 持ち主が同じなら true
     */
    public boolean isOwnedBy(String username) {
        // TODO: 持ち主が username と同じかどうかを返す（持ち主が null でも、エラーにしない）
        return false;
    }
```

**② `TodoRepository.java`**：次の2つを足します。

```java
    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え。Day19 でページ単位の検索に置き換える）。 */
    List<Todo> findAllByUsername(String username);

    /** Day17：ユーザーごとに数える（チュートリアルの countByFinished を置き換え）。 */
    long countByUsernameAndFinished(@Param("username") String username,
            @Param("finished") boolean finished);
```

足す import は、次の2つです。引数が2つあるメソッドでは、XML で名前で参照できるように `@Param` を付けます。

```java
import java.util.List;

import org.apache.ibatis.annotations.Param;
```

**③ `TodoRepository.xml`**：ファイルの中身を全部、次に置き換えて、`TODO` の2か所を埋めます。ほかの変更は、次のとおりです。

| 今日の変更 | 何のためか |
|---|---|
| `resultMap` と `create` に `username` を足した | 持ち主を、読み込み・登録できるようにする |
| `<sql id="selectColumns">` に列の一覧をまとめ、`<include>` で使う | Day18で列を足すときに、1か所を直せば済むようにする |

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
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username
    </sql>

    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        WHERE
            todo_id = #{todoId}
    </select>

    <!-- 自分のToDoを新しい順に全件取得する（Day17。Day19 でページ単位の検索に置き換える） -->
    <select id="findAllByUsername" parameterType="String" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        <!-- TODO: 自分の ToDo だけに絞り込む -->
        ORDER BY
            created_at DESC, todo_id
    </select>

    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at,
            username
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt},
            #{username}
        )
    </insert>

    <update id="update" parameterType="Todo">
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            finished = #{finished}
        WHERE
            todo_id = #{todoId}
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
        <!-- TODO: 自分の ToDo のうち、完了状態が finished のものだけを数える -->
    </select>

    <!-- ここから下の2つは、1周目のまま残しておき、演習4の④で消す -->
    <select id="findAll" resultMap="todoResultMap">
        SELECT
            todo_id,
            todo_title,
            finished,
            created_at
        FROM
            todo
        ORDER BY
            created_at DESC, todo_id
    </select>

    <select id="countByFinished" parameterType="_boolean" resultType="_long">
        SELECT
            COUNT(*)
        FROM
            todo
        WHERE
            finished = #{finished}
    </select>
</mapper>
```

**④ `AccountRepository.java` と `AccountRepository.xml`**：アカウントを登録する `create` を、それぞれ最後に足します。今日は、テストで「2人目のユーザー」を作るのに使います。発展A では、アカウント登録画面から使います。

```java
    /** Day17：アカウントを登録する（テストで別のユーザーを作るのに使う。発展A でアカウント登録画面からも使う）。 */
    void create(Account account);
```

```xml
    <insert id="create" parameterType="Account">
        INSERT INTO account (
            username,
            password,
            first_name,
            last_name
        ) VALUES (
            #{username},
            #{password},
            #{firstName},
            #{lastName}
        )
    </insert>
```

**⑤ テスト**：3つのファイルを貼り付けます。どれも完成したコードです。

`TestData.java` は、テスト用のアカウントと ToDo を作る部品です。「他人の ToDo」を何度も作ることになるので、用意しておきます。`src/test/java` の `com.example.todo.domain.repository` パッケージに、新しく作ります。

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
 * テストデータを作るための小さな部品。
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
        repository.create(todo);
        return todo;
    }
}
```

</details>
</div>

`TodoRepositoryTest.java` は、中身を全部置き換えます。今日の変更は、`repo_me` と `repo_other` の2人のユーザーの ToDo を作り、`repo_other` の ToDo が、`repo_me` の一覧にも件数にも入らないことを確かめている点です。1周目の `DELETE FROM todo` は要らなくなりました。テストの中で作ったユーザーの ToDo だけを見るからです。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoRepositoryTest.java</summary>

```java
package com.example.todo.domain.repository.todo;

import static com.example.todo.domain.repository.TestData.account;
import static com.example.todo.domain.repository.TestData.todo;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDateTime;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;

/**
 * TodoRepository のテスト。実際の PostgreSQL（todo データベース）に接続して SQL を確認する。
 * テストごとにトランザクションをロールバックするので、データベースの中身は変わらない。
 */
@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class TodoRepositoryTest {

    static final LocalDateTime NOW = LocalDateTime.of(2026, 4, 1, 9, 0);

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    AccountRepository accountRepository;

    @BeforeEach
    void setUp() {
        account(accountRepository, "repo_me");
        account(accountRepository, "repo_other");
    }

    @Test
    void createしたToDoをfindByIdで取得できる() {
        Todo todo = todo(todoRepository, "repo_me", "牛乳を買う", false, NOW);

        Todo found = todoRepository.findById(todo.getTodoId()).orElseThrow();

        assertEquals("牛乳を買う", found.getTodoTitle());
        assertEquals("repo_me", found.getUsername());
        assertEquals(NOW, found.getCreatedAt());
    }

    @Test
    void 自分のToDoだけを新しい順に取得できる() {
        todo(todoRepository, "repo_me", "古い", false, NOW);
        todo(todoRepository, "repo_me", "新しい", true, NOW.plusMinutes(1));
        todo(todoRepository, "repo_other", "他人のToDo", false, NOW.plusMinutes(2));

        List<Todo> todos = todoRepository.findAllByUsername("repo_me");

        assertEquals(2, todos.size());
        assertEquals("新しい", todos.get(0).getTodoTitle());
        assertEquals("古い", todos.get(1).getTodoTitle());
    }

    @Test
    void ユーザーごとに未完了の件数を数えられる() {
        todo(todoRepository, "repo_me", "a", false, NOW);
        todo(todoRepository, "repo_me", "b", false, NOW);
        todo(todoRepository, "repo_me", "c", true, NOW);
        todo(todoRepository, "repo_other", "d", false, NOW);

        assertEquals(2, todoRepository.countByUsernameAndFinished("repo_me", false));
        assertEquals(1, todoRepository.countByUsernameAndFinished("repo_me", true));
    }

    @Test
    void 更新できる() {
        Todo todo = todo(todoRepository, "repo_me", "変更前", false, NOW);

        todo.setTodoTitle("変更後");
        assertTrue(todoRepository.update(todo));

        Todo found = todoRepository.findById(todo.getTodoId()).orElseThrow();
        assertEquals("変更後", found.getTodoTitle());
    }

    @Test
    void 削除できる() {
        Todo todo = todo(todoRepository, "repo_me", "消す", false, NOW);

        todoRepository.delete(todo);

        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
    }
}
```

</details>
</div>

`AccountRepositoryTest.java` は、④で足した `create` のテストです。`src/test/java` に `com.example.todo.domain.repository.account` パッケージを作り、その中に作ります。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：AccountRepositoryTest.java</summary>

```java
package com.example.todo.domain.repository.account;

import static com.example.todo.domain.repository.TestData.account;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Account;

@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class AccountRepositoryTest {

    @Autowired
    AccountRepository accountRepository;

    @Test
    void 初期データのdemoユーザーを取得できる() {
        Account demo = accountRepository.findById("demo").orElseThrow();
        assertTrue(demo.getPassword().startsWith("{pbkdf2}"));
        assertEquals("Taro", demo.getFirstName());
    }

    @Test
    void 登録したアカウントを取得できる() {
        assertFalse(accountRepository.findById("new_user").isPresent());

        account(accountRepository, "new_user");

        assertTrue(accountRepository.findById("new_user").isPresent());
    }

    @Test
    void 同じユーザー名は登録できない() {
        account(accountRepository, "dup_user");
        assertThrows(DuplicateKeyException.class, () -> account(accountRepository, "dup_user"));
    }
}
```

</details>
</div>

#### ここまでの確認

`AccountRepositoryTest` と `TodoRepositoryTest` の2つのクラスだけを動かします。

```
mvn test -Dtest=AccountRepositoryTest,TodoRepositoryTest
```

`Tests run: 8, Failures: 0, Errors: 0`（`AccountRepositoryTest` 3・`TodoRepositoryTest` 5）になれば、SQL は正しく動いています。クラス名を付けない `mvn test` は、演習4が終わるまで失敗します。`isOwnedBy` は、演習4のテストで確かめます。

### 演習4: Service と Controller（難易度：応用）

持ち主のチェック（B03）を Service に入れ、Controller から、ログイン中のユーザー名を渡します。

> **①から⑤までは、続けて進めてください。** Service のメソッドの引数を変えると、それを呼ぶ Controller に、③が終わるまで赤い印（コンパイルエラー）が出ます。テストも、⑤が終わるまで動かせません。今日、途中で確かめられないのは、ここだけです。

#### 課題

**① `TodoService.java`**：ファイルの中身を全部、次に置き換えます。今日の変更は、`findOne` が増えたことと、`findAll`・`finish`・`delete` が、ユーザー名も受け取ることです。`findOne` は、Day18の更新画面でも使うので、`public` なメソッドとして公開します。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoService.java</summary>

```java
package com.example.todo.domain.service.todo;

import java.util.List;

import com.example.todo.domain.model.Todo;

/**
 * ToDoの業務処理。
 */
public interface TodoService {

    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え）。 */
    List<Todo> findAll(String username);

    /** Day17：自分のものでなければ ResourceNotFoundException（B03）。 */
    Todo findOne(String todoId, String username);

    /** Todoチュートリアル：B01。 */
    Todo create(Todo todo);

    /** Todoチュートリアル：B02（Day17 から B03 も）。 */
    Todo finish(String todoId, String username);

    /** Todoチュートリアル（Day17 から B03 も）。 */
    void delete(String todoId, String username);
}
```

</details>
</div>

**② `TodoServiceImpl.java`**：ファイルの中身を全部、次に置き換えて、`TODO` を埋めます。

| 今日の変更 | 何のためか |
|---|---|
| `finish`・`delete` が、`findOne` にユーザー名も渡す | 持ち主のチェックを `findOne` の1か所に集める。ここが正しければ、他人の ToDo は完了も削除もできない |
| `checkUnfinishedCount` が、`countByUsernameAndFinished` で数える | 未完了の5件までを、ユーザーごとに数える（B01） |

```java
package com.example.todo.domain.service.todo;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;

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
        return todoRepository.findAllByUsername(username);
    }

    @Override
    @Transactional(readOnly = true)
    public Todo findOne(String todoId, String username) {
        // TODO: ID で ToDo を探し、自分のものでなければ「見つからない」と同じ扱いにする（B03）
        return null;
    }

    @Override
    public Todo create(Todo todo) {
        checkUnfinishedCount(todo.getUsername());

        // IDと作成日時は、画面から受け取らずにここで決める
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setCreatedAt(LocalDateTime.now());
        todo.setFinished(false);
        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo finish(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        // B02：完了済みのToDoは完了にできない
        if (todo.isFinished()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8002"));
        }
        todo.setFinished(true);
        todoRepository.update(todo);
        return todo;
    }

    @Override
    public void delete(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        todoRepository.delete(todo);
    }

    /**
     * 業務ルール B01 のチェック。Day17 から、ユーザーごとに数える。
     * （同時に作成されたときに破れることがある。区切り3で、数える前にアカウント行をロックする）
     */
    private void checkUnfinishedCount(String username) {
        long unfinishedCount = todoRepository.countByUsernameAndFinished(username, false);
        if (unfinishedCount >= MAX_UNFINISHED_COUNT) {
            throw new BusinessException(
                    ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT));
        }
    }
}
```

見つからないときのメッセージコードは `e.td.todo.5001` で、文言の `{0}` に ToDo の ID が入ります（1周目の `findOne` と同じです）。

**③ `TodoMapper.java` と `TodoController.java`**

`TodoMapper.java` の `map` に、次の1行を足します。持ち主は画面から受け取らないので、詰め替えない（`ignore`）と指定します。`@Mapping(target = "finished", ignore = true)` の下に足してください。

```java
    @Mapping(target = "username", ignore = true)
```

`TodoController.java` は、ファイルの中身を全部、次に置き換えて、`TODO` の4か所を埋めます。

| 今日の変更 | 何のためか |
|---|---|
| どのメソッドも、`@AuthenticationPrincipal AccountUserDetails userDetails` を受け取る | ログイン中のユーザーを知るため（Day16 の `AccountController` と同じ） |
| `showListAgain` を足した | エラーで一覧を表示し直すときも、自分の ToDo だけを出すため |
| `delete` の `try` 〜 `catch (BusinessException e)` を消した | Service の `delete` が投げるのは `ResourceNotFoundException` だけで、共通の設定が 404 の画面にするため（Day15） |

```java
package com.example.todo.app.todo;

import java.util.List;

import jakarta.validation.groups.Default;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.app.todo.TodoForm.TodoCreate;
import com.example.todo.app.todo.TodoForm.TodoDelete;
import com.example.todo.app.todo.TodoForm.TodoFinish;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.service.todo.TodoService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

@Controller
@RequestMapping("todo")
public class TodoController {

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

    /** Day17：ログイン中のユーザーのToDoだけを表示する。 */
    @GetMapping("list")
    public String list(@AuthenticationPrincipal AccountUserDetails userDetails, Model model) {
        // TODO: ログイン中のユーザーの ToDo だけを取り出し、"todos" という名前で画面に渡す
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return list(userDetails, model);
    }

    @PostMapping("create")
    public String create(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoCreate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        Todo todo = beanMapper.map(todoForm);
        // TODO: 持ち主を入れる（画面から送られてきた値は使わない）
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
            // TODO: 自分の ToDo を完了にする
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

        // TODO: 自分の ToDo を削除する

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0003"));
        return "redirect:/todo/list";
    }
}
```

**④ 使わなくなったメソッドを消す**

- `TodoRepository.java`：`findAll` と `countByFinished`、使わなくなった `import java.util.Collection;`
- `TodoRepository.xml`：いちばん下の `findAll` と `countByFinished`（と、その上のコメント）

**⑤ テスト**

`TodoServiceImplTest.java` は、中身を全部置き換えます。今日の変更は、持ち主（`ME`）を付けて呼ぶことと、テストを2つ足したことです。1つは、自分の ToDo を取り出せることを確かめます。もう1つの `finish_他人のToDoは完了にできない_B03` は、「完了」も持ち主を確かめていること（B03）を確かめます。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoServiceImplTest.java</summary>

```java
package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.fail;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Optional;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * TodoServiceImpl の単体テスト。Repository はモック（偽物）に置き換えて、業務ルールだけを確認する。
 */
@ExtendWith(MockitoExtension.class)
class TodoServiceImplTest {

    static final String ME = "me";

    @Mock
    TodoRepository todoRepository;

    @InjectMocks
    TodoServiceImpl todoService;

    @Test
    void findOne_自分のToDoなら取得できる() {
        Todo todo = todo("id-1", ME, false);
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo));

        assertEquals(todo, todoService.findOne("id-1", ME));
    }

    @Test
    void create_未完了が4件なら作成できる() {
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(4L);
        Todo todo = new Todo();
        todo.setUsername(ME);
        todo.setTodoTitle("新しいToDo");

        Todo created = todoService.create(todo);

        assertNotNull(created.getTodoId());
        assertNotNull(created.getCreatedAt());
        assertFalse(created.isFinished());
        assertEquals(ME, created.getUsername());
        verify(todoRepository).create(todo);
    }

    @Test
    void create_未完了が5件なら作成できない_B01() {
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(5L);
        Todo todo = new Todo();
        todo.setUsername(ME);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.create(todo));

        assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).create(any());
    }

    @Test
    void finish_未完了なら完了にできる() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));
        when(todoRepository.update(any())).thenReturn(true);

        assertTrue(todoService.finish("id-1", ME).isFinished());
    }

    @Test
    void finish_完了済みなら業務エラー_B02() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, true)));

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.finish("id-1", ME));

        assertEquals("e.td.todo.8002", e.getResultMessages().getList().get(0).getCode());
    }

    @Test
    void finish_他人のToDoは完了にできない_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.finish("id-1", ME));
        verify(todoRepository, never()).update(any());
    }

    private Todo todo(String todoId, String username, boolean finished) {
        Todo todo = new Todo();
        todo.setTodoId(todoId);
        todo.setUsername(username);
        todo.setTodoTitle("ToDo");
        todo.setFinished(finished);
        return todo;
    }
}
```

</details>
</div>

続けて、クラスの最後の `todo` メソッドの上に、次の2つを足し、`TODO` を埋めます。持ち主のチェック（B03）を確かめるテストです。

```java
    @Test
    void findOne_他人のToDoは見つからない扱いになる_B03() {
        // TODO: 持ち主が ME でない ToDo が見つかっても、「見つからない」ときと同じ例外になることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void delete_他人のToDoは削除できない_B03() {
        // TODO: 他人の ToDo を削除しようとすると同じ例外になり、Repository の delete が呼ばれないことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

`TodoControllerTest.java` も、中身を全部置き換えます。今日の変更は、`TestData` で `web_me` と `web_other` を作り、`loginAs(me)` でログインした状態にすることです。1周目の「タイトルが31文字だと作成できない」と「存在しないToDoを削除しようとすると404」は、「タイトルが空なら作成できない」と、次に書く B03 のテストに置き換わります。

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
import static org.junit.jupiter.api.Assertions.fail;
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
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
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
                .param("todoTitle", "牛乳を買う"))
                .andExpect(redirectedUrl("/todo/list"))
                .andExpect(flash().attributeExists("resultMessages"));

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me)))
                .andExpect(status().isOk())
                .andExpect(view().name("todo/list"))
                .andReturn();
        List<?> todos = (List<?>) result.getModelAndView().getModel().get("todos");
        assertEquals(1, todos.size());
        Todo todo = (Todo) todos.get(0);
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
    void 完了にできる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/finish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());
    }

    @Test
    void 削除できる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/delete").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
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

続けて、クラスの最後に、次の2つを足し、`TODO` を埋めます。

```java
    @Test
    void 一覧には自分のToDoだけが表示される_B03() throws Exception {
        // TODO: web_me と web_other の ToDo を1件ずつ登録し、web_me の一覧には自分の ToDo だけが出ることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 他人のToDoは削除できない_B03() throws Exception {
        // TODO: web_me でログインして web_other の ToDo を削除しようとすると 404 になり、ToDo が残っていることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

`fail` の import（`import static org.junit.jupiter.api.Assertions.fail;`）は、貼り付けたコードに入っています。それぞれのクラスで、2つとも書き終えたら消します。

#### 動かし方（区切り2の終わり）

まず、Service のテスト（`TodoServiceImplTest`）だけを動かします。このクラスにあるのは8件です。`Tests run: 8, Failures: 0, Errors: 0` になれば、持ち主のチェックは正しく動いています。

```
mvn test -Dtest=TodoServiceImplTest
```

続けて `mvn test` で全部を動かし、`Tests run: 30, Failures: 0, Errors: 0` になれば成功です。内訳は、`AccountRepositoryTest` 3・`TodoRepositoryTest` 5・`TodoServiceImplTest` 8・`TodoControllerTest` 8・`LoginTest` 5・`AccountControllerTest` 1 です。

次に、直したコードをアプリに反映し、ブラウザで確かめます。

1. `demo` でログインし、演習2で作った「移行前のToDo」が一覧に残っていることを確かめる（移行で `demo` のものとして引き継いだ）。
2. 2人目のアカウントを作る。アカウント登録画面は 発展A で作るので、今日は SQL で入れる。すでに `hanako` を用意した場合は INSERT を省く。

   ```sql
   -- パスワードは demo と同じ「demo」にする
   INSERT INTO account SELECT 'hanako', password, 'Hanako', 'Sato' FROM account WHERE username = 'demo';
   ```

3. ログアウトして `hanako` / `demo` でログインし、`demo` の ToDo が1件も表示されないことを確かめる。

## 区切り3：行ロック

### 演習5：作成が重なっても5件までにする

#### 1. 同時実行テストで今の問題を確かめる

未完了が4件あります。2つの画面から同時に登録したら、どちらが成功するでしょうか。Day14 の結果と比べます。今回はテストが別々の接続で2回の作成を開始します。端末を2つ開く必要はありません。モックを使わず、Service を本物の Repository とデータベースにつなぐテストです。使い分けは、[Day15](day15) の8節「層ごとのテストのやり方と、選んだ理由」にあります。

`src/test/java/com/example/todo/domain/service/todo/CreateRaceTest.java` を新しく作り、次のコードを貼り付けます。テスト用の利用者とデータは毎回作り、最後に片付けます。普段の開発用 PostgreSQL を起動しておきます。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：CreateRaceTest.java</summary>

```java
package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.*;

import java.sql.Connection;
import java.time.Duration;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import javax.sql.DataSource;

import org.junit.jupiter.api.Test;
import org.springframework.aop.support.AopUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.transaction.annotation.AnnotationTransactionAttributeSource;
import org.terasoluna.gfw.common.exception.BusinessException;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;

// テスト自体はトランザクションで囲まない。各スレッドから確定済みの4件が見えるようにする。
class CreateRaceTest extends RaceFixture {
    @Test
    void 作成と作成が重なっても5件まで_B01() throws Exception {
        race(this::create);
    }
}

@SpringJUnitConfig(ApplicationContextConfig.class)
abstract class RaceFixture {
    @Autowired DataSource source;
    @Autowired TodoService service;
    @Autowired PlatformTransactionManager manager;
    final String user = "race_" + UUID.randomUUID();
    final String finishedId = UUID.randomUUID().toString();

    void create() {
        Todo todo = new Todo();
        todo.setUsername(user);
        todo.setTodoTitle("同時作成");
        service.create(todo);
    }

    void race(Runnable second) throws Exception {
        var db = new JdbcTemplate(source);
        var tx = new TransactionTemplate(manager);
        tx.executeWithoutResult(status -> {
            db.update("INSERT INTO account (username, password, first_name, last_name) VALUES (?, 'dummy', 'Test', 'Race')", user);
            for (int i = 0; i < 5; i++) {
                db.update("""
                        INSERT INTO todo (todo_id, username, todo_title, finished, created_at)
                        VALUES (?, ?, '準備', ?, CURRENT_TIMESTAMP)
                        """, i == 4 ? finishedId : UUID.randomUUID().toString(), user, i == 4);
            }
        });
        var pool = Executors.newFixedThreadPool(2);
        try {
            // 別接続で先にロックし、両方の処理が同じ行を待ってから解放する。
            try (Connection gate = source.getConnection()) {
                gate.setAutoCommit(false);
                try (var lock = gate.prepareStatement(
                        "SELECT pg_backend_pid() FROM account WHERE username = ? FOR UPDATE")) {
                    lock.setString(1, user);
                    int pid;
                    try (var row = lock.executeQuery()) {
                        assertTrue(row.next());
                        pid = row.getInt(1);
                    }
                    var first = pool.submit(attempt(this::create));
                    var other = pool.submit(attempt(second));
                    try {
                        waitForBoth(db, pid);
                    } finally {
                        gate.rollback();
                    }
                    assertNotEquals(first.get(10, TimeUnit.SECONDS), other.get(10, TimeUnit.SECONDS),
                            "成功1件、上限エラー1件のはずです");
                } finally {
                    gate.rollback();
                }
            }
            assertEquals(5, db.queryForObject("SELECT count(*) FROM todo WHERE username=? AND NOT finished",
                    Integer.class, user));
            // タイミング次第で偶然5件になる場合にも、メソッドを囲むトランザクションの宣言を確認する。
            var type = AopUtils.getTargetClass(service);
            for (var method : type.getMethods()) {
                if (method.getName().equals("create") || method.getName().equals("unfinish")) {
                    assertNotNull(new AnnotationTransactionAttributeSource().getTransactionAttribute(method, type),
                            method.getName() + " の @Transactional を確認してください");
                }
            }
        } finally {
            pool.shutdownNow();
            assertTrue(pool.awaitTermination(15, TimeUnit.SECONDS), "処理が終了しません");
            tx.executeWithoutResult(status -> {
                db.update("DELETE FROM todo WHERE username=?", user);
                db.update("DELETE FROM account WHERE username=?", user);
            });
        }
    }

    private Callable<Boolean> attempt(Runnable action) {
        return () -> {
            try {
                action.run();
                return true;
            } catch (BusinessException e) {
                assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
                return false;
            }
        };
    }

    private void waitForBoth(JdbcTemplate db, int pid) throws InterruptedException {
        // 待ち行列の2人目は1人目の後ろに並ぶこともある。外部キーの検査による INSERT 待ちは数えない。
        String sql = """
                WITH RECURSIVE chain(pid) AS (
                    SELECT CAST(? AS integer)
                    UNION
                    SELECT a.pid FROM pg_stat_activity a JOIN chain c ON c.pid = ANY(pg_blocking_pids(a.pid))
                )
                SELECT count(*) FROM chain JOIN pg_stat_activity USING(pid)
                WHERE state = 'active' AND wait_event_type = 'Lock' AND query ~* 'for[[:space:]]+update'
                """;
        long start = System.nanoTime();
        while (System.nanoTime() - start < Duration.ofSeconds(8).toNanos()) {
            if (db.queryForObject(sql, Integer.class, pid) == 2) {
                return;
            }
            Thread.sleep(40);
        }
        fail("2件の行ロック待ちを確認できません。件数を数える前の SELECT FOR UPDATE を確認してください。");
    }
}
```

</details>
</div>

`mvn test -Dtest=CreateRaceTest` を実行します。`CreateRaceTest` だけを動かすので、件数は、このクラスにある1件だけです。ロックを実装する前なので、2件のロック待ちを確認できずに失敗し、`Tests run: 1, Failures: 1` になるのが正しい状態です。コンパイルエラーや接続エラーは先に直します。

#### 2. 同じアカウントの行をロックする

**① `AccountRepository.java` と `AccountRepository.xml`**

`AccountRepository.java` に、次を足します。

```java
    /** Day17：SELECT … FOR UPDATE でアカウント行をロックする（業務ルール B01 用）。 */
    Optional<Account> findByIdForUpdate(String username);
```

`AccountRepository.xml` に、次を足して、`TODO` を埋めます。

```xml
    <select id="findByIdForUpdate" parameterType="String" resultMap="accountResultMap">
        <!-- TODO: 「3.1 Day14 の6件を、5件で止める」のとおり、username の行をロックして取り出す -->
    </select>
```

`AccountRepositoryTest` の「登録したアカウントを取得できる」にも、`findByIdForUpdate` で取得できることの確認（`assertTrue(accountRepository.findByIdForUpdate("new_user").isPresent());`）を足します。

**② `TodoServiceImpl.java`** に `import com.example.todo.domain.repository.account.AccountRepository;` を足します。

行ロックに使う `AccountRepository` も、コンストラクタで受け取るようにします。`todoRepository` のフィールドとコンストラクタを、次に置き換えます（すぐ上にある上限の定数 `MAX_UNFINISHED_COUNT` は、消さずに残します）。

```java
    private final TodoRepository todoRepository;

    private final AccountRepository accountRepository;

    public TodoServiceImpl(TodoRepository todoRepository, AccountRepository accountRepository) {
        this.todoRepository = todoRepository;
        this.accountRepository = accountRepository;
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

**③ テスト：`TodoServiceImplTest`**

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

**作成の2つ**：今ある `create_…` の2つのテスト（未完了が4件の場合と5件の場合）を消して、次の2つに置き換えます。この区切りの変更は、`lockAccount()` を呼ぶことと、1つ目のテストの最後で **呼ばれた順番** を確かめることです。1つ目の `TODO` を埋めてください。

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

足す import は、次のとおりです。すでに書いてあるものは、足さなくて構いません。`fail` は、全部書き終えたら消します。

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

#### 3. 実際の待ち合わせと件数を確かめる

1. `mvn test -Dtest=CreateRaceTest` を再実行します。動くのは、今度も `CreateRaceTest` の1件だけです。成功すれば、2つの処理が行ロックを待ち、片方だけが成功し、もう片方は上限エラーになり、未完了が5件になっています。
2. クラスを指定しない `mvn test` で全部を動かし、**31件** 成功することを確認します。区切り2の終わりから増えたのは、同時実行の1件です。区切り2の終わりが30件でなかった人は、そこから1件増えていれば合っています。
3. Mockito の `InOrder` で分かることと、実際に PostgreSQL を使わないと分からないことを、1つずつ説明してください。

## テストが通らないとき

- `findByIdForUpdate` が見つからないときは、Java のメソッド名と XML の `id` を見比べます。
- 待ち合わせに失敗したら、件数を数える前に `account` の行を `FOR UPDATE` で取得したか調べます。`INSERT` が外部キーを確認するために待っただけでは、2人とも4件と数えている可能性があります。
- 作成が2件とも成功したら、`TodoServiceImpl` の `@Transactional` を確認します。ロックしてから登録を確定するまで、同じトランザクションで実行する必要があります。
- 他人のデータが見えたら、一覧の SQL の条件と、ログイン中のユーザー名を渡す箇所を追います。

変更をコミットします。Day18 では同じ上限チェックを「未完了に戻す」処理にも使います。
