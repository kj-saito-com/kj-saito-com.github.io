---
layout: default
title: 状態で変わる操作をどこに置く？
permalink: /day5.html
---

# Day 5　状態で変わる操作をどこに置く？

**30分（環境準備を除く）**

差し戻された備品申請を直し、もう一度送れるようにします。申請者から「承認される前と後で、同じ操作ができますか」と聞かれました。

[演習の準備]({{ '/day1.html#setup' | relative_url }})と同じ JDK 21 と作業フォルダを使います。リポジトリを取得した場合、この回の配布ファイルは `code_design/exercises` にあります。ファイルを個別に保存する場合は、[RequestStates.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/RequestStates.java)を作業フォルダに保存します（リンク先の「Download raw file」）。

## 1. いまの状態でできる操作を読む（8分）

書類に「要修正」の付箋があれば、担当者は直した書類を受け付けます。承認済みの書類なら、同じ提出の扱いにはなりません。コードでは、リクエストを処理する前に今の状態を確認します。

| 今の状態 | 操作 | 次の状態 |
| --- | --- | --- |
| 承認待ち | 承認・差し戻し・取消 | それぞれ承認済み・差し戻し・取消 |
| 差し戻し | 再提出 | 承認待ち |
| 承認済み・取消 | この回の操作 | 現在の状態のまま |

表にない組み合わせも、今の状態のままです。教材の `usingSwitch` で、状態を表す値の集合（`enum`）と `switch` を使って、表を一か所で読めるようにしています。

## 2. 状態ごとの処理を用意する（14分）

`Request.apply` では、いまの状態に操作を渡し、返ってきた状態を次の状態として保存します。`Pending` と `Returned` はそれぞれ、どこへ移れるかを持ちます。承認済みと取消の状態は、この回では同じ振る舞いなので `Finished` を共用します。

<figure class="lesson-flow" aria-label="差し戻し中に再提出すると承認待ちになる">
  <span>差し戻し</span><span class="flow-arrow" aria-hidden="true">→</span>
  <span>再提出</span><span class="flow-arrow" aria-hidden="true">→</span>
  <span>承認待ち</span>
</figure>

```console
javac -encoding UTF-8 RequestStates.java
java RequestStates
```

「差し戻しの後に再提出」だけが途中で `NG` になります。表と `usingSwitch` を確認し、`Returned.after` に再提出の場合の遷移を追加します。ほかの操作では今の状態を返します。もう一度コンパイルしてから実行し、3件の `OK` を確認します。

## 3. 状態をクラスにする理由を考える（8分）

状態に応じた振る舞いを、現在の状態オブジェクトに任せる形が **State** です。

| 案 | 差し戻し中だけに操作を足すとき | 全体を読むとき |
| --- | --- | --- |
| `enum` ＋ `switch` | 一か所の分岐を直す | ひとつのメソッドで遷移を見渡せる |
| State | 差し戻しのクラスを開く | 次の状態や共通の操作を求めてクラスをたどる |

「状態の数と操作が今の程度ならどうするか」「差し戻し中だけの操作や確認が増えたらどうするか」を一文ずつ書きます。画面表示と状態遷移のどこで条件を見るかまで書けると、次の変更で探す場所が分かります。

<details markdown="1">
<summary>自分の案を書いたあとに開く（完成例）</summary>

再提出のときだけ `new Pending()` を返し、ほかは `this` を返します。遷移の一覧性を優先するなら、この規模では一か所の `switch` も候補です。

[RequestStates.java の完成版](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/solutions/RequestStates.java)

</details>

{% include course-nav.html previous="/day4.html" previous_label="Day 4" next="/day6.html" next_label="Day 6" %}
