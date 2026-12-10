---
layout: default
title: 新旧の購買APIをどうつなぐ？
permalink: /day4.html
---

# Day 4　新旧の購買APIをどうつなぐ？

**30分（環境準備を除く）**

購買システムを切り替えます。旧システムの部署と新システムの部署がしばらく混在します。申請側が購買へ伝えたいのは、どちらでも申請番号と金額です。

[演習の準備]({{ '/day1.html#setup' | relative_url }})と同じ JDK 21 と作業フォルダを使います。リポジトリを取得した場合、この回の配布ファイルは `code_design/exercises` にあります。ファイルを個別に保存する場合は、[PurchasingConnection.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/PurchasingConnection.java)と[PurchasePorts.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/PurchasePorts.java)を作業フォルダに保存します（各リンク先の「Download raw file」）。`PurchasePorts.java` は購買システムとの接続部品で、Day 6でも同じファイルを使います。この回は二つのファイルをまとめてコンパイルします。

## 1. 二つの窓口で求められるものを比べる（8分）

紙の窓口なら、同じ発注でも書式が違い、控えの名前も違うことがあります。旧APIは番号を文字列で受け取り、受付番号を文字列で返します。新APIは番号と金額をまとめた `NewRequest` を受け取り、受付番号を含む `NewReply` を返します。

> 申請側に、新旧それぞれの引数や戻り値を覚えさせると、翌月に新APIの項目名が変わったとき、どのコードを探しに行くでしょうか。

<figure class="lesson-flow" aria-label="申請側の共通の呼び出しから接続先に合わせて変換から新APIまたは旧API">
  <span>申請側の共通の呼び出し</span>
  <span class="flow-arrow" aria-hidden="true">→</span>
  <span>接続先に合わせて変換</span>
  <span class="flow-arrow" aria-hidden="true">→</span>
  <span>新APIまたは旧API</span>
</figure>

## 2. 新APIへの変換を実装する（14分）

```console
javac -encoding UTF-8 PurchasePorts.java PurchasingConnection.java
java PurchasingConnection
```

最初は新APIだけが `NG` です。`PurchasePorts` の `LegacyAdapter.send` と `NewApi.create` を読み、`NewAdapter.send` の仮の戻り値を置き換えてください。やることは、共通の注文から新API用の値を組み立てて呼び出し、返った受付番号を共通の `Receipt` に入れることです。もう一度コンパイルしてから実行し、旧・新の両方で送信内容と受付番号を確認します。

## 3. 変換を置く理由を書く（8分）

処理を呼び出す側に合わせて、既存の部品の入力・出力を変換する形を **Adapter** と呼びます。直接呼ぶ案と比べると、接続用のクラスが一つ増え、申請側を読むだけでは具体的なAPI呼び出しは見えません。その代わり、新APIの項目名が変わったときは、新APIの変換から見始められます。

> 旧APIが廃止されたあとの構成まで考えてください。変換が引き続き必要な場合と、新APIの形が申請側の用途にそのまま合う場合で、何を変えますか。

<details markdown="1">
<summary>自分の案を書いたあとに開く（完成例）</summary>

新APIには `NewRequest` を渡し、`NewReply` の `ticket` を共通の受付番号に変換します。接続先が減っても入力・出力の変換が残るなら、接続に関する変更を閉じ込める意味は残ります。

[PurchasingConnection.java の完成版](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/solutions/PurchasingConnection.java)

</details>

<details markdown="1">
<summary>発展　Decorator と Facade</summary>

- [発展のコード](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/examples/PatternExamples.java)の `TimedGateway` は、元の `Gateway` と同じインターフェースで接続時間を計測します。元の呼び出しに仕事を足す **Decorator** の例です。
- `ProcurementFacade` は、検証してから登録する二段階の手順に一つの窓口を作ります。複数の操作をまとめ、呼び出し側が手順を組み立てる負担を減らす **Facade** の例です。

</details>

{% include course-nav.html previous="/day3.html" previous_label="Day 3" next="/day5.html" next_label="Day 5" %}
