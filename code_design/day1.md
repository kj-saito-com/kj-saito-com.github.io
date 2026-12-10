---
layout: default
title: 承認先を決めるのは誰？
permalink: /day1.html
---
# Day 1　承認先を決めるのは誰？

**45分（環境準備を除く）**

「画面に出ていた承認先と、申請後に連絡してきた部署が違います。どちらが正しいですか？」

あなたは備品申請アプリの保守担当です。画面に出す承認先と、申請を保存するときに決める承認先を、コードで追います。

## 準備 {#setup}

JDK 21を使います。ターミナル（WindowsはPowerShell）で `java -version` と `javac -version` を実行し、どちらも `21` を含むバージョンが表示されることを確認してください。実行にはJava以外のツールを使いません。

Java・SQL・Spring、アルゴリズムとデータ構造、オブジェクトとメモリの研修で入れた Pleiades の JDK 21 を、そのまま使えます。コマンドが見つからない、または21以外のバージョンが表示される場合は、[Java・SQL・Springの「開発環境の準備」](https://kj-saito-com.github.io/java_sql_spring_curriculum/phase0/setup.html)の2節「コマンドでJavaを使えるようにする」の手順で、JDK 21を使えるようにします。設定したあとは、ターミナルを開き直してから確認します。

配布ファイルは、次のどちらかの方法で用意します。どちらの方法でも、全回の配布ファイルを一つのフォルダに置き、ターミナルでそのフォルダを開いてからコマンドを実行します。

- **リポジトリを取得した場合**：ターミナルで、取得したリポジトリの中の `code_design/exercises` フォルダへ移動します。Day 1〜6と最終課題の配布ファイルは、すべてこのフォルダにあります。
- **ファイルを個別に保存する場合**：作業用のフォルダを一つ作り、各回で案内するファイルをそこに保存します。ファイルのページの「Download raw file」から保存できます。Day 1では、次の3ファイルを保存します。
  - [BeforeExtraction.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/BeforeExtraction.java)
  - [PublishedVersion.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/PublishedVersion.java)
  - [ShareApprovalRule.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/ShareApprovalRule.java)

### コンパイルしてから実行する

どの回も、`javac` でコンパイルしてから、`java` でクラスを実行します。たとえばDay 1の最初のファイルは次の2行です。

```console
javac -encoding UTF-8 BeforeExtraction.java
java BeforeExtraction
```

- 1行目は、ファイルをUTF-8の文字として読み、同じフォルダに `.class` ファイルを作ります。配布ファイルはUTF-8で書かれています。`-encoding UTF-8` を付けると、パソコンの設定によらず、日本語の文字列を書いたとおりに読みます。
- 2行目は、コンパイルしたクラスを実行します。ファイル名の `.java` は付けません。
- `javac` がエラーを表示したら、`java` は実行しないでください。前にコンパイルしたクラスが残っていると、直す前のコードが動いてしまいます。エラーを直してから、1行目からやり直します。
- ファイルを書き換えたら、毎回1行目からやり直します。

各コマンドはWindowsのPowerShellとMacのターミナルで同じです。

Windowsで出力の日本語が `?` になる場合の直し方は、3節「今月の改定で何が起きたか」の実行手順のすぐあとにあります。

## 1. 紙の申請で考える（5分）

紙で備品を申請していた頃、相談窓口の田中さんは「3万円のPCなら課長です」と答えました。その日の午後、実際に連絡してきたのは情報システム部門でした。書類を回す山本さんには「PCは金額にかかわらず情報システム部門へ」という改定が届いていました。

先月、金額の境目が10万円から5万円に変わったときは、二人とも総務の同じ金額表を見ていたので、答えがそろいました。

> なぜ今月は食い違ったのでしょうか。次の改定でも答えがそろうようにするなら、二人はそれぞれ何を知っていればよいでしょうか。

相談窓口に当たるのが、アプリで送信前の承認先を表示する **プレビュー** です。回付係に当たるのが、承認先を決めて書類を保存する **申請受付** です。

## 2. メソッドに名前を付ける（10分）

プレビューができる前のコードです。レビューで「承認先の判定はどこですか？」と聞かれました。`submit` を開いて、金額の確認、承認先の判定、保存を見つけてください。

```console
javac -encoding UTF-8 BeforeExtraction.java
java BeforeExtraction
```

承認先を決める式を、同じクラスの `private` メソッドに移します。先に呼び出し側で名前を決め、必要な引数と戻り値を考えてください。変更は次の範囲です。

- `submit` の判定をメソッド呼び出しに変える
- そのメソッドに判定式を移す
- 金額の確認と保存は引き続き `submit` で行う

直したら、同じ2行でコンパイルしてから実行します。3万円は課長、10万円は部長になり、申請が2件保存されることを確かめます。今回のように受付の中の順序を読みやすくしたい場合は、`private` メソッドまでで変更を終えられます。

<details markdown="1">
<summary>切り出したあとに開く（変更箇所の例）</summary>

`submit` の中では `String approver = determineApprover(amount);` と呼びます。同じクラスに次のメソッドを置きます。

```java
private String determineApprover(int amount) {
    return amount >= 100_000 ? "部長" : "課長";
}
```

</details>

## 3. 今月の改定で何が起きたか（10分）

ここからは、配布した `PublishedVersion.java` を使います。プレビューを追加した担当者は、申請受付の `private` メソッドを呼べなかったので、プレビューにも判定を書きました。両方で使う境目の金額は `ApprovalLimits.MANAGER_LIMIT` に置きました。

先月の改定は定数1か所の変更で済みました。今月は「PCは金額にかかわらず情報システム部門へ」が追加されています。

> `Preview.approverFor` と `RequestIntake.determineApprover` を読み、3万円のPCの承認先を、画面に表示する場合と送信して保存する場合でそれぞれ予想してください。そう考えた行も控えます。

```console
javac -encoding UTF-8 PublishedVersion.java
java PublishedVersion
```

**Windowsで日本語が `?` になる場合**：パソコンの言語の設定によっては、出力の日本語が `?` になります。コンパイルはやり直さずに、PowerShellで次の2行を実行してください。1行目で PowerShell が日本語を受け取れるようにし、2行目で `java` に `"-Dstdout.encoding=UTF-8"` を付けて実行します。PowerShellでは、ダブルクォート（`"`）で囲まないと正しく渡りません。

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
java "-Dstdout.encoding=UTF-8" PublishedVersion
```

日本語の2行が読めれば進めます。1行目の設定は、PowerShellを閉じると元に戻ります。開き直したときは1行目からやり直し、このあとの `java` の行にも `"-Dstdout.encoding=UTF-8"` を付けます。`javac` の行は変えません。

<details markdown="1">
<summary>予想して実行したあとに開く（結果と理由）</summary>

- プレビューは課長と表示する。PCかどうかを見ず、3万円を5万円の境目と比べる。
- 送信すると情報システム部門が承認先として保存される。申請受付では、境目と比べる前にPCかどうかを確認する。

金額表を共有すると、境目を変えるときは値がそろいます。品目の条件が変われば、判定を持つ二つの場所に変更が届く必要があります。

</details>

## 4. 判定を置く場所を決める（15分）

画面と申請受付の両方で、同じ判定を使う方法を比べます。画面でそろう情報は品目と金額です。どの案も、この二つを持つ `ApprovalInput` を受け取ります。

| 案 | プレビューが使う呼び出し | テストで準備するもの | 次のルール改定で見る場所 |
| --- | --- | --- | --- |
| A　申請受付のメソッドを公開する | `intake.determineApprover(input)` | 受付を作り、保存先となるリストを渡す | 申請受付 |
| A′　申請受付に公開静的メソッドを置く | `RequestIntake.determineApprover(input)` | 受付のインスタンスを作らずに呼べる | 申請受付 |
| B　承認ルールのクラスを作る | `rule.approverFor(input)` | 承認ルールを作る | 承認ルール |

どの案もルールの変更箇所は1か所です。案Bでは承認ルールのクラスが一つ増え、その実装を読むときに別のクラスを開きます。この教材では、受付に渡すリストが保存先の代わりです。案Aでは判定だけを呼ぶ場合も受付を作るために必要です。後で承認者を担当者一覧から引くようになった場合、案A′でも照会する部品を引数で受け取れます。案Bなら、照会する部品を承認ルールに渡しておき、プレビューや受付は今までどおり `rule.approverFor(input)` を呼ぶ形を選べます。

### 案Bを手で直す

`ShareApprovalRule.java` を一度動かし、どの確認に `NG` が出るかを見ます。起動時に同じ `ApprovalRule` をプレビューと申請受付に渡す部分は用意してあります。

```console
javac -encoding UTF-8 ShareApprovalRule.java
java ShareApprovalRule
```

1. `RequestIntake.determineApprover` の判定を、`ApprovalRule.approverFor` の `TODO` と直後の `throw` を置き換える。PCの条件を判定する順番も移します。
2. `Preview.approverFor` と `RequestIntake.submit` の承認先を得る箇所から、`rule.approverFor(input)` を呼ぶ。
3. 使わなくなった `RequestIntake.determineApprover` を消す。もう一度コンパイルしてから実行し、3万円のPCと、PC以外の49,999円・50,000円がすべて `OK` になることを確かめる。

<figure>
  <img src="{{ '/assets/approval-routing.svg' | relative_url }}" width="540" height="370" alt="修正前はプレビューと申請受付が別々に判定する。案Bでは両方が承認ルールの判定を使う。">
  <figcaption>初めの場面に戻ると、田中さんと山本さんは、同じ相手に品目と金額を伝えます。相談窓口は案内し、回付係は書類を回します。</figcaption>
</figure>

共有定数を使ってプレビュー側で判断していた `input.amount() >= ApprovalLimits.MANAGER_LIMIT` と、承認ルールに判断を頼む `rule.approverFor(input)` を比べられます。**Tell, Don’t Ask** は、呼び出し側が他の部品に任せられる判断まで引き受けていないかを見るときの考え方です。承認先を受け取って表示することは、引き続きプレビューの仕事です。

## 5. 次の改定に備えて説明を書く（5分）

レビューに返信するつもりで、次の4点を短く書いてください。

1. 金額の改定では答えがそろい、PCの条件を足したときに分かれた理由。
2. 今の要件で選ぶ案と、プレビューがその案で使う部品。
3. 次に品目の条件が変わったときに直す箇所と、選んだ案で増える手間。
4. 受付しかなかった段階で、判定を同じクラスのメソッドに置けた理由。

3案のどれを選んでも、二つの入口で使うルール、依存先、増える手間を説明できれば完了です。

<details markdown="1">
<summary>提出内容を書いたあとに開く（案Bの完成コード）</summary>

[ShareApprovalRule.java の完成版](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/solutions/ShareApprovalRule.java)では、両方が同じルールを呼びます。次の品目追加では承認ルールを直し、プレビューと保存の双方を確認します。紙の例なら、二人が金額表から別々に判断する形から、品目と金額を同じ判断窓口に伝える形に変わったところです。

</details>

参考：[いいコードを書きたければ Tell, Don't Ask](https://qiita.com/kazunoriboy/items/37ca501c93927199e1fd)

{% include course-nav.html next="/day2.html" next_label="Day 2" %}
