---
layout: default
title: 承認のあと、誰にどう知らせる？
permalink: /day6.html
---

# Day 6　承認のあと、誰にどう知らせる？

**30分（環境準備を除く）**

備品の申請が承認されると、購買が発注の手配をし、申請者が結果を受け取ります。今回は「承認を記録する係にも知らせたい」と依頼が来ました。承認を記録する処理はそのままに、連絡先を増やせるでしょうか。

[演習の準備]({{ '/day1.html#setup' | relative_url }})と同じ JDK 21 と作業フォルダを使います。リポジトリを取得した場合、この回の配布ファイルは `code_design/exercises` にあります。ファイルを個別に保存する場合は、[ApprovalNotifications.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/ApprovalNotifications.java)と[PurchasePorts.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/PurchasePorts.java)を作業フォルダに保存します（各リンク先の「Download raw file」）。`PurchasePorts.java` はDay 4と同じファイルで、購買との接続にはDay 4と同じAdapterの完成コードが入っています。Day 4で保存した場合は、保存し直す必要はありません。

## 1. 承認を担当する部品が知ることを比べる（8分）

紙の申請なら、承認係が購買・申請者・記録係の名前を覚えて一人ずつ伝える場合と、連絡を受け取る側が名簿に登録する場合があります。

コードで購買と申請者へ順に直接連絡すると、`approve` を読むだけで連絡先が分かります。新しい連絡先を追加するたびに `approve` の呼び出しも増えます。登録方式では、承認する部品は共通の連絡方法だけを知り、誰が登録されるかは組み立てるところで決めます。

## 2. 登録された相手に知らせる（14分）

<figure class="lesson-flow" aria-label="承認が済むと登録済みの相手に知らせる">
  <span>承認処理</span><span class="flow-arrow" aria-hidden="true">→</span>
  <span>承認された通知</span><span class="flow-arrow" aria-hidden="true">→</span>
  <span>購買・申請者・記録係</span>
</figure>

```console
javac -encoding UTF-8 PurchasePorts.java ApprovalNotifications.java
java ApprovalNotifications
```

最初は3つの連絡先で `NG` が出ます。`ApprovalService.approve` の `TODO` に、登録された各 `ApprovalListener` の `approved(event)` を呼ぶ処理を書いてください。購買、申請者、後から追加した記録係に知らせられたことを確かめます。演習ではサービス一つを一件の申請に使い、二度呼んだ場合も同じ承認の通知は一度にします。

## 3. どこが変わるかを書く（8分）

起きた出来事を、あらかじめ登録した受け手へ知らせる形を **Observer** といいます。購入システムを呼ぶ `PurchasingListener` は、Day 4と同じ `Gateway.send` を使います。承認側の通知方法を変えても、購買API用の引数や戻り値は接続部品で変換します。

> 連絡先が二つで増える見込みがない場合と、別の部門が連絡先を加える場合で、どちらの案なら変更箇所と実行の流れを説明しやすいですか。

<details markdown="1">
<summary>自分の案を書いたあとに開く（完成例）</summary>

承認を記録したあと、登録された通知先を順に呼びます。新しい通知先を加える場合は、`approve` の中に宛先を足す方法と、組み立てる側で登録する方法を比べられます。

[ApprovalNotifications.java の完成版](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/solutions/ApprovalNotifications.java)

</details>

<details markdown="1">
<summary>発展　順序、連絡の失敗、保存の確定</summary>

- このコードは同じスレッドで登録順に呼びます。順序に意味がある場合は、誰がその順序を決めるかを明示します。
- 連絡の途中で例外が出ると、このままでは後ろの連絡先を呼べません。実際の運用では、失敗した連絡を記録し、どの連絡から再開するかを決めます。
- 演習の保存はメモリ上だけです。実際にデータベースを使う場合は、承認の保存が確定してから外部に知らせます。送信を別の処理で再実行する設計では、二重送信の扱いも決めます。

</details>

{% include course-nav.html previous="/day5.html" previous_label="Day 5" next="/final.html" next_label="最終課題" %}
