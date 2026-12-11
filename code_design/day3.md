---
layout: default
title: 承認ルールを誰が選んで渡す？
permalink: /day3.html
---

# Day 3　承認ルールを誰が選んで渡す？

**30分（環境準備を除く）**

同じ申請受付を研究部門でも使い始めました。部門ごとの承認ルールは用意できています。ところが研究部門から送った3万円の椅子の申請が、管理部門と同じく課長に回りました。

[演習の準備]({{ '/setup' | relative_url }})と同じ JDK 21 と作業フォルダを使います。リポジトリを取得した場合、この回の配布ファイルは `code_design/exercises` にあります。ファイルを個別に保存する場合は、[WiringApproval.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/WiringApproval.java)を作業フォルダに保存します（リンク先の「Download raw file」）。

## 1. 「誰が選んだか」を追う（8分）

受付カウンターを共用する紙の申請なら、部門ごとの手順書を準備する人と、渡された手順書に従って受け付ける人に分けられます。コードでは `ruleFor(department)` が候補から選びます。テストでは受付に違うルールを渡してみます。次のコードを見て、選んだ結果がどこで捨てられているか探してください。

```java
var lab = new RequestIntake(ruleFor(Department.LAB));
```
<figure class="lesson-flow" aria-label="部門からルールを選ぶから受付を作るときに渡すから受付が渡されたルールを使う">
  <span>部門からルールを選ぶ</span>
  <span class="flow-arrow" aria-hidden="true">→</span>
  <span>受付を作るときに渡す</span>
  <span class="flow-arrow" aria-hidden="true">→</span>
  <span>受付が渡されたルールを使う</span>
</figure>

## 2. 渡されたルールを使う（14分）

```console
javac -encoding UTF-8 WiringApproval.java
java WiringApproval
```

`RequestIntake` のコンストラクタ（インスタンスを作るときの初期設定）を読みます。外から受け取ったルールが使われるよう、フィールドの代入を修正してください。そのあと、管理部門、研究部門、テストの代役の3件を確認します。

代役の `RecordingRule` は、受け取った入力を記録し、決められた結果を返します。受付のテストは、受付から承認ルールに申請内容が渡り、その答えを使うことを確かめています。本物のルールの細かな条件は[旧 Day 2]({{ '/old-day2' | relative_url }})で確かめました。

## 3. 選ぶ場所と渡す場所を説明する（8分）

`ruleFor` のように、用途に合わせて部品を作って返すメソッドは、ここでは**単純な Factory** と呼びます。使う部品を外から受け取る設計を **DI（依存性の注入）** と呼びます。

> 新しい部門のルールを増やすときと、テストで簡単な代役を使うときで、それぞれどこを変えますか。受付が自分で毎回 `new OfficeRule()` する場合と比べてください。

受付がルールをいつも一種類だけ使い、代役も要らないなら、直接作る案は短く読めます。今回は部門とテストで差し替えが必要です。入力を組み立てて渡す場所と、受付そのものの仕事を説明できれば完了です。

<details markdown="1">
<summary>自分の案を書いたあとに開く（完成例）</summary>

受付のコンストラクタは、フィールドに引数の `rule` を代入します。新しい部門を加えるときは組み立て側の選択とルールを追加し、テストだけで差し替えるときは受付を作る側で代役を渡します。

[WiringApproval.java の完成版](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/solutions/WiringApproval.java)

</details>

<details markdown="1">
<summary>発展　Factory Method と Builder</summary>

[発展のコード](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/examples/PatternExamples.java)の `PurchaseJob` では、発注の流れを親クラスが持ち、`LegacyJob` が生成する接続部品を決めます。このように生成する部品の種類をサブクラスで決める形が **Factory Method** です。

同じファイルの `DetailedOrder.Builder` は、発注依頼に必要な値を最初に渡し、任意の備考を足してから `build()` で発注依頼を作ります。値を段階的に集めて完成品を作る **Builder** の例です。`StringBuilder` のように名前に Builder が付くクラスを見たときも、何を組み立て、何が完成するかをコードで確かめられます。

</details>

生成と共有については、[オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/)でも扱っています。

{% include course-nav.html previous="/day2.html" previous_label="Day 2" next="/day4.html" next_label="Day 4" %}
