---
layout: default
title: "発展B：期限日を設計して追加する"
---
# 発展B：期限日を設計して追加する

Day19 の完成形（44件成功）から独立して進めます。開始前に変更をコミットし、Day19 の最終コミット（Day20 でアプリやテストを直した人は、Day20 の最終コミット）を起点に `git switch -c extra-deadline 起点のコミットID` で新しいブランチを作ります。`起点のコミットID` は `git log --oneline` で調べた値に置き換えます。ブランチを切り替えてもデータベースは切り替わりません。両方試す場合は、先に発展A、次に列を増やす発展Bの順がおすすめです。

切り替えたら、`todo` フォルダで `mvn clean test` を実行します。別のブランチでコンパイルしたクラスを消してから、44件が成功することを確かめます（Day20 でテストを足した人は、その分だけ多くなります）。

## 要件

作成日の検索と、これから追加する期限日の入力を区別します。作成日は登録した瞬間、期限日はその ToDo をいつまでに済ませたいかです。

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

## 実践課題

上の要件の F10・B08 を作ってください。Day17・18 の区切り（持ち主、説明と更新、楽観ロック）と同じく、1つの機能のために、**テーブル → Model・Repository → Service → Controller・Form → 画面** の順に、下の層から直します。テストも、層ごとに足します。

**① 設計（コードを書く前に）**

次の表を埋めてから、コードを書き始めてください。設計を先に書くと、直し忘れの層に気づきやすくなります。②〜⑤の折りたたみには具体的な作り方が入っているので、表を埋めるまで開かないでください。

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

表を埋めたら、②〜⑤の折りたたみを開いて、自分の表と比べます。表になかったものは、同じ表に書き足してから実装に進みます。名前や書き方が違っていても、要件を満たしていれば漏れではありません。

**完了の条件**

- F10・B08 のとおりに動き、今までの ToDo が消えずに残っている
- 期限日に日付でない値が送られたときも、入力チェックのエラーとして表示される
- 層ごとにテストを足し、`mvn test` で失敗が0件になる（解答例では **52件**。テストの分け方や足した数で変わるので、件数は同じでなくてもかまいません）
- ブラウザで、期限日を付けた作成・過去の日付のエラー・更新で期限日を昨日にしたときの「期限切れ」の表示を確かめた

**② テーブルと Repository**

期限日を保存し、取り出せるようにします。今までの ToDo は消さないでください。

<details markdown="1">
<summary>①の表を埋めたら開く：テーブルと Repository の実装ヒント</summary>

- `src/main/resources/database/migration-day20.sql` に、`todo` テーブルに `due_date`（`DATE`、空でもよい）を足す SQL を書いて実行します。`schema.sql` にも同じ列を足します。
- `TodoRepository.xml` では、列とフィールドの対応（`resultMap`）、取り出す列（`selectColumns`）、登録（`create`）、更新（`update`）の4か所に期限日を足します。

</details>

**③ 期限切れの判定**

未完了で、期限日が今日より前の ToDo を「期限切れ」と判定できるようにします。

<details markdown="1">
<summary>①の表を埋めたら開く：判定の実装ヒントと、テストの雛形</summary>

`Todo` に、期限日のフィールド `dueDate`（`LocalDate`）と、そのゲッター・セッターを足します。期限切れかどうかは、`Todo` に次のメソッドを作って判定します。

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

</details>

**④ 画面の入力と表示**

作成フォームと更新画面で期限日を入力でき、一覧で期限日と「期限切れ」を見られるようにします。

<details markdown="1">
<summary>①の表を埋めたら開く：Service・Form・Controller・画面・メッセージの実装ヒント</summary>

- 入力欄は、作成フォーム（`list.jsp`）と更新画面（`updateForm.jsp`）の両方に、`<form:input path="dueDate" type="date" />` で足します。エラーを表示する `<form:errors>` も並べます。ブラウザがカレンダーを表示し、`2026-12-24` の形（ISO 形式）で送ってきます。
- Form の `dueDate` は `LocalDate` にし、`@DateTimeFormat(iso = DateTimeFormat.ISO.DATE)` を付けて、その形で受け取ります。
- B08 は、Bean Validation の `@FutureOrPresent`（今日か、それより後）を、**作成のときだけ** チェックするグループに付けます。
- 一覧では、期限日を `yyyy/MM/dd` の形で表示します（`Todo` の `dueDate` に `@DateTimeFormat(pattern = "yyyy/MM/dd")` を付けて `<spring:eval>` で表示する。Day18 の作成日時と同じ方法）。
- 期限切れの判定には今日の日付が必要です。Controller の `showPage` で `model.addAttribute("today", LocalDate.now());` を入れておくと、JSP で `${todo.isOverdue(today)}` と書けます（EL では、引数のあるメソッドも呼べます）。
- 更新で期限日も変えられるように、`TodoServiceImpl.update` で画面の期限日を `current` に写すのを忘れないでください。`updateForm` でも、今の期限日を Form に入れます。
- 日付でない値（`<input type="date">` を使わずに直接送られた「あした」など）は、`LocalDate` に変換できず、**型変換のエラー**（`typeMismatch`）になります。メッセージは `typeMismatch.todoForm.dueDate = {0}は日付で入力してください。` のように書きます。B08 のエラー（`@FutureOrPresent`）のキーも、`アノテーション名.todoForm.dueDate` の形です（Day17 の `Size.todoForm.todoTitle` と同じ）。`{0}` に入る項目名（`dueDate = 期限日`）も足します。

</details>

**⑤ テストと動作確認**

層ごとのテストを足し、①の下の「完了の条件」を確かめます。

<details markdown="1">
<summary>①の表を埋めたら開く：足すテストのヒント</summary>

③の `TodoTest` のほかに、次を確かめるテストを足してください。

- Repository：期限日なしで登録できる、期限日を更新して取り出せる
- Controller：期限日を付けて作成できる、過去の期限日では作成できない（B08）、日付でない値はエラーになる

新しいテストクラスを作らず、今までのテストクラスにメソッドを足してもかまいません。解答例の52件は、Day19 の44件に、`TodoTest` 3・Repository 2・Controller 3 の8件を足したものです。

</details>

ブラウザで確かめる前に、変更を反映します。Eclipse の人は Tomcat を再起動します。war ファイルの人は Tomcat を止め、`todo` フォルダで `mvn package` を実行し、`webapps` の `todo.war` を `target/todo.war` で置き換えてから起動します。未完了の ToDo を **4件以下** にしておきます（Day20 の演習2で5件にしたままだと、期限日を付けて作成するときに B01 のエラーになります）。


[解答例で照合する](answers/deadline)
