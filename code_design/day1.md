---
layout: default
title: 承認先を決めるメソッドを、どのクラスに置く？
permalink: /day1.html
---
# Day 1　承認先を決めるメソッドを、どのクラスに置く？

**本編30分**（このページのコードを読んで進めます。Javaを動かす必要はありません）

手元で動かして確かめる手順と、メソッドを切り出す練習は、ページの最後の「補足：手元で動かす（任意）」にあります。補足の時間は30分に含みません。

## 1. 画面と実際の承認先が違う（5分）

あなたは、社内の備品申請アプリの保守担当です。今月、承認ルールが改定されました。その数日後、利用者から次の問い合わせが届きました。

> 申請画面で、送信する前に承認先が表示されていました。ところが送信したあとに連絡してきたのは、画面に出ていたのとは別の部署でした。どちらが正しいのでしょうか。

コードを開く前に、同じ行き違いを、紙の申請に置き換えて考えます。

### 紙の申請に置き換えると

紙で備品を申請していた頃、相談窓口の田中さんは、申請書を出す前の質問に答えていました。回付係の山本さんは、受け取った申請書を承認者に回していました。どちらも、総務が管理する同じ金額表を見て、5万円未満なら課長、5万円以上なら部長と判断していました。

ある日、3万円の書類棚を買いたい人に、田中さんは金額表を見て「課長です」と答えました。その日の午後、申請者に連絡してきたのは総務課でした。山本さんには「机や棚などの家具は、金額にかかわらず総務課へ」という改定のメモが届いていました。田中さんには届いていませんでした。

先月、金額の境目が10万円から5万円に変わったときは、二人とも同じ金額表を見ていたので、答えがそろいました。

> なぜ今月は答えが食い違ったのでしょうか。次の改定があっても二人の答えがそろうようにするには、どうすればよいでしょうか。思いついたことを一言メモしておきます。

紙の例はここまでです。

## 2. コードのどこで判断が分かれた？（10分）

冒頭の問い合わせに戻ります。問い合わせた人が申請したのは、3万円のPCでした。承認先を決める金額の境目は5万円です。

アプリには、承認先を扱うクラスが二つあります。

- **プレビュー**（`Preview`）：申請画面で、送信する前に承認先を表示する
- **申請受付**（`RequestIntake`）：送信された申請の承認先を決めて、保存する

二つのクラスが使う部品と、それぞれの判定のコードです（配布コード `PublishedVersion.java` からの抜き出し）。

```java
enum Item { PC, OTHER }                          // 品目（PCとそれ以外）
record ApprovalInput(Item item, int amount) {}   // 申請の品目と金額
record Submission(ApprovalInput input, String approver) {}  // 保存する申請

static class ApprovalLimits {
    static final int MANAGER_LIMIT = 50_000;     // 先月、100_000 から 50_000 に変えた
}
```

```java
// プレビュー：送信する前に、承認先を画面に表示する
static class Preview {
    String approverFor(ApprovalInput input) {
        return input.amount() >= ApprovalLimits.MANAGER_LIMIT ? "部長" : "課長";
    }
}
```

```java
// 申請受付：送信された申請の承認先を決めて、保存する
static class RequestIntake {
    private final List<Submission> saved;   // 保存先

    RequestIntake(List<Submission> saved) {
        this.saved = saved;
    }

    Submission submit(ApprovalInput input) {
        String approver = determineApprover(input);
        Submission submission = new Submission(input, approver);
        saved.add(submission);
        return submission;
    }

    private String determineApprover(ApprovalInput input) {
        if (input.item() == Item.PC) {
            return "情報システム部門";
        }
        return input.amount() >= ApprovalLimits.MANAGER_LIMIT ? "部長" : "課長";
    }
}
```

`a ? b : c` は、`a` が成り立てば `b`、成り立たなければ `c` になる式です。

> `Preview.approverFor` と `RequestIntake.determineApprover` を読んで、次の2つを書いてください。
>
> 1. 3万円のPCを申請したとき、画面に表示される承認先と、保存される承認先
> 2. 二つの判定の結果が分かれるのは、品目と金額がどんなときか。そう考えた行も書く

<details markdown="1">
<summary>2つを書いたあとに開く（分かれる条件と理由）</summary>

1. 画面には課長と表示されます。プレビューは品目を見ずに、3万円を5万円の境目と比べるからです。保存される承認先は情報システム部門です。申請受付は、金額と比べる前に、品目がPCかどうかを確かめます。
2. 結果が分かれるのは、品目がPCのときです。金額にはよりません。たとえば10万円のPCなら、画面は部長、保存は情報システム部門です。PC以外では、二つとも同じ式なので、結果はいつも同じです。

コードから分かる事実は、承認先を決める判定が2か所にあることです。金額の境目は `ApprovalLimits.MANAGER_LIMIT` を二つとも使っているので、先月の改定は定数を1か所変えるだけで、両方の答えがそろいました。今月の「PCは金額にかかわらず情報システム部門へ」は、申請受付の判定にだけ足されました。

紙の例に当てはめると、相談窓口の田中さんがプレビュー、回付係の山本さんが申請受付に当たります。金額表は共通の定数で共有できていましたが、品目ごとの判断は、二人が別々に持っていました。

</details>

## 3. 判定するメソッドをどこに置く？（10分）

二つの判定を、一つのメソッドにまとめることにします。申請受付の判定は、すでに `determineApprover` というメソッドになっています。どこに置くかで、次の3案を考えました。どの案でも、判定は `ApprovalInput`（品目と金額）を受け取ります。

**案A：申請受付のインスタンスメソッドを、プレビューからも呼ぶ**

```java
// プレビューの中
var intake = new RequestIntake(new ArrayList<>());
String approver = intake.determineApprover(input);
```

**案A′：申請受付の静的メソッドにして、プレビューからも呼ぶ**

```java
// RequestIntake の中で、static String determineApprover(ApprovalInput input) にする
// プレビューの中
String approver = RequestIntake.determineApprover(input);
```

**案B：承認ルール専用のクラス `ApprovalRule` を作り、プレビューと申請受付の両方から呼ぶ**

```java
// 新しいクラス ApprovalRule に、判定を移す
// プレビューの中（申請受付の submit の中でも同じ呼び方）
String approver = rule.approverFor(input);   // rule は ApprovalRule のインスタンス
```

どの案でも、今回のような承認ルールの改定は、判定を書いた1か所を直せば済みます。差が出るのは、プレビューがどのクラスを呼び、呼ぶ前に何を用意するかです。

> 案A・A′・Bのそれぞれについて、プレビューが呼ぶクラスと、呼ぶ前に用意するものを書いてください。そのうえで、あなたならどの案を選ぶかと、その理由を書いてください。

<details markdown="1">
<summary>選んで理由を書いたあとに開く（3案の比べ方）</summary>

| 案 | プレビューが呼ぶクラス | 呼ぶ前に用意するもの | ルールの改定で開くクラス |
| --- | --- | --- | --- |
| A　受付のインスタンスメソッド | 申請受付 | 申請受付のインスタンス。作るには保存先のリストが要る | 申請受付 |
| A′　受付の静的メソッド | 申請受付 | なし（インスタンスを作らずに呼べる） | 申請受付 |
| B　承認ルール専用のクラス | 承認ルール | 承認ルールのインスタンス | 承認ルール |

選ぶときは、各クラスが何をしているかをコードで確かめます。

- **プレビュー**の `approverFor` は、承認先を受け取って画面に出すためのものです。保存はしません。
- **申請受付**は、コンストラクタで保存先のリスト（`saved`）を受け取り、`submit` で `saved.add` を呼んで申請を保存します。承認先は、保存する申請に書き込むために使います。
- **判定**の `if` と `? :` が見ているのは、品目（`item()`）と金額（`amount()`）だけです。保存先にも、画面にも触りません。

案Aでは、プレビューは判定を一つ頼みたいだけなのに、保存を担当する申請受付を作り、そのために保存先まで用意します。案A′なら申請受付のインスタンスは要りませんが、判定は保存を担当するクラスの中に残ります。次にルールを改定する人は、保存の処理と並んだ判定を探して直します。案Bでは、品目と金額から判定する仕事に、承認ルールという名前の置き場所ができます。プレビューと申請受付は、どちらも判定だけを承認ルールに頼みます。その代わりにクラスが一つ増え、判定を読むときに開くクラスも一つ増えます。

さらに先の変更も考えてみます。たとえば、承認者を担当者の一覧から引くようになったとします。案A′でも、一覧を引く部品を引数で渡せば対応できます。案Bなら、その部品を承認ルールに持たせ、プレビューと申請受付は今までどおり `rule.approverFor(input)` を呼ぶ形を選べます。

どの案を選んでも、判定を1か所にできる理由と、プレビューが何を用意して何を呼ぶかを説明できれば十分です。この教材では、このあと案Bで進めます。Day 2以降も、承認ルールを独立させた形から始めます。

</details>

## 4. 次の改定ではどこを直す？（5分）

案Bで直したあとのコードです。プレビューと申請受付が、同じ `ApprovalRule` の判定を呼びます。

```java
// 承認ルール：品目と金額から、承認先を決める
static class ApprovalRule {
    String approverFor(ApprovalInput input) {
        if (input.item() == Item.PC) {
            return "情報システム部門";
        }
        return input.amount() >= ApprovalLimits.MANAGER_LIMIT ? "部長" : "課長";
    }
}

// プレビュー：承認ルールが決めた承認先を、画面に表示する
static class Preview {
    private final ApprovalRule rule;

    Preview(ApprovalRule rule) {
        this.rule = rule;
    }

    String approverFor(ApprovalInput input) {
        return rule.approverFor(input);
    }
}

// 申請受付：承認ルールが決めた承認先で、申請を保存する
static class RequestIntake {
    private final ApprovalRule rule;
    private final List<Submission> saved;

    RequestIntake(ApprovalRule rule, List<Submission> saved) {
        this.rule = rule;
        this.saved = saved;
    }

    Submission submit(ApprovalInput input) {
        String approver = rule.approverFor(input);
        Submission submission = new Submission(input, approver);
        saved.add(submission);
        return submission;
    }
}
```

アプリを起動するときに `ApprovalRule` を一つ作り、プレビューと申請受付の両方に渡します。

<figure>
  <img src="{{ '/assets/approval-routing.svg' | relative_url }}" width="540" height="370" alt="修正前はプレビューと申請受付が別々に判定する。案Bでは両方が承認ルールの判定を使う。">
  <figcaption>修正前は、プレビューと申請受付がそれぞれ判定していました。案Bでは、どちらも承認ルールに判定を頼みます。</figcaption>
</figure>

次の改定の予定が届きました。「タブレットも、PCと同じく、金額にかかわらず情報システム部門へ」。配布コードの品目にはタブレットがないので、品目を足す想定の変更として考えます。

> 上のコードのどこを直しますか。直したあと、プレビューと申請受付について、どの品目と金額で何を確かめますか。PC、タブレット、金額だけで決まる品目のそれぞれについて書いてください。

<details markdown="1">
<summary>直す場所と確かめることを書いたあとに開く（例）</summary>

直す場所は、品目の一覧 `Item` に `TABLET` を足すことと、`ApprovalRule.approverFor` の品目の条件です。たとえば `if (input.item() == Item.PC || input.item() == Item.TABLET)` にします。プレビューと申請受付は直しません。

確かめることの例です。どれも、画面の表示と、保存された承認先の両方を見ます。

| 品目と金額 | 期待する承認先 | 確かめる理由 |
| --- | --- | --- |
| タブレット 3万円 | 情報システム部門 | 今回足した条件 |
| タブレット 10万円 | 情報システム部門 | 金額が境目以上でも、品目の条件が先に効く |
| PC 3万円 | 情報システム部門 | 前からある条件が変わっていない |
| PC 10万円 | 情報システム部門 | PCも、金額にかかわらず情報システム部門のまま |
| PC・タブレット以外 49,999円 | 課長 | 金額だけで決まる品目の、境目の直前 |
| PC・タブレット以外 50,000円 | 部長 | 金額だけで決まる品目の、境目ちょうど |

判定が1か所にまとまっているので、直すのは品目の一覧と承認ルールだけで、プレビューと申請受付は直しません。

表の確認で分かるのは、プレビューと申請受付がどちらも期待どおりの承認先を返すことまでです。もし判定が2か所に残っていて、両方にタブレットの条件を足していても、表はすべて通ります。同じ承認ルールを使っていることは、コードで確かめます。`Preview.approverFor` と `RequestIntake.submit` がどちらも `rule.approverFor(input)` を呼んでいること、起動するときに作った同じ `ApprovalRule` を両方に渡していることを見ます。

</details>

## まとめ

冒頭の問い合わせは、承認先を決める判定が、プレビューと申請受付の2か所にあったために起きました。金額の境目は定数で共有していたので先月はそろいましたが、品目の条件は一方にしか足されませんでした。

判定を1か所にまとめる置き場所は、受付のインスタンスメソッド、受付の静的メソッド、承認ルール専用のクラスの3つを考えました。どれでも改定は1か所で済みます。違うのは、プレビューがどのクラスを呼び、何を用意するかです。プレビューは表示、申請受付は保存、承認ルールは品目と金額からの判定と、クラスごとの仕事を見て、置き場所を選びます。

## 補足：手元で動かす（任意）

本編はここまでです。ここからは、本編のコードを手元で動かして確かめたい人と、メソッドを切り出す練習をしたい人向けの補足です。Day 2以降は手元で動かす演習があるので、Day 2に進む前に「演習の準備」を済ませてください。

### 演習の準備 {#setup}

JDK 21を使います。ターミナル（WindowsはPowerShell）で `java -version` と `javac -version` を実行し、どちらも `21` を含むバージョンが表示されることを確認してください。実行にはJava以外のツールを使いません。

Java・SQL・Spring、アルゴリズムとデータ構造、オブジェクトとメモリの研修で入れた Pleiades の JDK 21 を、そのまま使えます。コマンドが見つからない、または21以外のバージョンが表示される場合は、[Java・SQL・Springの「開発環境の準備」](https://kj-saito-com.github.io/java_sql_spring_curriculum/phase0/setup.html)の2節「コマンドでJavaを使えるようにする」の手順で、JDK 21を使えるようにします。設定したあとは、ターミナルを開き直してから確認します。

配布ファイルは、次のどちらかの方法で用意します。どちらの方法でも、全回の配布ファイルを一つのフォルダに置き、ターミナルでそのフォルダを開いてからコマンドを実行します。

- **リポジトリを取得した場合**：ターミナルで、取得したリポジトリの中の `code_design/exercises` フォルダへ移動します。Day 1〜6と最終課題の配布ファイルは、すべてこのフォルダにあります。
- **ファイルを個別に保存する場合**：作業用のフォルダを一つ作り、各回で案内するファイルをそこに保存します。ファイルのページの「Download raw file」から保存できます。Day 1の補足では、次の3ファイルを使います。
  - [PublishedVersion.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/PublishedVersion.java)（本編2節「コードのどこで判断が分かれた？」と3節「判定するメソッドをどこに置く？」のコード）
  - [ShareApprovalRule.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/ShareApprovalRule.java)（本編4節「次の改定ではどこを直す？」のコードに直す演習）
  - [BeforeExtraction.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/BeforeExtraction.java)（メソッドを切り出す練習）

#### コンパイルしてから実行する

どの回も、`javac` でコンパイルしてから、`java` でクラスを実行します。たとえば `BeforeExtraction.java` は次の2行です。

```console
javac -encoding UTF-8 BeforeExtraction.java
java BeforeExtraction
```

- 1行目は、ファイルをUTF-8の文字として読み、同じフォルダに `.class` ファイルを作ります。配布ファイルはUTF-8で書かれています。`-encoding UTF-8` を付けると、パソコンの設定によらず、日本語の文字列を書いたとおりに読みます。
- 2行目は、コンパイルしたクラスを実行します。ファイル名の `.java` は付けません。
- `javac` がエラーを表示したら、`java` は実行しないでください。前にコンパイルしたクラスが残っていると、直す前のコードが動いてしまいます。エラーを直してから、1行目からやり直します。
- ファイルを書き換えたら、毎回1行目からやり直します。

各コマンドはWindowsのPowerShellとMacのターミナルで同じです。

**Windowsで出力の日本語が `?` になる場合**：コンパイルはやり直さずに、PowerShellで `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` を実行してから、`java` の行を `java "-Dstdout.encoding=UTF-8" クラス名` にして実行し直します（クラス名は、そのとき動かしているクラス）。どの回でも同じです。Day 1 の例は、下の「判定が分かれることを動かして確かめる」の実行手順のすぐあとにあります。

### 判定が分かれることを動かして確かめる

`PublishedVersion.java` は、本編2節「コードのどこで判断が分かれた？」のコードです。3万円のPCを申請したときの結果を出します。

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

1行目が画面に表示される承認先、2行目が保存された承認先です。本編2節で書いた答えと比べてください。

### 案Bを手で直す

`ShareApprovalRule.java` は、本編4節「次の改定ではどこを直す？」のコードに直す前の状態です。起動時に同じ `ApprovalRule` をプレビューと申請受付に渡す部分は用意してあります。一度動かし、どの確認に `NG` が出るかを見ます。

```console
javac -encoding UTF-8 ShareApprovalRule.java
java ShareApprovalRule
```

1. `RequestIntake.determineApprover` の判定で、`ApprovalRule.approverFor` の `TODO` と直後の `throw` を置き換える。PCの条件を判定する順番も移します。
2. `Preview.approverFor` と `RequestIntake.submit` の承認先を得る箇所から、`rule.approverFor(input)` を呼ぶ。
3. 使わなくなった `RequestIntake.determineApprover` を消す。もう一度コンパイルしてから実行し、3万円のPCと、PC以外の49,999円・50,000円がすべて `OK` になることを確かめる。

<details markdown="1">
<summary>すべて OK になったあとに開く（完成版）</summary>

[ShareApprovalRule.java の完成版](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/solutions/ShareApprovalRule.java)は、本編4節のコードと同じ形です。タブレットを足す変更を試すなら、この完成版の `Item` と `ApprovalRule` を直し、`main` に確認を足します。

</details>

### メソッドに名前を付ける練習

本編3節で、申請受付の判定は「すでに `determineApprover` というメソッドになっています」と書きました。その前の段階を練習します。`BeforeExtraction.java` は、プレビューができる前の申請受付です。金額の境目はまだ10万円で、品目の条件もありません。レビューで「承認先の判定はどこですか？」と聞かれた場面です。`submit` を開いて、金額の確認、承認先の判定、保存を見つけてください。

```console
javac -encoding UTF-8 BeforeExtraction.java
java BeforeExtraction
```

承認先を決める式を、同じクラスの `private` メソッドに移します。先に呼び出し側で名前を決め、必要な引数と戻り値を考えてください。変更は次の範囲です。

- `submit` の判定をメソッド呼び出しに変える
- そのメソッドに判定式を移す
- 金額の確認と保存は引き続き `submit` で行う

直したら、同じ2行でコンパイルしてから実行します。3万円は課長、10万円は部長になり、申請が2件保存されることを確かめます。受付の中の手順を読みやすくしたいだけなら、`private` メソッドまでで変更を終えられます。

<details markdown="1">
<summary>切り出したあとに開く（変更箇所の例）</summary>

`submit` の中では `String approver = determineApprover(amount);` と呼びます。同じクラスに次のメソッドを置きます。

```java
private String determineApprover(int amount) {
    return amount >= 100_000 ? "部長" : "課長";
}
```

</details>

{% include course-nav.html next="/day2.html" next_label="Day 2" %}
