---
layout: default
title: 演習の準備
---
# 演習の準備

Day 1 の前に、演習で使う Java のプロジェクトを Eclipse に取り込みます。10日分の演習は、すべてこの1つのプロジェクトに入っています。

> **Mac を使う場合**
> この教材は Windows を前提に書いています。Mac では、`C:\work` のようなパスを `~/work` に、Eclipse のショートカットの `Ctrl` を `Command` に読み替えてください（入力の候補を出す `Ctrl + Space` だけは Mac でも `Ctrl + Space` のままです）。

## 1. 必要なもの

| ソフト | バージョン | 確かめ方 |
|---|---|---|
| Eclipse（Pleiades All in One） | Java 21 が入っているもの | Eclipse が起動できればOK |
| JDK | 21 | Pleiades に入っている JDK 21 を使う |
| Git | どれでもよい（2の方法Aで使う） | コマンドプロンプトで `git --version` |

Maven は Eclipse に組み込まれているので、別に入れる必要はありません。

## 2. プロジェクトを手に入れる

演習のプロジェクトは、GitHub の [`algorithms_data_structures/exercises`]({{ site.exercises_url }}) にあります。次のどちらかの方法で、自分のパソコンに持ってきます。

### 方法A：git clone する（おすすめ）

自分の書いたコードを Git で管理できるので、こちらがおすすめです。

1. コマンドプロンプトを開き、作業用のフォルダに移動します。
   ```
   cd C:\work
   ```
2. リポジトリを clone（自分のパソコンにコピー）します。
   ```
   git clone https://github.com/kj-saito-com/kj-saito-com.github.io.git
   ```
3. 自分用のブランチを作ります。演習のコードは、このブランチにコミットしていきます。
   ```
   cd kj-saito-com.github.io
   git switch -c my-algorithms
   ```

### 方法B：ZIP でダウンロードする

1. ブラウザで <https://github.com/kj-saito-com/kj-saito-com.github.io> を開きます。
2. 緑色の「Code」ボタン →「Download ZIP」を押します。
3. ダウンロードした ZIP を `C:\work` に展開します。

## 3. Eclipse に取り込む

1. Eclipse のメニューで「ファイル」→「インポート」を選びます。
2. 「Maven」→「既存 Maven プロジェクト」を選び、「次へ」を押します。
3. 「ルート・ディレクトリー」の「参照」を押し、2で持ってきたフォルダの中の `algorithms_data_structures\exercises` を選びます。
4. `pom.xml` にチェックが付いていることを確かめて、「完了」を押します。
5. プロジェクト `algorithms-exercises` ができます。初めてのときは、JUnit などのライブラリのダウンロードで少し時間がかかります。右下の進み具合の表示が消えるまで待ちます。

> 会社でプロキシ（社外への通信を中継する仕組み）を使っている場合、ライブラリのダウンロードに設定が必要なことがあります。エラーになったら講師に確認してください。

## 4. テストを実行してみる

1. パッケージ・エクスプローラーで `algorithms-exercises` を右クリックし、「実行」→「JUnit テスト」を選びます。
2. JUnit のビューに結果が出ます。

**最初は、一部のテストが赤（失敗）になります。これで正しい状態です。** 演習の雛形は「結果は正しいが遅い」状態になっていて、速さを確かめるテストだけが失敗します。演習でコードを直すと、緑（成功）に変わります。

| 状態 | 意味 |
|---|---|
| 緑 | テストが成功した |
| 赤（「1秒以内に終わりませんでした」） | 結果は正しいが、遅すぎる。演習で直す |
| 赤（期待値と違う） | 結果がまちがっている |

## 5. プロジェクトの中身

```
exercises/
├── pom.xml                         プロジェクトの設定（Java 21、JUnit）
├── notes/
│   └── day1.md                     Day 1 の記録ファイル（答えや計測の結果を書く）
└── src/
    ├── main/java/com/example/algo/
    │   └── day1/                   Day 1 の演習（ここに TODO がある）
    └── test/java/com/example/algo/
        └── day1/                   Day 1 のテスト（変更しない）
```

- 演習で書き換えるのは、`src/main/java` の中の `// TODO:` がある場所だけです。
- `src/test/java` のテストは変更しません。演習ごとに使うテストクラスが決まっていて、そのテストクラスがすべて緑になれば、そのコードの演習は完成です。プロジェクト全体では、まだやっていない演習や、飛ばした発展の演習のテストが赤のまま残ります。
- 答えや計測の結果は、`notes` フォルダの記録ファイル（`notes/day1.md` など）に書きます。
- その Day を終えたかどうかは、各 Day のページの末尾の「完了チェック」で判断します。
- 完成版（解答例）のプロジェクトは `algorithms_data_structures/solutions` にあります。演習を終えるまでは見ないでください。
