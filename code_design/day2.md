---
layout: default
title: 部門ごとの承認ルールをどう分ける？
permalink: /day2.html
---

# Day 2　部門ごとの承認ルールをどう分ける？

**30分（環境準備を除く）**

総務から「研究部門では、3万円以上の備品に研究責任者の承認が要ります」と連絡が来ました。管理部門は今までどおり5万円が境目です。PCは部門にかかわらず情報システム部門に回します。

[演習の準備]({{ '/day1.html#setup' | relative_url }})と同じ JDK 21 と作業フォルダを使います。リポジトリを取得した場合、この回の配布ファイルは `code_design/exercises` にあります。ファイルを個別に保存する場合は、[DepartmentRules.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/DepartmentRules.java)を作業フォルダに保存します（リンク先の「Download raw file」）。

## 1. 同じ金額で答えが変わる場面を読む（8分）

3万円の椅子を管理部門と研究部門から申請します。さらに、両部門でPCを申請したらどうなるでしょうか。`usingConditions` で、どの条件が先に使われるかを予想してください。

ルールが少ない間は、一か所の `if` を読めば判断を追えます。一方、研究部門だけが来月また改定する場合、担当者は他の部門と共用するメソッドを開きます。部門ごとに改定日やテストの担当が違うとき、触る場所を考えてみます。

## 2. 研究部門のルールを完成させる（14分）

`ApprovalRule` は「申請の情報を受け取り、承認先を返す」という呼び出し方を定めるインターフェースです。同じ `approverFor(input)` でも、実際に渡された実装によって動く処理が変わります。これを**ポリモーフィズム**といいます。

<figure class="lesson-flow" aria-label="承認先が必要な処理からApprovalRuleから管理部門か研究部門のルール">
  <span>承認先が必要な処理</span>
  <span class="flow-arrow" aria-hidden="true">→</span>
  <span>ApprovalRule</span>
  <span class="flow-arrow" aria-hidden="true">→</span>
  <span>管理部門か研究部門のルール</span>
</figure>

```console
javac -encoding UTF-8 DepartmentRules.java
java DepartmentRules
```

最初に実行すると、研究部門の3万円の「PC以外」だけが `NG` になります。`LabRule.approverFor` に研究部門の条件を加え、ほかの場合は既存の `standard` を使います。3万円ちょうど、29,999円、同額のPCの結果を確かめ、すべて `OK` にしてください。

## 3. 分ける理由を書く（8分）

| 案 | 次の研究部門の改定で開く場所 | 読むときに必要なこと |
| --- | --- | --- |
| 一つの `if` にまとめる | 共通の判定メソッド | 条件の順番と、ほかの部門への影響を読む |
| ルールを差し替える | 研究部門のルール | どの実装が渡るかと、共通ルールに委ねる場合を読む |

「全部門の条件が少なく今後も一緒に改定する場合」と「部門が独立に改定する場合」で、自分が選ぶ案と理由を書いてください。処理の呼び出し方をそろえて実装を取り替える形を **Strategy** と呼びます。次回はどの実装を誰が選ぶかを考えます。

<details markdown="1">
<summary>自分の案を書いたあとに開く（完成例）</summary>

研究部門の独自条件はPC以外の3万円以上です。独自条件が当てはまらない場合は従来のルールに任せます。条件が少ないときは一つのメソッドでも説明でき、独立した改定が増えるほど部門別に読む利点が出ます。

[DepartmentRules.java の完成版](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/solutions/DepartmentRules.java)

</details>

<details markdown="1">
<summary>発展　共通の手順を継承先で変える</summary>

[発展のコード](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/examples/PatternExamples.java)の `ReviewSheet` では、申請番号と承認先を印字する手順を親クラスが持ち、`LabReviewSheet` が承認先の決め方を実装します。共通手順の一部をサブクラスで実装する形が **Template Method** です。Strategyでは、継承先を選ぶ代わりに、手順の中から別のルール部品を呼びます。

</details>

{% include course-nav.html previous="/day1.html" previous_label="Day 1" next="/day3.html" next_label="Day 3" %}
