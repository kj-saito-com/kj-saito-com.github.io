---
layout: default
title: "Day 20: 総合演習（動作確認、例外処理、テストとレビュー、追加課題）"
---
# Day 20: 総合演習（動作確認、例外処理、テストとレビュー、追加課題）

## 学習の目的と背景

Day19 で、ToDo アプリは統一仕様のとおりに完成しました。最終日の今日は、作ったアプリを **仕事として引き渡せる状態か** という目で見直し、最後に自分で機能を1つ足します。

配属先では、「動くものを作る」だけでなく、次のことが求められます。

| 求められること | 今日の演習 |
|---|---|
| 仕様書のとおりに動くことを、自分で確かめて説明できる | 演習1：仕様と動きの照合 |
| うまくいかなかったときに、利用者に何が表示され、何が記録されるかを知っている | 演習2：例外処理とログ |
| 自分のテストが、何を守っているかを説明できる | 演習3：業務ルールとテストの対応 |
| 他人のコードを読んで、問題を見つけられる | 演習4：コードレビュー |
| 新しい要件を、全部の層に落とし込める | 演習5：追加課題（期限日） |
| 学んだことを振り返り、次に学ぶことを決められる | 演習6：振り返り |

**前提**

- Day19 の演習が終わり、`mvn test` が全部成功していること（`Tests run: 44`）
- 今日の作業用のブランチ（`day20`）を作っておくこと（前の日のプルリクエストがまだマージされていないときは、[Gitによる資産管理](../phase0/git.md)の「6.5 前の日のレビューを待っているときの始め方」の手順で作ります）

> 演習の順番は、上から進めるのがおすすめです。時間が足りないときは、演習1・2・4を先に行い、演習5（追加課題）は時間の許す範囲で進めてください。

---

## 1. 仕様と動きの照合

仕様書（[カリキュラム統一仕様](../spec.md)の「5. ToDoアプリの仕様」）には、機能（F01〜F09）と業務ルール（B01〜B07）が書いてあります。テストが全部成功していても、それだけで「仕様どおり」とは言えません。

- テストは、自分が思いついたことしか確かめていません。
- 画面の文言、表示の順番、リンクの行き先など、テストで確かめていないことがあります。

そこで、仕様書の1行ずつについて、**どうやって確かめたか（テスト名、またはブラウザでの手順）** と **結果** を表にします。これは、業務で「テスト仕様書」「テスト結果報告」と呼ばれるものの、ごく小さな形です。

## 2. 例外処理の整理

### 2.1 3種類の「うまくいかない」

アプリでは、うまくいかないことが起こります。TERASOLUNA では、それを次の3種類に分けて扱います。

| 種類 | 例 | 原因 | 利用者に見せるもの | ログ |
|---|---|---|---|---|
| **業務エラー** | 未完了が5件ある（B01）、ほかの画面で更新済み（B05） | 利用者の操作が業務ルールに合わない（アプリは正しく動いている） | 同じ画面に、どうすればよいかが分かるメッセージ | 警告（WARN）。アプリは正しく動いているので、監視ログには出さない |
| **入力エラー** | タイトルが空、パスワードが短い | 入力の形が正しくない | 入力欄の横にメッセージ | 出さない |
| **システムエラー** | データベースが止まっている、プログラムの誤り | アプリやサーバーの問題（利用者には直せない） | 「システムエラーが発生しました」の画面（詳しい原因は見せない） | エラー（ERROR）。調査のための詳しい情報を残す |

さらに、**「見つからない」**（`ResourceNotFoundException`）は、URL の ID が存在しない・他人のものの場合で、404 の画面を表示します（Day17 の B03）。

### 2.2 このアプリでの扱い

| 例外 | 投げるところ | 受け取るところ | 結果 |
|---|---|---|---|
| `BusinessException` | Service | Controller の `try`〜`catch` | 同じ画面に戻り、`<t:messagesPanel />` にメッセージ |
| 入力チェックのエラー | Bean Validation・Validator | Controller の `BindingResult` | 同じ画面に戻り、`<form:errors>` にメッセージ |
| `ResourceNotFoundException` | Service（`findOne`） | TERASOLUNA の `SystemExceptionResolver` | 404：`common/error/resourceNotFoundError.jsp` |
| それ以外の例外（データベースの接続エラーなど） | どこでも | `SystemExceptionResolver` | 500：`common/error/systemError.jsp` |

- `SystemExceptionResolver` は、ブランクプロジェクトの `SpringMvcConfig` に設定されています。Controller で受け取らなかった例外を、例外の種類ごとにエラー画面に振り分けます。
- 振り分けるときに、例外の種類ごとに **例外コード**（`e.xx.fw.5001`、`e.xx.fw.9001` など。`ApplicationContextConfig` の `exceptionCodeResolver`）を決めて、画面とログに出します。
- Service から `BusinessException`・`ResourceNotFoundException` が投げられると、ブランクプロジェクトの `TodoDomainConfig` にある `ResultMessagesLoggingInterceptor`（`@Service` のクラスに AOP で差し込まれる。Day11）が、警告（WARN）のログを出します。Controller で `catch` したかどうかに関係なく記録されます。
- Controller で `BusinessException` を `catch` するのは、同じ画面に戻して入力をやり直してもらうためです。`catch` しなかった業務エラーは、`common/error/businessError.jsp`（業務エラーだけを出す画面）になります。

### 2.3 ログ

ブランクプロジェクトの `logback.xml` で、ログは次の3か所に出ます。

| 出力先 | 中身 |
|---|---|
| コンソール（Eclipse の Console ビュー） | アプリケーションのログ全部。例外のスタックトレースも出る |
| `log/todo-application.log` | コンソールと同じ |
| `log/todo-monitoring.log` | システムエラーだけ（**監視ログ**）。運用では、このファイルを監視して、エラーが出たら担当者に知らせる |

ログの各行には、`X-Track:aefed0502ed64eb18019e8e2fcd45ac8` のような **トラッキングID** が付きます。1つのリクエストの中で出たログには同じ ID が付くので、監視ログのエラーから、同じ ID でアプリケーションのログを探せば、そのリクエストで何が起きたか（どの URL で、どの SQL を実行していたか）が分かります。

> `log` フォルダの場所は、Tomcat を起動したフォルダ（作業ディレクトリ）からの相対パスです。Eclipse から起動したときに見つからないときは、Console ビューのログを見てください。

## 3. テストが守っているもの

Day13 から、各層でテストを書いてきました。テストの価値は、「**コードを壊したときに、ちゃんと失敗してくれるか**」で決まります。いつでも成功するテストは、何も守っていません。

演習3では、業務ルールのコードを **わざと壊して**、どのテストが失敗するかを確かめます。これは **ミューテーションテスト** と呼ばれる考え方を、手で試すものです。壊しても1つも失敗しなければ、その業務ルールはテストで守られていないことが分かります。

## 4. コードレビューの観点

コードレビューは、ほかの人が書いたコードを読んで、問題を指摘することです。このカリキュラムで学んだことから、ToDo アプリのような Web アプリで最低限見るべき観点をまとめます。

| 観点 | 確かめること | 学んだ Day |
|---|---|---|
| 層の役割 | 業務ルールは Service、画面の都合は Controller・Form。Controller から Repository を直接呼んでいないか | 12・14・15 |
| 認可 | ログイン中のユーザーを `@AuthenticationPrincipal` から取っているか（画面から送られた値を信じていないか）。他人のデータを扱えないか | 16・17 |
| SQL インジェクション | MyBatis で `${…}` ではなく `#{…}` を使っているか。`LIKE` の値をエスケープしているか | 9・13・18 |
| XSS | 画面に出す値を `f:h()`（または `<spring:eval>`、`<form:…>`）でエスケープしているか | 15 |
| CSRF・HTTP メソッド | データを変える操作は POST で、`<form:form>` を使っているか（CSRF トークンが付く） | 11・16 |
| PRG | POST のあとは、画面を返さずにリダイレクトしているか | 15 |
| トランザクション | データを変える Service のメソッドが、読み取り専用（`readOnly = true`）になっていないか。ロックを使う処理がトランザクションの中にあるか | 10・14・18 |
| 同時に操作されたとき | 楽観ロックの結果（更新件数）を確かめているか。件数を数えてから登録する処理で、先にロックしているか | 10・17・18 |
| メッセージ | 文言をコードに直接書かず、メッセージコードを使っているか | 17 |
| 性能 | ループの中で SQL を何度も実行していないか。検索の条件にインデックスがあるか | 9 |
| テスト | 業務ルールごとに、成功する場合と失敗する場合のテストがあるか | 13〜19 |

> レビューでは、問題の重さも伝えます。セキュリティやデータが壊れる問題（認可、SQL インジェクション、楽観ロック）は「必ず直す」、読みやすさや書き方の好みは「できれば直す」のように、重さを分けて書くと、直す人が優先順位を決めやすくなります。

## 5. 追加課題：期限日

仕様書にない機能を、自分で設計から作ります。統一仕様に、次の機能（F10）と業務ルール（B08）を足します。

| No | 機能 | 説明 |
|---|---|---|
| F10 | 期限日 | ToDo に期限日（なくてもよい）を付ける。作成フォームと更新画面で入力でき、一覧に表示する。未完了で、期限日が今日より前の ToDo には「期限切れ」と表示する |

| No | ルール | 違反したとき |
|---|---|---|
| B08 | 期限日は、**作成するときに** 過去の日付にできない | 入力チェックのエラー（「期限日には今日以降の日付を入力してください。」） |

> B08 を更新のときにはチェックしないのは、期限を過ぎた ToDo のタイトルや説明を直そうとしたときに、期限日まで直さないと保存できないのは不便だからです。仕様を決めるときは、このように「どんな場面で困るか」を考えます。

**画面のイメージ（一覧）**

| タイトル | 説明 | 期限日 | 作成日時 | 操作 |
|---|---|---|---|---|
| 報告書を書く | | 2026/12/24 | 2026/12/02 10:00 | Edit Finish Delete |
| 牛乳を買う | 2本 | 2026/12/01 **期限切れ** | 2026/11/30 09:00 | Edit Finish Delete |

---

## 実践課題（演習）

### 演習1: 仕様と動きを照合する（難易度：基本）

#### 課題

1. `schema.sql` → `data.sql` を実行して、データベースを最初の状態にします。

   > **実行する前に**：`schema.sql` は `todo` と `account` のテーブルを消して作り直すので、Day19 までに作った ToDo と、登録したアカウント（`demo` 以外）は **すべて消えます**。この `todo` データベースは研修の演習用なので、消えても困らなければ、そのまま実行してください。
   >
   > 残しておきたいデータがあるときは、先に、データだけをファイルに書き出しておきます。書き出し先は、**リポジトリの外**（自分のホームフォルダ）にします。リポジトリの中に置くと、`git status` に表示され続け、パスワードのハッシュ値が入ったファイルを誤ってコミットするおそれがあるからです。コマンドは `（リポジトリ）\todo` フォルダで実行します（Macで `command not found: pg_dump` になる場合は、[開発環境の準備](../phase0/setup.md)の4節「PostgreSQLを入れる」の、`PATH` を足す手順を行ってください）。
   >
   > ```
   > Windows（コマンドプロンプト）：
   > pg_dump -h localhost -U todo -d todo --data-only -f "%USERPROFILE%\day19-backup.sql"
   >
   > Mac（ターミナル）：
   > pg_dump -h localhost -U todo -d todo --data-only -f ~/day19-backup.sql
   > ```
   >
   > 演習が終わってから元に戻すときは、`schema.sql` を実行したあとに、`data.sql` の代わりにこのファイルを実行します（`demo` もこのファイルに入っています）。演習5でテーブルに列を足す前に戻してください。
   >
   > ```
   > Windows（コマンドプロンプト）：
   > psql -h localhost -U todo -d todo -f src/main/resources/database/schema.sql
   > psql -h localhost -U todo -d todo -f "%USERPROFILE%\day19-backup.sql"
   >
   > Mac（ターミナル）：
   > psql -h localhost -U todo -d todo -f src/main/resources/database/schema.sql
   > psql -h localhost -U todo -d todo -f ~/day19-backup.sql
   > ```
   >
   > 使い終わった `day19-backup.sql` は、削除してかまいません。

2. 次の表を、Excel かテキストファイルに写し、すべての行の「確かめ方」と「結果」を埋めてください。「確かめ方」には、それを確かめているテストの名前か、ブラウザでの手順を書きます。テストがないものは、ブラウザで確かめます。

| No | 仕様（統一仕様の 5.1・5.2） | 確かめ方 | 結果（OK／NG） |
|---|---|---|---|
| F01 | 自分の ToDo を新しい順に10件ずつ表示する。タイトル・完了状態で絞り込める | | |
| F01 | 最後のページより後ろを開くと「このページにはToDoがありません」と1ページ目へのリンク | | |
| F02 | タイトルと説明を入力して作成する | | |
| F03 | 完了にする | | |
| F04 | 削除する（確認ダイアログあり） | | |
| F05 | ログイン・ログアウト | | |
| F06 | アカウント情報を表示する | | |
| F07 | タイトルと説明を変更する | | |
| F08 | 完了済みを未完了に戻す | | |
| F09 | アカウントを登録する | | |
| B01 | 未完了は5件まで（作成と、未完了に戻すの両方） | | |
| B02 | 完了済みは完了にできない | | |
| B03 | 他人の ToDo は見る・更新・完了・削除のどれもできない | | |
| B04 | 未完了は未完了に戻せない | | |
| B05 | ほかの画面で先に更新されていたら更新できない | | |
| B06 | ユーザー名は重複できない | | |
| B07 | パスワードはハッシュ化して保存する | | |

3. NG があったら、原因を調べて直してください。直したら、その場合のテストを足します（同じ誤りが二度と起きないようにするため）。

#### 実装ヒント

1. B02 は、画面では完了済みの ToDo に Finish ボタンが出ないので、ブラウザでは確かめにくいルールです。どうやって確かめるかを考えてください（テストで確かめる、2つのタブを使う、など）。
2. B03 の「完了」は、他人の ToDo が画面に出ないので、ボタンから押せません。ブラウザの開発者ツール（F12）の「Elements」で、自分の ToDo の Finish ボタンのフォームにある隠し項目 `todoId` の値を、他人の ToDo の ID（`SELECT todo_id, username FROM todo;` で調べる）に書き換えてから押してみてください。画面から送られる値は、利用者がいくらでも書き換えられることが分かります。

### 演習2: 例外が起きたときの画面とログを確かめる（難易度：基本）

#### 課題

アプリを起動し、`demo` でログインしてから、次の3つを試してください。それぞれについて、**画面に表示されたもの**（タイトル、例外コード、メッセージ）と、**Console ビュー（またはログファイル）に出たもの** を記録します。

1. **見つからない**：`http://localhost:8080/todo/todo/updateForm?todoId=nothing` を開く。
2. **業務エラー**：未完了を5件にしてから、もう1件作成する。
3. **システムエラー**：PostgreSQL を止めてから、一覧を開く（Windows は「サービス」アプリで `postgresql-x64-18` を停止、Mac は Postgres.app で「Stop」。終わったら必ず開始に戻す）。

さらに、次の問いに答えてください。

4. 3. で表示された画面に、データベースのエラーの詳しい内容（接続先のホスト名やポート番号など）が表示されないのはなぜですか。
5. 3. のログに出ている `X-Track` の値で `todo-application.log` を検索すると、何が分かりますか。

### 演習3: 業務ルールとテストの対応を確かめる（難易度：応用）

#### 課題

1. 次の表の「テスト」の列を、自分のプロジェクトのテストの名前で埋めてください。1つのルールに、層の違うテストが複数あってもかまいません。

| ルール | テスト（クラス名.メソッド名） |
|---|---|
| B01 | |
| B02 | |
| B03 | |
| B04 | |
| B05 | |
| B06 | |
| B07 | |

2. **始める前に、ここまでの自分の修正をコミットします。** 演習1で直したところなどが未コミットのまま、手順3の `git checkout -- ファイル名` を実行すると、テストのために壊した変更と一緒に、自分の修正も消えてしまいます。

```
git status
git add src
git commit -m "Day20 演習1・2"
```

   `git status` で、変更が残っていない（`nothing to commit, working tree clean`）ことを確かめてから進みます。
3. 次の3つの「壊し方」を **1つずつ** 試し、`mvn test` で失敗するテストを記録してください。1つ試したら、`git checkout -- ファイル名` で、手順2でコミットした時点に戻してから次を試します。

| No | 壊し方 | 失敗したテスト |
|---|---|---|
| ① | `TodoServiceImpl` の `checkUnfinishedCount` の `>=` を `>` に変える | |
| ② | `TodoRepository.xml` の `update` から `AND version = #{version}` の行を消す | |
| ③ | `TodoServiceImpl` の `findOne` から `.filter(todo -> todo.isOwnedBy(username))` を消す | |

4. 壊しても1つも失敗しなかったものがあれば、その業務ルールを守るテストを足してください。

### 演習4: コードレビュー（難易度：応用）

#### 課題

新しく配属された同期が、「タイトルで検索して、見つかった ToDo をまとめて完了にする（一括完了）」機能を作り、レビューを頼んできました。次のコードを読んで、問題をできるだけ多く見つけてください。それぞれ、**何が問題か**、**どんなことが起こるか**、**どう直すか** と、**重さ**（必ず直す／できれば直す）を書きます（問題は8つ以上あります）。

**`TodoController`（足されたメソッド）**

```java
    /** 一括完了：タイトルに keyword を含む自分の未完了のToDoを、まとめて完了にする。 */
    @GetMapping("finishAll")
    public String finishAll(@RequestParam("keyword") String keyword,
            @RequestParam("username") String username, Model model) {
        int count = todoService.finishAll(keyword, username);
        model.addAttribute(ResultMessages.success().add(ResultMessage.fromText(count + "件を完了にしました。")));
        return "todo/list";
    }
```

**`TodoServiceImpl`（足されたメソッド）**

```java
    @Override
    @Transactional(readOnly = true)
    public int finishAll(String keyword, String username) {
        List<Todo> todos = todoRepository.findByTitle(keyword, username);
        for (Todo todo : todos) {
            todo.setFinished(true);
            todoRepository.update(todo);
        }
        return todos.size();
    }
```

**`TodoRepository.xml`（足された SQL）**

```xml
    <select id="findByTitle" resultMap="todoResultMap">
        SELECT <include refid="selectColumns" />
        FROM todo
        WHERE username = #{username}
          AND finished = false
          AND todo_title LIKE '%${keyword}%'
    </select>
```

**`todo/list.jsp`（足された部分）**

```jsp
        <%-- 一括完了の結果。完了にしたToDoのタイトルを並べる --%>
        <c:forEach items="${finishedTodos}" var="todo">
            <span>${todo.todoTitle}</span>
        </c:forEach>
        <a href="${pageContext.request.contextPath}/todo/finishAll?keyword=${keyword}&username=${username}">まとめて完了</a>
```

#### 実装ヒント

1. 「4. コードレビューの観点」の表を、上から1つずつ当てはめてみてください。
2. 「どんなことが起こるか」は、悪意のある人が使った場合と、普通の人がうっかり操作した場合の両方を考えます。

### 演習5: 追加課題：期限日（難易度：発展）

#### 課題

「5. 追加課題：期限日」の F10・B08 を作ってください。Day17 と同じく、**テーブル → Model・Repository → Service → Controller・Form → 画面 → テスト** の順に、全部の層を直します。

**① 設計（コードを書く前に）**

次の表を埋めてから、コードを書き始めてください。設計を先に書くと、直し忘れの層に気づきやすくなります。

| 層 | ファイル | 変えること |
|---|---|---|
| テーブル | | |
| Model | | |
| Repository | | |
| Service | | |
| Form・Controller | | |
| 画面 | | |
| メッセージ | | |
| テスト | | |

**② テーブル**

`src/main/resources/database/migration-day20.sql` に、`todo` テーブルに `due_date`（`DATE`、空でもよい）を足す SQL を書いて実行します。`schema.sql` にも同じ列を足します。今までの ToDo は消さないでください。

**③ 期限切れの判定**

期限切れかどうかは、`Todo` に次のメソッドを作って判定します。

```java
    /**
     * 期限切れかどうかを返す。未完了で、期限日が today より前なら期限切れ。
     * @param today 今日の日付
     * @return 期限切れなら true
     */
    public boolean isOverdue(LocalDate today) {
        // TODO
        return false;
    }
```

`LocalDate.now()` をメソッドの中で呼ばず、今日の日付を引数で受け取るのは、テストで「今日」を自由に決められるようにするためです（中で `LocalDate.now()` を呼ぶと、テストの結果が実行した日によって変わってしまいます）。

`src/test/java` の `com.example.todo.domain.model` パッケージに、次のテストを作り、`TODO` を埋めてください（雛形のままだと `fail` で失敗します）。Spring もデータベースも使わない、普通の JUnit のテストです。

```java
package com.example.todo.domain.model;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.fail;

import java.time.LocalDate;

import org.junit.jupiter.api.Test;

class TodoTest {

    static final LocalDate TODAY = LocalDate.of(2026, 12, 2);

    @Test
    void 未完了で期限日が今日より前なら期限切れ() {
        assertTrue(todo(false, TODAY.minusDays(1)).isOverdue(TODAY));
    }

    @Test
    void 期限日が今日なら期限切れではない() {
        // TODO
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 完了済みや期限日なしなら期限切れではない() {
        // TODO：完了済みで期限日が昨日、未完了で期限日なし（null）の2つ
        fail("未実装：テストを書いたら、この行を消す");
    }

    private Todo todo(boolean finished, LocalDate dueDate) {
        Todo todo = new Todo();
        todo.setFinished(finished);
        todo.setDueDate(dueDate);
        return todo;
    }
}
```

**④ 画面の入力と表示**

- 入力欄は `<form:input path="dueDate" type="date" />` にします。ブラウザがカレンダーを表示し、`2026-12-24` の形（ISO 形式）で送ってきます。
- Form の `dueDate` は `LocalDate` にし、`@DateTimeFormat(iso = DateTimeFormat.ISO.DATE)` を付けて、その形で受け取ります。
- B08 は、Bean Validation の `@FutureOrPresent`（今日か、それより後）を、**作成のときだけ** チェックするグループに付けます。
- 一覧では、期限日を `yyyy/MM/dd` の形で表示します（`Todo` の `dueDate` に `@DateTimeFormat(pattern = "yyyy/MM/dd")` を付けて `<spring:eval>` で表示する。Day17 の作成日時と同じ方法）。
- 期限切れの判定には今日の日付が必要です。Controller の `list` で `model.addAttribute("today", LocalDate.now());` を入れておくと、JSP で `${todo.isOverdue(today)}` と書けます（EL では、引数のあるメソッドも呼べます）。

**⑤ テスト**

③の `TodoTest` のほかに、次を確かめるテストを足してください。

- Repository：期限日なしで登録できる、期限日を更新して取り出せる
- Controller：期限日を付けて作成できる、過去の期限日では作成できない（B08）、日付でない値はエラーになる

#### 実装ヒント

1. 日付でない値（`<input type="date">` を使わずに直接送られた「あした」など）は、`LocalDate` に変換できず、**型変換のエラー**（`typeMismatch`）になります。メッセージは `typeMismatch.todoForm.dueDate = {0}は日付で入力してください。` のように書きます。
2. 更新で期限日も変えられるように、`TodoServiceImpl.update` で画面の期限日を `current` に写すのを忘れないでください。`updateForm` でも、今の期限日を Form に入れます。
3. 新しいテストクラスを作らず、今までのテストクラスにメソッドを足してもかまいません。
4. 完成したら、`mvn test` が全部成功することと、ブラウザで、期限日を付けた作成・過去の日付のエラー・更新で期限日を昨日にしたときの「期限切れ」の表示を確かめてください。ブラウザで確かめる前に、未完了の ToDo を **4件以下** にしておきます（演習2で5件にしたままだと、期限日を付けて作成するときに B01 のエラーになります）。

### 演習6: 振り返り（難易度：基本）

#### 課題

次の3つを、それぞれ5行程度で書いてください。研修の最後に、講師や先輩と話すときの材料にします。

1. 20日間で、いちばん分かるようになったこと。Day1 の自分に説明するつもりで書く。
2. まだ自信がないこと。どの Day の、どの演習をやり直せば分かりそうか。
3. 配属先で最初の1か月にやりたいこと（例：配属先のアプリの層の構成を図にする、テストの書き方を先輩のコードで学ぶ）。

---

## 解説と補足

### 20日間で作ったもの

| 期間 | 作ったもの・学んだこと |
|---|---|
| Day1〜5 | Java の基本（コレクション、ラムダ式、例外、Stream） |
| Day6〜10 | SQL（テーブル設計、JOIN、集計、インデックス、トランザクションとロック） |
| Day11 | Web アプリの仕組み、Spring の DI と AOP |
| Day12〜16（1周目） | 公式チュートリアルの範囲：ToDo の作成・完了・削除と、ログイン |
| Day17〜19（2周目） | 持ち主、更新と楽観ロック、検索とページ切り替え、行ロック、アカウント登録 |
| Day20 | 仕様との照合、例外処理とログ、テストとレビュー、追加課題 |

### この先に学ぶとよいこと

このカリキュラムでは扱っていませんが、業務でよく使うものです。配属先で使っているものから学んでください。

- **TERASOLUNA の開発ガイドライン**：このカリキュラムの内容のほとんどは、ガイドラインに詳しい説明があります（入力チェック、例外ハンドリング、ページネーション、排他制御、認証・認可）。困ったときは、まずガイドラインの該当する章を読んでください。
- **ファイルのアップロード・ダウンロード、CSV の出力**
- **REST API**（画面ではなく JSON を返す Controller）
- **バッチ処理**（TERASOLUNA Batch）
- **Spring Boot**：設定の多くを自動で行う、Spring の使い方の1つ。新しいシステムで多く使われています

## 解答例

<a href="answers/day20">解答例はこちら</a>
