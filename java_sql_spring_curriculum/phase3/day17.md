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

2周目では、1つの機能を足すたびに **テーブル → Repository → Service → Controller → 画面** の層を、下から順に直します。1周目で作った各層の役割を思い出しながら進めてください。

今日は、足す機能ごとに **4つの区切り** に分けて進めます。どの区切りも、終わりには、テストが全部成功し、ブラウザで動かせる状態になります。

| 区切り | 足す機能 | 業務ルール | 本文 |
|---|---|---|---|
| 1 | メッセージをファイルに移す | ― | 「1. メッセージをファイルに移す」 |
| 2 | ToDo の持ち主 | B01・B03 | 「2. ToDo の持ち主」 |
| 3 | 説明と更新（まだ、先に保存した変更を守れない） | B03 | 「3.1 説明だけを保存したら、タイトルはどうなる？」「3.3 更新画面」 |
| 4 | 楽観ロック（先に保存した変更を守る） | B05 | 「3.2 楽観ロック（B05）」 |

今日は直すファイルが多いので、「どの層の、何のための変更か」を意識することが大切です。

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
e.hr.employee.8001 = 社員番号{0}の社員は、すでに退職しています。
```

```java
throw new BusinessException(ResultMessages.error().add("e.hr.employee.8001", employeeId));
```

これは、社員を管理するアプリの例です。

- `ResultMessages.error().add(コード)` は、`ResultMessage.fromText(…)` の代わりに **コード** でメッセージを入れる書き方です。画面の `<t:messagesPanel />` が、表示するときにメッセージファイルから文言を探します。
- 文言の中に `{0}` と書いておくと、コードの後ろに渡した値（上の例では `employeeId`）が入ります。値を入れない文言なら、コードだけを渡します。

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
| `version` | `INTEGER NOT NULL DEFAULT 1` | 楽観ロック用のバージョン番号（「3. 更新と楽観ロック」） |

1周目で作った ToDo が入っている `todo` テーブルに、いきなり `NOT NULL` の `username` 列は足せません（既存の行の値が空になるため）。統一仕様の「5.4 データベース」にある手順（`migration-day17.sql`）で、既存の ToDo を `demo` のものにしてから `NOT NULL` と外部キーを付けます。

3つの列は、持ち主の区切り（区切り2）の最初に、まとめて足します。`todo_description` と `version` を使うのは、区切り3・4です。

### 2.2 自分の ToDo だけを扱う（B03）

- **一覧**：ログイン中のユーザーの ToDo だけを取り出します。
- **作成**：持ち主には、ログイン中のユーザー名を入れます。**画面から送られてきた値は使いません**（書き換えれば、他人の ToDo を作れてしまうため）。
- **更新・完了・削除**：ID で探した ToDo の持ち主が、ログイン中のユーザーと違ったら、「見つからない」（`ResourceNotFoundException`、404）と同じ扱いにします。

> **なぜ「権限がない」（403）ではなく「見つからない」（404）にするのか**：403 を返すと、「その ID の ToDo は存在する（が、あなたのものではない）」ことを教えてしまいます。他人のデータがあることすら分からないようにするのが安全です。

ログイン中のユーザーは、Controller の引数に `@AuthenticationPrincipal AccountUserDetails userDetails` と書いて受け取ります（Day16）。ユーザー名は `userDetails.getUsername()` です。

**書き方の例**：`Optional` の `filter` は、Phase1 の Day5 で使った Stream の `filter` と同じ考え方で、「条件に合わなければ、空の `Optional` にする」という意味です。次の例は、ID で探したユーザーが20歳以上で、利用中のときだけ、メールアドレスを取り出します。

```java
String email = userRepository.findById(userId)
        .filter(user -> user.getAge() >= 20 && user.isActive())
        .map(User::getEmail)
        .orElse("（連絡先なし）");
```

ID に合うユーザーがいないときも、条件に合わないときも、同じ「（連絡先なし）」になります。空のときに例外を投げる `orElseThrow` は、Day14 の `findOne` で使いました。

## 3. 更新と楽観ロック

### 3.1 説明だけを保存したら、タイトルはどうなる？ {#stale-update}

今日は、登録した ToDo を編集できるようにします。まず **区切り3** で、送られてきた内容で、そのまま上書きするだけの更新を作ります。そのアプリで、次の操作をすると、どうなるでしょうか。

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

本当にこうなるかは、演習6「ブラウザで動かし、古い画面から保存する」で、自分のアプリを動かして確かめます。**区切り4** では、これを止める仕組みを足します。

</details>

### 3.2 楽観ロック（B05）

**楽観ロック** は、「ほとんどの場合、同時に更新されることはない」と楽観的に考え、更新するときに **「画面を開いたときから変わっていないか」を確かめる** 方法です。

1. `todo` テーブルに `version`（バージョン番号）の列を持たせます。登録したときは 1 です。
2. 更新画面を開いたときの `version` を、画面の隠し項目（利用者には見えない入力欄）に入れておき、更新のときに送り返してもらいます。
3. 更新の SQL で、開いたときと同じ `version` の行だけを更新し、同時に `version` を1増やします。
4. 先に誰かが更新していると `version` が増えているので、条件に合う行がなく、**更新件数が 0** になります。Repository の `update` は `false` を返し、Service は業務エラー（`e.td.todo.8004`）にします。

3.1節「説明だけを保存したら、タイトルはどうなる？」の操作では、タブ1の保存で、データベースの `version` が 1 から 2 になります。タブ2から届くのは、画面を開いたときの `version` の 1 です。条件に合わないので更新されず、「ほかの画面で先に更新されました。一覧からやり直してください。」と表示されます。

**書き方の例**：条件に合うときだけ更新する SQL は、ほかの場面でも使います。次の例は、Day10 の `accounts`（口座）テーブルで、残高が足りるときだけ、3000円を引き出します。

```sql
UPDATE accounts
SET balance = balance - 3000
WHERE owner_name = 'Alice'
  AND balance >= 3000;
```

`SET` の右辺の `balance` は、更新する前の値です。残高が足りなければ、条件に合う行がないので、結果は `UPDATE 0`（更新件数が0）になります。エラーにはならないので、**件数を見て、更新できたかどうかを確かめる** 必要があります。

> **悲観ロック** との違い：`SELECT … FOR UPDATE` で行をロックする方法（**悲観ロック**。Day18 で使う）は、ロックしている間ほかの人を待たせます。更新画面を開いてから送信するまでの間（数分かかることもある）ずっとロックし続けるわけにはいかないので、画面をまたぐ更新には楽観ロックを使います。

### 3.3 更新画面

| HTTPメソッド | URL | 処理 |
|---|---|---|
| GET | `/todo/updateForm?todoId=…` | 更新画面を表示する。ToDo の今の内容を Form に入れておき、入力欄に表示する |
| POST | `/todo/update` | 更新する。成功：メッセージ（`i.td.todo.0004`）を付けて、一覧へリダイレクト。入力エラー・業務エラー：更新画面をもう一度表示する（業務エラーは、メッセージも出す） |

- 更新の流れ（入力チェック → Form を `Todo` に詰め替える → Service を呼ぶ → リダイレクト）は、1周目の作成と同じです。違うのは、エラーのときに戻る画面です。
- URL の `?todoId=…` の値は、Controller の引数に `@RequestParam("todoId") String todoId` と書いて受け取ります。
- `model.addAttribute(todoForm)` のように名前を書かずに Model に入れると、クラス名の先頭を小文字にした `todoForm` が名前になります。更新画面の `<form:form modelAttribute="todoForm">` は、この名前の Form を表示します。

---

## 実践課題（演習）

完成版のコードは、[`reference-app/final`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/final)（Day19 まで終えた形）です。今日の時点の形は、区切りごとに、解答ページに載せています。

> **自分で書くのは `TODO` の部分です。** 今日の狙いは、持ち主のチェック（B03）、更新の流れ、楽観ロック（B05）と、それを確かめるテストです。それ以外の部分は、「貼り付け用」として完成したコードを渡します。貼り付ける前に、「どこが今日の変更で、何のためか」を読んでください。

| 区切り | 演習 | 終わったときの `mvn test` |
|---|---|---|
| 1 メッセージをファイルに移す | 演習1 | 25件 |
| 2 ToDo の持ち主 | 演習2・3・4 | 29件 |
| 3 説明と更新 | 演習5・6 | 31件 |
| 4 楽観ロック | 演習7・8 | 33件 |

- 演習の途中にも「ここまでの確認」を置いています。**失敗したら、次へ進む前に直してください。** 見直すファイルが少ないうちに直せます。どこを見直すかは、「テストが通らないとき」にまとめています。
- 区切りが終わるたびにコミットしておくと、次の区切りで分からなくなったときに、動いていた状態へ戻れます。
- 同じファイルを、区切りごとに何度か直します。2回目からは、足す部分だけを示します。
- `mvn` のコマンドは、どれも `（リポジトリ）\todo` フォルダで、PostgreSQL を動かした状態で実行します。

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

**② `src/main/resources/i18n/application-messages.properties`**：ファイルの **最後に**、次を足します。今日使うメッセージを、全部入れてあります。`0004`（更新）・`8004`（楽観ロック）と、説明（`todoDescription`）の文言は、区切り3・4で使います。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：application-messages.properties の最後に足す内容</summary>

```properties
# ---------------------------------------------------------------------------
# ToDoアプリのメッセージ（Day17。アカウントのものは Day19。コードの付け方は統一仕様の 5.6 を参照）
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

**③ `TodoServiceImpl.java`**：`findOne` と `create` を、次に置き換えます。今日の変更は、`ResultMessage.fromText(…)` の英語の文言を、メッセージコードに変えたことだけです。ID と上限の件数は、文言の `{0}` に入れる値として渡します。

```java
    private Todo findOne(String todoId) {
        return todoRepository.findById(todoId).orElseThrow(() -> new ResourceNotFoundException(
                ResultMessages.error().add("e.td.todo.5001", todoId)));
    }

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

**文言ではなくコードで比べる** ので、メッセージファイルの文言を直しても、テストは壊れません。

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

4. `schema.sql` も、今日の形にします。`todo` の部分だけでなく、**ファイル全体** を、統一仕様の「5.4 データベース」にある「DDL（完成形）」に置き換えてください。`todo` の `username` は、`account` を指す外部キーです。相手のテーブルが先にないと作れないので、Day16 までと順番が変わり、**`account` を先に作ります**。

   これからテーブルを作り直すときは、`schema.sql` → `data.sql` を実行すれば、今日の形になります。

5. 書き換えた `schema.sql` を、**空のデータベース** で試します。`todo` データベースで試すと、今までの ToDo が消えてしまうからです。
   1. 管理者で `psql` を開き（「開発環境の準備」の4節「PostgreSQLを入れる」と同じ開き方です）、試すためのデータベースを作ります。

      ```sql
      CREATE DATABASE todo_check OWNER todo;
      ```

      `CREATE DATABASE` と出たら、次へ進みます。`already exists` のエラーが出たときは、同じ名前のデータベースがもうあります。中身を消してしまわないように、`todo_check2` のような使っていない名前で作り直し、このあとの `todo_check` も、その名前に読み替えてください。

   2. `（リポジトリ）\todo` フォルダで、次を上から順に実行します。接続先が `todo_check` になっていることを確かめてください。1行目と2行目が同じなのは、テーブルがないときも、あるときも作れることを確かめるためです。

      ```
      psql -h localhost -U todo -d todo_check -f src/main/resources/database/schema.sql
      psql -h localhost -U todo -d todo_check -f src/main/resources/database/schema.sql
      psql -h localhost -U todo -d todo_check -f src/main/resources/database/data.sql
      ```

      `ERROR` が1つも出ず、最後に `INSERT 0 1` と出れば成功です（1回目に出る `does not exist, skipping` は、消すテーブルがまだないという知らせで、問題ありません）。`relation "account" does not exist` と出たら、`account` より先に `todo` を作ろうとしています。ファイル全体を置き換えたかを見直します。
   3. 管理者の `psql` で、今作った、試すためのデータベースを消します。名前を打ち間違えないように、実行する前に確かめてください（`todo` を消すと、今までの ToDo がなくなります）。

      ```sql
      DROP DATABASE todo_check;
      ```

6. `todo` データベースで次の SQL を実行し、手順1で作った「移行前のToDo」が残っていて、`username` が `demo`、`version` が 1、`todo_description` が空（`NULL`）になっていることを確かめます。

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
    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え。Day18 でページ単位の検索に置き換える）。 */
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
| `<sql id="selectColumns">` に列の一覧をまとめ、`<include>` で使う | 区切り3・4で列を足すときに、1か所を直せば済むようにする |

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

    <!-- 自分のToDoを新しい順に全件取得する（Day17。Day18 でページ単位の検索に置き換える） -->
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

**④ `AccountRepository.java` と `AccountRepository.xml`**：アカウントを登録する `create` を、それぞれ最後に足します。今日は、テストで「2人目のユーザー」を作るのに使います。Day19 では、アカウント登録画面から使います。

```java
    /** Day17：アカウントを登録する（テストで別のユーザーを作るのに使う。Day19 でアカウント登録画面からも使う）。 */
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

```
mvn test -Dtest=AccountRepositoryTest,TodoRepositoryTest
```

`Tests run: 8, Failures: 0, Errors: 0`（`AccountRepositoryTest` 3・`TodoRepositoryTest` 5）になれば、SQL は正しく動いています。クラス名を付けない `mvn test` は、演習4が終わるまで失敗します。`isOwnedBy` は、演習4のテストで確かめます。

### 演習4: Service と Controller（難易度：応用）

持ち主のチェック（B03）を Service に入れ、Controller から、ログイン中のユーザー名を渡します。

> **①から⑤までは、続けて進めてください。** Service のメソッドの引数を変えると、それを呼ぶ Controller に、③が終わるまで赤い印（コンパイルエラー）が出ます。テストも、⑤が終わるまで動かせません。今日、途中で確かめられないのは、ここだけです。

#### 課題

**① `TodoService.java`**：ファイルの中身を全部、次に置き換えます。今日の変更は、`findOne` が増えたことと、`findAll`・`finish`・`delete` が、ユーザー名も受け取ることです。`findOne` は、区切り3の更新画面でも使うので、`public` なメソッドとして公開します。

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
     * （同時に作成されたときに破れることがある。Day18 で、数える前にアカウント行をロックする）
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

`TodoServiceImplTest.java` は、中身を全部置き換えます。今日の変更は、持ち主（`ME`）を付けて呼ぶことと、自分の ToDo を取り出せるテストを足したことです。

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

まず、Service のテストだけを動かします。`Tests run: 7, Failures: 0, Errors: 0` になれば、持ち主のチェックは正しく動いています。

```
mvn test -Dtest=TodoServiceImplTest
```

続けて `mvn test` を実行し、`Tests run: 29, Failures: 0, Errors: 0` になれば成功です。内訳は、`AccountRepositoryTest` 3・`TodoRepositoryTest` 5・`TodoServiceImplTest` 7・`TodoControllerTest` 8・`LoginTest` 5・`AccountControllerTest` 1 です。

次に、直したコードをアプリに反映し、ブラウザで確かめます。

1. `demo` でログインし、演習2で作った「移行前のToDo」が一覧に残っていることを確かめる（移行で `demo` のものとして引き継いだ）。
2. 2人目のアカウントを作る。アカウント登録画面は Day19 で作るので、今日は SQL で入れる。

   ```sql
   -- パスワードは demo と同じ「demo」にする
   INSERT INTO account SELECT 'hanako', password, 'Hanako', 'Sato' FROM account WHERE username = 'demo';
   ```

3. ログアウトして `hanako` / `demo` でログインし、`demo` の ToDo が1件も表示されないことを確かめる。

## 区切り3：説明と更新

ToDo に説明を足し、登録した内容を編集できるようにします。**始める前に**、3.1節「説明だけを保存したら、タイトルはどうなる？」を読み、予想をメモに書いておいてください。この区切りの終わりに、自分のアプリで確かめます。

### 演習5: 説明と更新（難易度：応用）

#### 課題

**① `Todo.java`**：説明と、作成日時の表示の形式を足します。

`createdAt` のフィールドに、アノテーションを付けます。一覧に作成日時を出すときに、この形式で表示されます。

```java
    /** 画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd HH:mm")
    private LocalDateTime createdAt;
```

`username` のフィールドの下に、説明のフィールドを足します。

```java
    /** 説明（Day17）。 */
    private String todoDescription;
```

`setUsername` の下に、ゲッターとセッターを足します。

```java
    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
    }
```

足す import は `org.springframework.format.annotation.DateTimeFormat` です。

**② `TodoRepository.xml`**：次の3か所を、同じ名前の部分とそっくり置き換えます。どれも、`todo_description`（説明）の行を足しただけです。

`<resultMap id="todoResultMap">` と、その下の `<sql id="selectColumns">`：

```xml
    <resultMap id="todoResultMap" type="Todo">
        <id property="todoId" column="todo_id" />
        <result property="todoTitle" column="todo_title" />
        <result property="finished" column="finished" />
        <result property="createdAt" column="created_at" />
        <result property="username" column="username" />
        <result property="todoDescription" column="todo_description" />
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username,
        todo_description
    </sql>
```

`<insert id="create">`：

```xml
    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at,
            username,
            todo_description
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt},
            #{username},
            #{todoDescription}
        )
    </insert>
```

`<update id="update">`：

```xml
    <update id="update" parameterType="Todo">
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            todo_description = #{todoDescription},
            finished = #{finished}
        WHERE
            todo_id = #{todoId}
    </update>
```

**③ `TodoService.java` と `TodoServiceImpl.java`**：更新のメソッドを足します。

`TodoService.java` の `create` の下に、次を足します。

```java
    /** Day17：B03。 */
    Todo update(Todo todo);
```

`TodoServiceImpl.java` の `create` の下に、次を足して、`TODO` を埋めます。引数の `todo` には、画面から届いた内容と、ログイン中のユーザー名が入っています。

```java
    @Override
    public Todo update(Todo todo) {
        // TODO: 自分の ToDo であることを確かめてから（B03）、タイトルと説明を、画面から届いた内容に変えて更新する
        return null;
    }
```

**④ テスト：`TodoServiceImplTest.java`**：`create_未完了が5件なら作成できない_B01` の下に、次を足します。

```java
    @Test
    void update_内容を変えられる() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));
        when(todoRepository.update(any())).thenReturn(true);
        Todo input = todo("id-1", ME, false);
        input.setTodoTitle("変更後");

        Todo updated = todoService.update(input);

        assertEquals("変更後", updated.getTodoTitle());
    }
```

#### ここまでの確認

`mvn test` を実行し、`Tests run: 30, Failures: 0, Errors: 0` になれば、Repository と Service の変更は終わりです。画面は、まだ変わっていません。

> **持ち主を確かめずに更新していても、このテストは成功します。** 他人の ToDo を更新するテストは、ないからです。`update` でも `findOne` を使って ToDo を取り出しているか、自分で見直してください。

#### 課題（続き）

**⑤ `TodoForm.java`**：ファイルの中身を全部、次に置き換えます。今日の変更は、更新のときだけチェックするグループ `TodoUpdate` と、説明（`todoDescription`。1000文字以内）を足したことです。ID とタイトルも、更新のときにチェックします。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoForm.java</summary>

```java
package com.example.todo.app.todo;

import java.io.Serializable;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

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

    /** 更新のときだけチェックするグループ（Day17）。 */
    public static interface TodoUpdate {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class })
    private String todoId;

    @NotNull(groups = { TodoCreate.class, TodoUpdate.class })
    @Size(min = 1, max = 30, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoTitle;

    /** 説明（Day17）。 */
    @Size(max = 1000, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoDescription;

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
}
```

</details>
</div>

**⑥ `TodoController.java`**：クラスの最後に、次の2つを足して、`TODO` を埋めます。流れは、3.3節「更新画面」の表のとおりです。

```java
    /** Day17：更新画面を表示する。 */
    @GetMapping("updateForm")
    public String updateForm(@AuthenticationPrincipal AccountUserDetails userDetails,
            @RequestParam("todoId") String todoId, Model model) {
        // TODO: 自分の ToDo だけを取り出し、今の内容（ID・タイトル・説明）を入れた TodoForm を画面に渡す
        return "todo/updateForm";
    }

    /** Day17：ToDoを更新する。 */
    @PostMapping("update")
    public String update(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUpdate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        // TODO: 入力エラー、更新、業務エラー、成功のそれぞれの流れを書く（業務エラーは、区切り4で使う）
        return "redirect:/todo/list";
    }
```

足す import は、次の2つです。

```java
import org.springframework.web.bind.annotation.RequestParam;

import com.example.todo.app.todo.TodoForm.TodoUpdate;
```

**⑦ `styles.css`（`src/main/webapp/resources/app/css/`）**：ファイルの **最後に**、次を足します。見た目の指定を、ほかの画面からも使えるように、`list.jsp` の `<style>` から移します（`.pagination` は、Day18 のページ切り替えで使います）。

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

**⑧ `todo/list.jsp`**：ファイルの中身を全部、次に置き換えて、`TODO` を埋めます。

| 今日の変更 | 何のためか |
|---|---|
| 作成フォームに、説明の入力欄（`<form:textarea>`）を足した | 説明も登録できるようにする |
| 一覧を表にし、説明と作成日時の列を足した | 作成日時は `<spring:eval>` で、①で付けた形式にして表示する |
| 「Edit」のリンクを足した | 更新画面を、その ToDo の ID を付けて開く。`f:u()` は、URL に入れる値をエンコードする |
| `<style>` を消した | ⑦で `styles.css` に移した |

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

        <div id="todoList">
            <c:choose>
                <c:when test="${empty todos}">
                    <p>ToDoはありません。</p>
                </c:when>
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
                                <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                                <td class="${todo.finished ? 'strike' : ''}">${f:h(todo.todoTitle)}</td>
                                <td><%-- TODO: 説明を表示する。利用者が入力した値であることに注意する --%></td>
                                <%-- spring:eval は Todo の @DateTimeFormat に従って日時を整形し、HTMLエスケープもする --%>
                                <td><spring:eval expression="todo.createdAt" /></td>
                                <td>
                                    <a href="${pageContext.request.contextPath}/todo/updateForm?todoId=${f:u(todo.todoId)}">Edit</a>
                                    <c:if test="${!todo.finished}">
                                        <form:form action="${pageContext.request.contextPath}/todo/finish" method="post"
                                            modelAttribute="todoForm" cssClass="inline">
                                            <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                            <form:button>Finish</form:button>
                                        </form:form>
                                    </c:if>
                                    <form:form action="${pageContext.request.contextPath}/todo/delete" method="post"
                                        modelAttribute="todoForm" cssClass="inline" onsubmit="return confirm('Delete this Todo?');">
                                        <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                        <form:button>Delete</form:button>
                                    </form:form>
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
</html>
```

**⑨ `todo/updateForm.jsp`（新しく作る）**：次のコードを貼り付けて、`TODO` を埋めます。入力欄は、`list.jsp` の作成フォームと同じ形です。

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

        <%-- 業務エラーのメッセージ --%>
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
            </table>
            <%-- TODO: どの ToDo を更新するかが分かる値を、利用者には見せずに送り返す --%>
            <form:button>Update</form:button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/list">一覧に戻る</a></p>
    </div>
</body>
</html>
```

**⑩ テスト：`TodoControllerTest.java`**：次の3つを直します。

「作成すると一覧に表示される」：送る値に、説明を足します。

```java
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "牛乳を買う").param("todoDescription", "2本"))
```

「未完了が5件あると作成できない_B01」の下：更新のテストを足します。

```java
    @Test
    void 更新できる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "変更前", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", todo.getTodoId()))
                .andExpect(view().name("todo/updateForm"));

        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", todo.getTodoId()).param("todoTitle", "変更後"))
                .andExpect(redirectedUrl("/todo/list"));
        assertEquals("変更後", todoRepository.findById(todo.getTodoId()).orElseThrow().getTodoTitle());
    }
```

「他人のToDoは削除できない_B03」：他人の ToDo は、更新画面も開けないことを確かめるように直します。名前を `他人のToDoは表示も削除もできない_B03` に変え、他人の ToDo を登録する行の下に、次の `TODO` の内容を書いてください。

```java
        // TODO: web_other の ToDo の更新画面を web_me で開こうとすると、404 になることを確かめる
```

#### 動かし方

`mvn test` を実行し、`Tests run: 31, Failures: 0, Errors: 0` になれば成功です（`TodoServiceImplTest` が8、`TodoControllerTest` が9になります）。

### 演習6: ブラウザで動かし、古い画面から保存する（難易度：基本）

#### 更新と表示を確かめる

直したコードをアプリに反映し、`demo` でログインします。未完了の ToDo を **2件以下** にしておいてください。この演習で3件作りますが、未完了が5件になると、新しく作れないためです（B01）。

1. 説明付きで ToDo を作り、「Edit」で更新画面を開いて、タイトルと説明を変えられることを確かめる。「Update」を押しても、メッセージが何も出ずに更新画面に戻るときは、`updateForm.jsp` の `TODO` を見直す（ID が送られていません）。
2. 説明に `<b>重要</b>` と入れて ToDo を作り、一覧に **`<b>重要</b>` と、入力したままの文字** で表示されることを確かめる。太字の「重要」になったら、`list.jsp` の説明の列で、エスケープを忘れています。利用者が入力した HTML が、そのまま画面で動いてしまう状態です（XSS）。この間違いは、`mvn test` では見つかりません。
3. ToDo の「Edit」のリンクの URL をコピーしておき、ログアウトして `hanako` / `demo` でログインする。コピーした URL を開くと、404 の画面になることを確かめる。

#### 古い画面から保存する（1回目：楽観ロックなし）

3.1節「説明だけを保存したら、タイトルはどうなる？」の操作を、自分のアプリで行います。次の表を、メモに写してください。2回目は、区切り4の終わりに埋めます。

| 見るところ | 1回目：楽観ロックなし | 2回目：楽観ロックあり |
|---|---|---|
| タブ2で保存したあとに出たメッセージ | | |
| 一覧のタイトル | | |
| 一覧の説明 | | |

1. `demo` でログインし、タイトルが「牛乳を買う」、説明が空の ToDo を作ります。
2. その ToDo の「Edit」を、`Ctrl`（Mac は `Command`）を押しながら2回クリックし、編集画面を2つのタブで開きます。
3. タブ1で、タイトルを「牛乳を2本買う」に変えて「Update」を押します。
4. タブ2は **再読み込みせずに**、説明に「スーパーで」と書いて「Update」を押します。
5. 一覧を見て、表の「1回目」を埋めます。3.1節で書いた予想と比べてください。

**考えてみよう**：タブ2の利用者は、タブ1の変更を消したことに、気づけるでしょうか。表に書いたメッセージを根拠にして、自分の言葉で説明してください。

ここまでを、コミットしておきます。

## 区切り4：楽観ロック

演習6で消えた変更を、消えないようにします。仕組みは、3.2節「楽観ロック（B05）」のとおりです。

### 演習7: 楽観ロックを入れる（難易度：応用）

#### 課題

**① `Todo.java`**：バージョン番号を足します。`todoDescription` のフィールドの下に、フィールドを足します。

```java
    /** 楽観ロック用のバージョン番号（Day17）。 */
    private int version;
```

`setTodoDescription` の下に、ゲッターとセッターを足します。

```java
    public int getVersion() {
        return version;
    }

    public void setVersion(int version) {
        this.version = version;
    }
```

**② `TodoRepository.xml`**：次の2か所を、同じ名前の部分とそっくり置き換えます。`version` を読み込み、登録するときに 1 を入れるための変更です。

`<resultMap id="todoResultMap">` と、その下の `<sql id="selectColumns">`：

```xml
    <resultMap id="todoResultMap" type="Todo">
        <id property="todoId" column="todo_id" />
        <result property="todoTitle" column="todo_title" />
        <result property="finished" column="finished" />
        <result property="createdAt" column="created_at" />
        <result property="username" column="username" />
        <result property="todoDescription" column="todo_description" />
        <result property="version" column="version" />
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username,
        todo_description,
        version
    </sql>
```

`<insert id="create">`：

```xml
    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at,
            username,
            todo_description,
            version
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt},
            #{username},
            #{todoDescription},
            1
        )
    </insert>
```

`<update id="update">` は、自分で直します。

```xml
    <update id="update" parameterType="Todo">
        <!-- TODO: 開いたときと同じ version の行だけを更新し、同時に version を1増やす -->
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            todo_description = #{todoDescription},
            finished = #{finished}
        WHERE
            todo_id = #{todoId}
    </update>
```

**③ テスト：`TestData.java` と `TodoRepositoryTest.java`**

`TestData.java` の `todo` メソッドで、`todo.setCreatedAt(createdAt);` の下に、次の1行を足します。データベースに入る値と、手元の `Todo` の値をそろえるためです。

```java
        todo.setVersion(1); // create は version=1 で登録する
```

`TodoRepositoryTest.java` の「createしたToDoをfindByIdで取得できる」の最後に、次の1行を足します。

```java
        assertEquals(1, found.getVersion());
```

「更新できる」を消して、次の2つを足し、2つ目の `TODO` を埋めます。

```java
    @Test
    void バージョンが一致すれば更新でき_バージョンが1増える() {
        Todo todo = todo(todoRepository, "repo_me", "変更前", false, NOW);

        todo.setTodoTitle("変更後");
        assertTrue(todoRepository.update(todo));

        Todo found = todoRepository.findById(todo.getTodoId()).orElseThrow();
        assertEquals("変更後", found.getTodoTitle());
        assertEquals(2, found.getVersion());
    }

    @Test
    void バージョンが古ければ更新されない_楽観ロック() {
        // TODO: 同じ ToDo を2回取り出し（2つの画面で開いたつもり）、片方で更新したあと、もう片方では更新できず、
        //       先に更新した内容が残ることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

`fail` を使うので、`import static org.junit.jupiter.api.Assertions.fail;` を足します。この区切りでは、`TodoServiceImplTest` と `TodoControllerTest` でも使います。どのクラスでも、書き終えたら消します。

#### ここまでの確認（Repository）

`mvn test` を実行し、`Tests run: 32, Failures: 0, Errors: 0` になれば、更新の SQL は正しく動いています。

#### 課題（続き）

**④ `TodoServiceImpl.java`**

`create` の `todo.setFinished(false);` の下に、次の1行を足します。

```java
        todo.setVersion(1);
```

クラスの最後に、次の `save` を足して、`TODO` を埋めます。成功したあとに `version` を1増やしているのは、データベースの `version` と同じ値にそろえるためです。

```java
    /** 更新して、楽観ロックに失敗したら業務エラーにする（B05）。 */
    private Todo save(Todo todo) {
        boolean updated = todoRepository.update(todo);
        // TODO: 更新できなかったときの扱いを書く（B05）
        todo.setVersion(todo.getVersion() + 1);
        return todo;
    }
```

`update` を、次に置き換えて、`TODO` を埋めます。`update` と `finish` は、どちらも `save` で更新します。

```java
    @Override
    public Todo update(Todo todo) {
        Todo current = findOne(todo.getTodoId(), todo.getUsername());
        current.setTodoTitle(todo.getTodoTitle());
        current.setTodoDescription(todo.getTodoDescription());
        // TODO: どの version と比べて更新するかを決める（「画面を開いたとき」から変わっていないかを確かめたい）
        return save(current);
    }
```

`finish` の最後の2行（`todoRepository.update(todo);` と `return todo;`）は、次の1行に置き換えます。

```java
        return save(todo);
```

> **更新と完了では、比べる `version` が違います。**
>
> - 更新（`update`）：更新画面を **開いたとき** の `version` と比べます。画面を開いてから送信するまでに、ほかの画面で更新されていれば失敗します。
> - 完了（`finish`）：一覧の Finish ボタンは `version` を送らないので、Service が `findOne` で **読み込んだとき** の `version` と比べます。失敗するのは、読み込んでから `UPDATE` するまでの短い間に、ほかのリクエストが同じ ToDo を更新した場合だけです。
>
> 完了は「完了にする」だけの操作で、`UPDATE` するタイトルや説明は、直前に読み込んだ最新の値です。ほかの画面の変更を消すことはないので、画面を開いた時点の `version` までは比べていません。

**⑤ テスト：`TodoServiceImplTest.java`**

- 「create_未完了が4件なら作成できる」の `assertFalse(created.isFinished());` の下に、`assertEquals(1, created.getVersion());` を足します。
- クラスの最後の `todo` メソッドの `todo.setFinished(finished);` の下に、`todo.setVersion(1);` を足します。
- 「update_内容を変えられる」を消して、次の2つを足し、2つ目の `TODO` を埋めます。

```java
    @Test
    void update_成功するとバージョンが1増える() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));
        when(todoRepository.update(any())).thenReturn(true);
        Todo input = todo("id-1", ME, false);
        input.setTodoTitle("変更後");
        input.setVersion(3);

        Todo updated = todoService.update(input);

        assertEquals("変更後", updated.getTodoTitle());
        assertEquals(4, updated.getVersion());
    }

    @Test
    void update_バージョンが合わなければ業務エラー_B05() {
        // TODO: Repository が更新できなかったとき、楽観ロックのメッセージコードの業務エラーになることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

#### ここまでの確認（Service）

```
mvn test -Dtest=TodoServiceImplTest
```

`Tests run: 9, Failures: 0, Errors: 0` になれば成功です。クラス名を付けない `mvn test` では、「更新できる」が1件失敗します。画面が、まだ `version` を送らないためです。次の⑥〜⑧で直します。

#### 課題（続き）

**⑥ `TodoForm.java`**：`todoDescription` のフィールドの下に、次を足します。

```java
    /** 更新画面を開いたときのバージョン番号。hidden で持ち回る（Day17、楽観ロック用）。 */
    @NotNull(groups = { TodoUpdate.class })
    private Integer version;
```

`setTodoDescription` の下に、ゲッターとセッターを足します。

```java
    public Integer getVersion() {
        return version;
    }

    public void setVersion(Integer version) {
        this.version = version;
    }
```

**⑦ `TodoController.java` と `updateForm.jsp`**：更新画面を開いたときの `version` が、更新のときに送り返されるようにします。次の `TODO` を、自分で書き足してください。

| ファイル | 場所 | `TODO` |
|---|---|---|
| `TodoController.java` | `updateForm` メソッド | 更新画面に渡す Form に、`version` も入れる |
| `updateForm.jsp` | 区切り3で書いた、ID を送り返す行の下 | `version` も、利用者には見せずに送り返す |

`update` メソッドは、直さなくて構いません。`TodoMapper` が、`TodoForm` の `version` も `Todo` に詰め替えます。

**⑧ テスト：`TodoControllerTest.java`**：「更新できる」を消して、次を足し、`TODO` を埋めます。1つ目の `TODO` は、消したテストに `version` を足した内容です。

```java
    @Test
    void 更新できる_古いバージョンでは更新できない_B05() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "変更前", false, LocalDateTime.now());

        // TODO: 更新画面を開き、version に 1 を付けて更新すると、一覧へ移り、タイトルが変わることを確かめる
        // TODO: 同じ画面（version は 1 のまま）からもう一度更新すると、更新画面に業務エラーが出ることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

#### 動かし方

`mvn test` を実行し、`Tests run: 33, Failures: 0, Errors: 0` になれば成功です。内訳は、`AccountRepositoryTest` 3・`TodoRepositoryTest` 6・`TodoServiceImplTest` 9・`TodoControllerTest` 9・`LoginTest` 5・`AccountControllerTest` 1 です。

### 演習8: もう一度、古い画面から保存する（難易度：基本） {#compare-version}

#### 2回目：楽観ロックあり

1. 直したコードをアプリに反映し（war ファイルの人は、作り直して置き換えます）、`demo` でログインします。1回目に作った「牛乳を買う」の ToDo は、削除します。
2. 演習6の「古い画面から保存する」の手順1〜4と、**同じ操作** をします。
3. 一覧を別のタブで開き、表の「2回目」を埋めます。

「Update」を押しても、メッセージが何も出ずに更新画面に戻るときは、⑦の2か所を見直します。`version` が送られず、入力エラーになっています。この書き忘れは、`mvn test` では見つかりません。

<details markdown="1">
<summary>表を埋めたら開く：2回目に起きたこと</summary>

{% include figure.html src="phase3/update-version.svg" alt="2つのタブがバージョン1で開く。タブ1の保存でバージョン2になる。タブ2の保存はバージョン1を条件とするため0件になり、牛乳を2本買うというタイトルが残る。" caption="同じ操作でも、タブ1が保存したタイトルは消えない" %}

タブ2の保存は止められ、タブ1で保存したタイトルが残りました。ただし、説明の「スーパーで」は、まだ保存されていません。

</details>

#### 仕上げ

1. 「スーパーで」も保存します。タブ2の「一覧に戻る」から「Edit」を開き直し、タイトルが「牛乳を2本買う」になっていることを見てから、説明を書いて「Update」を押します。**タイトルと説明の両方が残る** ことを確かめてください。
2. 2回目にタブ2の保存が止められたのは、なぜですか。画面が送った `version` と、データベースの `version` を使って、自分の言葉で説明してください。

## テストが通らないとき

見直すのは、**いま進めている区切りで変えたファイル** です。前の「確認」まで成功していたなら、それより前に書いたところは、ほとんどの場合、見直さなくて構いません。

**手順1：コンパイルエラーをなくす**

`mvn test` の結果に `COMPILATION ERROR` と出たら、テストはまだ1つも動いていません。`[ERROR]` の行に出ているファイル名と行番号を見て、**下の層から** 直します（Model・Repository → Service → Controller → テスト）。上の層が、下の層のメソッドを呼んでいるからです。Repository のメソッド名を書き間違えると、正しく書いた Service の方にもエラーが出ます。

> `src/main/java` にエラーが残っている間は、テストのコードのエラーは出ません。`src/main/java` を直したあとに、テストのエラーが新しく出てきても、直し方を間違えたわけではありません。続けて、テストを直してください。

**手順2：テストクラスを、下の層から1つずつ通す**

`-Dtest=` のあとにクラス名を書くと、そのクラスのテストだけが動きます。上から1行ずつ実行し、**失敗したら、そのクラスが通るまで直してから、次の行に進みます。**

```
mvn test -Dtest=AccountRepositoryTest
mvn test -Dtest=TodoRepositoryTest
mvn test -Dtest=TodoServiceImplTest
mvn test -Dtest=TodoControllerTest
```

区切り1では、`AccountRepositoryTest` はまだありません。2行目から実行してください。

**手順3：失敗したクラスと区切りから、見直すファイルを決める**

| 失敗したクラス | 区切り1 | 区切り2 | 区切り3 | 区切り4 |
|---|---|---|---|---|
| `AccountRepositoryTest` | ― | `AccountRepository.xml` の `create` | ― | ― |
| `TodoRepositoryTest` | ― | `TodoRepository.xml` の `TODO` の2か所 | `TodoRepository.xml`（置き換えた3か所） | `TodoRepository.xml` の `update`、`TestData.java` |
| `TodoServiceImplTest` | `TodoServiceImpl.java`（メッセージコード） | `TodoServiceImpl.java` の `findOne`、`Todo.java` の `isOwnedBy` | `TodoServiceImpl.java` の `update` | `TodoServiceImpl.java` の `update` と `save` |
| `TodoControllerTest` | `TodoController.java` | `TodoController.java` の `TODO` の4か所 | `TodoController.java` の `updateForm` と `update`、`TodoForm.java` | `TodoForm.java` の `version`、`TodoServiceImpl.java` の `update` |

どのクラスでも、自分で書いたテストが失敗しているなら、そのテストのコードも見直します。

次のように失敗したときは、原因がほかの場所にあります。

| 失敗のしかた | 原因と、見直すところ |
|---|---|
| `AccountRepositoryTest` が3件とも失敗する | データベースへの接続か、アプリの設定の読み込みで止まっています。コンソールの `Caused by:` を見ます。`Connection to localhost:5432 refused` なら、PostgreSQL が動いていません。`SAXParseException` なら、XML のタグの閉じ忘れなどです。`TodoRepository.xml` の間違いでも、ここで失敗します |
| `AccountRepositoryTest` の `初期データのdemoユーザーを取得できる` だけが失敗する | まず、`SELECT username, password, first_name, last_name FROM account WHERE username = 'demo';` で、登録されている値を確かめます。1行も出なければ、`data.sql` を実行します（Day16 の演習1）。`data.sql` と違う値があれば、その列を `UPDATE` で直します。値が正しければ、`AccountRepository.xml` の `resultMap` と `findById` を見直します |
| `TodoRepositoryTest` が全部失敗し、`username` の列がないというエラーが出る | テーブルが Day16 の形のままです。演習2の `migration-day17.sql` を実行します |
| 区切り2で、`username` の列の値が NULL というエラーが出る | `TodoRepository.xml` の `create` に `username` が入っているか、`TodoController.java` の `create` で持ち主を入れているかを見直します |
| `TodoControllerTest` で `View name expected:<…> but was:<common/error/…>` と出る | 途中で例外が起きて、エラー画面になっています。コンソールを上に戻り、`level:ERROR` の行で例外の内容を確かめます |

> **テストで分からないこと**：JSP の書き間違いと、メッセージファイルの書き忘れは、`mvn test` では見つかりません。このテストでは JSP を表示せず、メッセージの文言も比べていないからです。この2つは、区切りの終わりに、ブラウザで確かめます。

---

## 解説と補足

### 今日変えたところ（区切りと層）

| 層 | 区切り1：メッセージ | 区切り2：持ち主 | 区切り3：説明と更新 | 区切り4：楽観ロック |
|---|---|---|---|---|
| テーブル | ― | 3つの列を足す | （区切り2で足した `todo_description` を使う） | （区切り2で足した `version` を使う） |
| Model | ― | `username`、`isOwnedBy` | `todoDescription` | `version` |
| Repository | ― | 自分の一覧と件数 | 説明の読み書き | `version` が同じときだけ更新 |
| Service | メッセージコード | `findOne` で持ち主を確かめる | `update` | `save` で、更新できなければ業務エラー |
| Controller・Form | メッセージコード | ログイン中のユーザーを渡す | 更新画面の表示と更新 | `version` を Form に入れる |
| 画面 | ― | ― | 一覧の表、更新画面 | `version` を送り返す |

縦に見ると、1つの機能を足すために、テーブルから画面までの層を直したことが分かります。

### 楽観ロックと悲観ロック

| | 楽観ロック（今日） | 悲観ロック（Day18） |
|---|---|---|
| 考え方 | 同時に更新されることはめったにない。更新するときに確かめる | 同時に更新されるかもしれない。先にロックして、ほかを待たせる |
| 方法 | `version` 列。`UPDATE … WHERE version = ?` | `SELECT … FOR UPDATE` |
| ぶつかったとき | あとの人がエラー（やり直してもらう） | あとの人が待つ |
| 向いている場面 | 画面を開いてから送信するまで時間がかかる更新 | 1回のリクエストの中で、数えてから登録するような処理 |
