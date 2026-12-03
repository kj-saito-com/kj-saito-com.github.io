---
layout: default
title: 演習の準備
---
# 演習の準備

Day 1 の前に、演習で使う Java のプロジェクトを Eclipse に取り込みます。8日分の演習は、すべてこの1つのプロジェクトに入っています。

> **Mac を使う場合**
> この教材は Windows を前提に書いています。Mac では、`C:\work` のようなパスを `~/work` に、Eclipse のショートカットの `Ctrl` を `Command` に読み替えてください（入力の候補を出す `Ctrl + Space` だけは Mac でも `Ctrl + Space` のままです）。

## 1. 必要なもの

| ソフト | バージョン | 確かめ方 |
|---|---|---|
| Eclipse（Pleiades All in One） | Java 21 が入っているもの | Eclipse が起動できればOK |
| JDK | 21 | Pleiades に入っている JDK 21 を使う |
| Git | どれでもよい（2節「プロジェクトを手に入れる」の方法Aで使う） | コマンドプロンプトで `git --version` |

Maven（ライブラリの取得やテストの実行をするツール）は Eclipse に組み込まれているので、別に入れる必要はありません。

## 2. プロジェクトを手に入れる

演習のプロジェクトは、GitHub の [`object_memory/exercises`]({{ site.exercises_url }}) にあります。次のどちらかの方法で、自分のパソコンに持ってきます。

### 方法A：git clone する（おすすめ）

自分の書いたコードを Git で管理できるので、こちらがおすすめです。

1. コマンドプロンプトを開き、作業用のフォルダに移動します（`C:\work` がなければ、先に `mkdir C:\work` で作ります）。
   ```
   cd C:\work
   ```
2. リポジトリを clone（自分のパソコンにコピー）します。最後の `object-memory` は、作るフォルダの名前です。
   ```
   git clone https://github.com/kj-saito-com/kj-saito-com.github.io.git object-memory
   ```
3. 自分用のブランチを作ります。演習のコードは、このブランチにコミットしていきます。
   ```
   cd object-memory
   git switch -c my-object-memory
   ```

<div class="callout" markdown="1">
**「アルゴリズムとデータ構造」の演習で、同じリポジトリを clone 済みの人へ**：そのフォルダは使わず、上の手順で別のフォルダ（`object-memory`）に clone してください。同じフォルダでブランチを切り替えると、前の教材で書いたコードが、切り替えている間は見えなくなるためです。
</div>

### 方法B：ZIP でダウンロードする

1. ブラウザで <https://github.com/kj-saito-com/kj-saito-com.github.io> を開きます。
2. 緑色の「Code」ボタン →「Download ZIP」を押します。
3. ダウンロードした ZIP を `C:\work` に展開します。

ZIP で始めた場合は Git の履歴がないので、コミットはできません。講師の確認は、記録ファイルとテストの結果を自分のパソコンで見せて受けます（[進め方](guide#done)）。

## 3. Eclipse に取り込む

1. Eclipse のメニューで「ファイル」→「インポート」を選びます。
2. 「Maven」→「既存 Maven プロジェクト」を選び、「次へ」を押します。
3. 「ルート・ディレクトリー」の「参照」を押し、2節「プロジェクトを手に入れる」で持ってきたフォルダの中の `object_memory\exercises` を選びます。
4. `pom.xml` にチェックが付いていることを確かめて、「完了」を押します。
5. プロジェクト `object-memory-exercises` ができます。初めてのときは、JUnit などのライブラリのダウンロードで少し時間がかかります。右下の進み具合の表示が消えるまで待ちます。

> 会社でプロキシ（社外への通信を中継する仕組み）を使っている場合、ライブラリのダウンロードに設定が必要なことがあります。エラーになったら講師に確認してください。

## 4. テストを実行してみる

1. パッケージ・エクスプローラーで `object-memory-exercises` を右クリックし、「実行」→「JUnit テスト」を選びます。
2. JUnit のビューに結果が出ます。

**最初は、一部のテストが赤（失敗）になります。これで正しい状態です。** 演習の雛形には、わざと「どこもおかしく見えないのに、おかしな動きをするコード」を入れてあります。演習で直すと、緑（成功）に変わります。

<div class="callout" markdown="1">
ここでは、テストが動くことだけを確かめます。**失敗の中身は、まだ読まなくてかまいません。** Day のはじめに、自分で動きを予想するためです。
</div>

## 5. プロジェクトの中身

```
exercises/
├── pom.xml                         プロジェクトの設定（Java 21、JUnit）
├── notes/
│   └── day1.md  …                  各 Day の記録ファイル（予想や答えを書く）
└── src/
    ├── main/java/com/example/objmem/
    │   └── day1/  …                各 Day の演習（ここに TODO がある）
    └── test/java/com/example/objmem/
        └── day1/  …                各 Day のテスト（変更しない）
```

- 演習で書き換えるのは、`src/main/java` の中の `// TODO:` がある場所だけです。
- `src/test/java` のテストは変更しません。演習ごとに使うテストクラスが決まっていて、そのテストクラスがすべて緑になれば、そのコードの演習は完成です。
- `Exercise1Main` のように `Main` で終わるクラスは、動きを確かめるためのプログラムです。右クリック →「実行」→「Java アプリケーション」で実行します。
- 予想や答えは、`notes` フォルダの記録ファイル（`notes/day1.md` など）に書きます。
- その Day を終えたかどうかは、各 Day のページの末尾の「完了チェック」で判断します。
- 完成版（解答例）のプロジェクトは `object_memory/solutions` にあります。演習を終えるまでは見ないでください。
