---
layout: default
title: 演習の準備
---
# 演習の準備

本編の Day 1・Day 2 は、ページのコードを読むだけで進められるので、この準備は要りません。見直し前の回（旧 Day 2〜6・最終課題）で、手元で Java を動かすときに使います。

## 1. JDK 21 を確かめる

JDK 21を使います。ターミナル（WindowsはPowerShell）で `java -version` と `javac -version` を実行し、どちらも `21` を含むバージョンが表示されることを確認してください。実行にはJava以外のツールを使いません。

Java・SQL・Spring、アルゴリズムとデータ構造、オブジェクトとメモリの研修で入れた Pleiades の JDK 21 を、そのまま使えます。コマンドが見つからない、または21以外のバージョンが表示される場合は、[Java・SQL・Springの「開発環境の準備」](https://kj-saito-com.github.io/java_sql_spring_curriculum/phase0/setup.html)の2節「コマンドでJavaを使えるようにする」の手順で、JDK 21を使えるようにします。設定したあとは、ターミナルを開き直してから確認します。

## 2. 配布ファイルを用意する

配布ファイルは、次のどちらかの方法で用意します。どちらの方法でも、全回の配布ファイルを一つのフォルダに置き、ターミナルでそのフォルダを開いてからコマンドを実行します。

- **リポジトリを取得した場合**：ターミナルで、取得したリポジトリの中の `code_design/exercises` フォルダへ移動します。全回の配布ファイルは、すべてこのフォルダにあります。
- **ファイルを個別に保存する場合**：作業用のフォルダを一つ作り、各回で案内するファイルをそこに保存します。ファイルのページの「Download raw file」から保存できます。準備の確認には、次のファイルを保存します。
  - [SetupCheck.java](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/code_design/exercises/SetupCheck.java)

## 3. コンパイルしてから実行する

どの回も、`javac` でコンパイルしてから、`java` でクラスを実行します。準備の確認は、次の2行です。

```console
javac -encoding UTF-8 SetupCheck.java
java SetupCheck
```

- 1行目は、ファイルをUTF-8の文字として読み、同じフォルダに `.class` ファイルを作ります。配布ファイルはUTF-8で書かれています。`-encoding UTF-8` を付けると、パソコンの設定によらず、日本語の文字列を書いたとおりに読みます。
- 2行目は、コンパイルしたクラスを実行します。ファイル名の `.java` は付けません。
- `javac` がエラーを表示したら、`java` は実行しないでください。前にコンパイルしたクラスが残っていると、直す前のコードが動いてしまいます。エラーを直してから、1行目からやり直します。
- ファイルを書き換えたら、毎回1行目からやり直します。

各コマンドはWindowsのPowerShellとMacのターミナルで同じです。「準備OK」と、使っている Java のバージョン、日本語の1行が表示されれば準備は終わりです。

## 4. Windowsで日本語が `?` になる場合

パソコンの言語の設定によっては、出力の日本語が `?` になります。コンパイルはやり直さずに、PowerShellで次の2行を実行してください。1行目で PowerShell が日本語を受け取れるようにし、2行目で `java` に `"-Dstdout.encoding=UTF-8"` を付けて実行します。PowerShellでは、ダブルクォート（`"`）で囲まないと正しく渡りません。

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
java "-Dstdout.encoding=UTF-8" SetupCheck
```

日本語の行が読めれば進めます。1行目の設定は、PowerShellを閉じると元に戻ります。開き直したときは1行目からやり直します。各回で `java` を実行するときも、`java "-Dstdout.encoding=UTF-8" クラス名` のように付けます。`javac` の行は変えません。
