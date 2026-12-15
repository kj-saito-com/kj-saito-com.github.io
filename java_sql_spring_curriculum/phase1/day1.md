---
layout: default
title: "Day 1: 入出力処理の基本と応用"
---
# Day 1: 入出力処理の基本と応用

## 学習の目的と背景

Webサーバーは、誰かがページを開くたびに、ログファイルに1行ずつ記録します。次の10行は、その一部です。

```
192.168.1.1 - - [28/May/2025:10:15:32 +0900] "GET /index.html HTTP/1.1" 200 1234
192.168.1.2 - - [28/May/2025:10:16:45 +0900] "GET /about.html HTTP/1.1" 200 2345
192.168.1.1 - - [28/May/2025:10:17:21 +0900] "GET /contact.html HTTP/1.1" 200 3456
192.168.1.3 - - [28/May/2025:10:18:10 +0900] "GET /nonexistent.html HTTP/1.1" 404 567
192.168.1.2 - - [28/May/2025:10:19:05 +0900] "GET /index.html HTTP/1.1" 200 1234
192.168.1.4 - - [28/May/2025:10:20:30 +0900] "GET /error.html HTTP/1.1" 500 789
192.168.1.1 - - [28/May/2025:10:21:15 +0900] "GET /products.html HTTP/1.1" 200 4567
192.168.1.3 - - [28/May/2025:10:22:40 +0900] "GET /about.html HTTP/1.1" 200 2345
192.168.1.4 - - [28/May/2025:10:23:55 +0900] "GET /nonexistent.html HTTP/1.1" 404 567
192.168.1.2 - - [28/May/2025:10:25:12 +0900] "GET /contact.html HTTP/1.1" 200 3456
```

`" 200 1234` の `200` は、うまく返せたことを表す番号です。`404` は「ページが見つからない」、`500` は「サーバーの中でエラーが起きた」という意味です。

**この中に、うまく返せなかったアクセスは何回ありますか。** 10行なら、目で数えられます。では、1日分の数十万行だったらどうでしょうか。

今日の演習2では、このファイルを読んで、集計するプログラムを書きます。次は、その結果の一部です（演習2では、アクセス元ごとの回数も数えます）。

```
合計アクセス数: 10

ステータスコード別アクセス数:
  200: 7回 (70.0%)
  500: 1回 (10.0%)
  404: 2回 (20.0%)
```

（ステータスコードの並ぶ順番は、このとおりでなくてかまいません）

そのために、ファイルを1行ずつ読むことと、結果をファイルに書くことを、順に練習します。

| 演習 | すること | 業務での例 |
|---|---|---|
| 演習1 | 1行読んでは、1行書く | ほかの演習の土台になる |
| 演習2 | 1行ずつ読んで、数える | アクセスログから、エラーの数を調べる |
| 演習3 | 1行ずつ読んで、条件に合う行だけを書く | CSVファイルから、必要な人だけを取り出す |

## 前提知識と準備

### 必要な前提知識
- Javaの基本構文（変数、制御構文、例外処理など）
- クラスとオブジェクトの基本概念
- 例外処理の基本（try-catch文）

### 環境準備
- Eclipse（Pleiades All in One。入れ方は[環境構築](../phase0/setup.md)を参照）
- Java 21（Pleiades に入っている JDK 21）

### プロジェクト作成手順

始める前に、[Gitによる資産管理](../phase0/git.md)の「毎日の提出の流れ」の 1. のとおり、提出用のリポジトリ（Phase0 で clone した `training` フォルダ）に、今日の作業用のブランチ（`day01`）を作っておきます。

1. Eclipseを起動します。
2. メニューの「ファイル」→「新規」→「Java プロジェクト」を選択します。
3. プロジェクト名を「JavaIO_Day1」と入力します。
4. **「デフォルト・ロケーションの使用」のチェックを外し、「ロケーション」に `C:\work\training\JavaIO_Day1` と入力します**（Macは `/Users/（自分のユーザー名）/work/training/JavaIO_Day1`）。チェックを付けたままだと、提出用のリポジトリの外に作られ、提出できません。
5. 「JRE」の欄で「実行環境 JRE の使用」を選び、「JavaSE-21」を選択します。
6. `module-info.java` を作るチェックがあれば、外します（この教材では使いません。あると、使えないクラスが出てコンパイルエラーになることがあります）。
7. 「完了」をクリックしてプロジェクトを作成します。

> 画面はPleiades（日本語化したEclipse）の表記です。英語版のEclipseでは「File」→「New」→「Java Project」、「Finish」のように英語で表示されます。

## コードの動きを図で追う：実体・参照と、値の受け渡し

この研修のコードは、`new` でクラスの実体（インスタンス）を作り、そのメソッドに値を渡し、返ってきた値を変数で受け取る、という形の積み重ねです。今日の `new BufferedReader(...)` や `reader.readLine()` も同じです。始める前に、短いコードで、この流れを1行ずつ追っておきます。

題材は、スタンプを数えるカード1枚です。「次へ」を押すと、光っているソースが実行され、右（狭い画面では下）の図が変わります。

- **箱が現れる**：`new` で実体ができた
- **矢印**：変数に入っている参照（実体へのたどり方）
- **数字が動く**：値がコピーされて渡った

「前へ」と「最初に戻る」で、何度でも戻れます。ボタンにフォーカスがあるときは、キーボードの `→`・`←`・`Home` でも操作できます。ボタンが表示されないとき（印刷したときなど）は、ソースの下の番号付きの説明を、上から順に読んでください。

{% include stamp-card-trace.html %}

追い終わったら、次の2つを、ソースのどこで起きたかと一緒に説明できるか確かめてください。

- `card` に入っているのは、実体そのものではなく、実体への参照であること
- `add(2)` の `2` は引数 `amount` に渡ってから `count` を変え、`getCount()` の戻り値の `2` は `total` に入っても、`count` に残っていること

## 基本概念の解説

### 1. Javaの入出力ストリーム

Javaの入出力処理は「ストリーム」という概念に基づいています。ストリームとは、データの流れを表す抽象的な概念で、入力ストリーム（InputStream）と出力ストリーム（OutputStream）の2種類があります。

**用語解説: ストリーム（Stream）**  
データの連続的な流れを表す抽象概念です。入力ストリームはプログラムにデータを読み込む流れ、出力ストリームはプログラムからデータを書き出す流れを表します。Javaの入出力APIでは、様々な種類のストリームクラスが提供されています。

#### 入出力ストリームの種類

Javaの入出力ストリームは大きく分けて以下の4種類があります：

1. **バイトストリーム**：バイナリデータを扱うためのストリーム
   - 入力：`InputStream`（抽象クラス）とそのサブクラス
   - 出力：`OutputStream`（抽象クラス）とそのサブクラス

2. **文字ストリーム**：テキストデータを扱うためのストリーム
   - 入力：`Reader`（抽象クラス）とそのサブクラス
   - 出力：`Writer`（抽象クラス）とそのサブクラス

### 2. ファイル入出力の基本

#### ファイルからの読み込み（基本）

ファイルからテキストを読み込む最も基本的な方法は、`FileReader`と`BufferedReader`を組み合わせる方法です。

```java
try (BufferedReader reader = new BufferedReader(new FileReader("input.txt", StandardCharsets.UTF_8))) {
    String line;
    while ((line = reader.readLine()) != null) {
        System.out.println(line);
    }
} catch (IOException e) {
    e.printStackTrace();
}
```

**用語解説: try-with-resources**  
Java 7から導入された構文で、リソース（ここではBufferedReader）を自動的にクローズするための仕組みです。try文の括弧内でリソースを宣言すると、tryブロックの終了時に自動的にclose()メソッドが呼び出されます。

#### ファイルへの書き込み（基本）

ファイルにテキストを書き込む基本的な方法は、`FileWriter`と`BufferedWriter`を組み合わせる方法です。

```java
try (BufferedWriter writer = new BufferedWriter(new FileWriter("output.txt", StandardCharsets.UTF_8))) {
    writer.write("Hello, Java I/O!");
    writer.newLine();  // 改行を追加
    writer.write("This is a test.");
} catch (IOException e) {
    e.printStackTrace();
}
```

### 3. バッファリングの重要性

**用語解説: バッファリング**  
データを一時的に蓄えてから一括して処理する技術です。ディスクやネットワークなどの遅いデバイスへのアクセス回数を減らし、処理効率を向上させます。

バッファリングを使用すると、入出力処理の効率が大幅に向上します。例えば、`FileReader`/`FileWriter`だけを使うよりも、`BufferedReader`/`BufferedWriter`を組み合わせて使うほうが効率的です。

#### バッファリングの効果（計算量の観点から）

**用語解説: オーダー記法（Big O表記）**  
アルゴリズムの実行時間や必要なスペースが入力サイズによってどのように変化するかを表す記法です。例えば、O(1)は定数時間、O(n)は入力サイズに比例する時間を意味します。

バッファなしの場合、1バイトごとにディスクアクセスが発生するため、n文字の処理にO(n)回のディスクアクセスが必要です。一方、バッファありの場合、バッファサイズを b とすると、O(n/b)回のディスクアクセスで済みます。

例えば、1MBのファイルを1バイトずつ読み込むと1,048,576回のディスクアクセスが必要ですが、8KBのバッファを使用すると約128回のディスクアクセスで済みます。

### 4. Java NIOの基本

Java NIO（New I/O）は、Java 1.4から導入された高性能な入出力APIです。従来のIOと比較して、以下の特徴があります：

- ノンブロッキングI/O
- バッファ指向
- チャネルの概念
- セレクタの概念

**用語解説: ノンブロッキングI/O**  
従来のI/O（ブロッキングI/O）では、読み書きの操作中にスレッドが待機状態になりますが、ノンブロッキングI/Oでは、データの準備ができていなくても処理を続行できます。これにより、1つのスレッドで複数の入出力操作を効率的に処理できます。

#### NIOを使用したファイル読み込み

```java
try {
    Path path = Paths.get("input.txt");
    List<String> lines = Files.readAllLines(path, StandardCharsets.UTF_8);
    for (String line : lines) {
        System.out.println(line);
    }
} catch (IOException e) {
    e.printStackTrace();
}
```

#### NIOを使用したファイル書き込み

```java
try {
    Path path = Paths.get("output.txt");
    List<String> lines = Arrays.asList("Hello, Java NIO!", "This is a test.");
    Files.write(path, lines, StandardCharsets.UTF_8);
} catch (IOException e) {
    e.printStackTrace();
}
```

### 5. 文字エンコーディング

**用語解説: 文字エンコーディング**  
文字をバイト列に変換する方式です。代表的なものにUTF-8、UTF-16、Shift-JIS、ISO-8859-1などがあります。異なるエンコーディング間で変換を行うと文字化けの原因になります。

ファイルの読み書きを行う際は、適切な文字エンコーディングを指定することが重要です。特に日本語を含むファイルを扱う場合は注意が必要です。

Java 18 から、文字エンコーディングを指定しないときの既定値は OS に関係なく UTF-8 になりました（それより前は、Windows では Shift-JIS 系の MS932 でした）。
それでも、**読み書きするファイルの文字エンコーディングはコードの中で指定する** のが基本です。動かす Java のバージョンや設定に左右されず、読む人にも「このファイルは UTF-8」と伝わるからです。
この教材では、`new FileReader(ファイル名, StandardCharsets.UTF_8)` のように指定しています（`FileReader`/`FileWriter` に文字エンコーディングを渡す書き方は Java 11 から使えます）。下の `InputStreamReader` を使う書き方は、それより古い Java でも使える方法です。

```java
// UTF-8エンコーディングでファイルを読み込む
try (BufferedReader reader = new BufferedReader(
        new InputStreamReader(new FileInputStream("input.txt"), StandardCharsets.UTF_8))) {
    // 処理
}

// UTF-8エンコーディングでファイルに書き込む
try (BufferedWriter writer = new BufferedWriter(
        new OutputStreamWriter(new FileOutputStream("output.txt"), StandardCharsets.UTF_8))) {
    // 処理
}
```

## Eclipse操作ガイド

### クラスの作成

1. プロジェクト「JavaIO_Day1」を右クリックします。
2. 「新規」→「クラス」を選択します。
3. 「パッケージ」に、雛形コードの1行目の `package` のあとの名前（例：`io.basic`）を入力します。違う名前や空欄のまま作ると、雛形を貼り付けたときに1行目がエラーになります。
4. 「名前」に作成するクラス名（例：`FileIOBasic`）を入力します。
5. 「public static void main(String[] args)」にチェックを入れます。
6. 「完了」をクリックしてクラスを作成します。

### ファイルの作成と配置

1. プロジェクト「JavaIO_Day1」を右クリックします。
2. 「新規」→「ファイル」を選択します。
3. 「ファイル名」に作成するファイル名（例：`sample.log`）を入力します。
4. 「完了」をクリックしてファイルを作成します。

5. エディタでファイルを開き、内容を入力して保存します。

> プログラムを Eclipse から実行すると、`"input.txt"` のような相対パスは **プロジェクトのフォルダ** を起点に探されます。読み込むファイルは `src` の中ではなく、プロジェクト直下に置いてください。

### プログラムの実行

1. 実行したいクラスのエディタ上で右クリックします。
2. 「実行」→「Java アプリケーション」を選択します。
3. コンソール画面に実行結果が表示されます。

### デバッグの基本

1. ブレークポイントを設定したい行の左端をダブルクリックします（青い丸が表示されます）。
2. クラスのエディタ上で右クリックし、「デバッグ」→「Java アプリケーション」を選択します。
3. デバッグパースペクティブに切り替わり、ブレークポイントで実行が一時停止します。
4. 「ステップオーバー」（F6）、「ステップイン」（F5）、「ステップリターン」（F7）などのボタンで実行を制御します。
5. 変数の値は「変数」ビューで確認できます。

## コア演習（必須）

### 演習1: 基本的なファイル入出力（難易度：基本）

#### 課題
テキストファイルを読み込み、各行の先頭に行番号を付けて別のファイルに書き出すプログラムを作成してください。

#### 雛形コード
以下のクラスを作成してください：

```java
package io.basic;

import java.io.*;
import java.nio.charset.StandardCharsets;

/**
 * 基本的なファイル入出力を行うクラス
 */
public class FileNumbering {
    
    /**
     * 入力ファイルを読み込み、各行の先頭に行番号を付けて出力ファイルに書き出します。
     * 
     * @param inputFile 入力ファイルのパス
     * @param outputFile 出力ファイルのパス
     * @throws IOException 入出力エラーが発生した場合
     */
    public void numberLines(String inputFile, String outputFile) throws IOException {
        // TODO: ここに処理を実装
        // ヒント1: BufferedReaderとBufferedWriterを使用する
        // ヒント2: 行番号は1から始める
        // ヒント3: 行番号の後にはコロンとスペースを入れる（例: "1: この行は..."）
    }
    
    public static void main(String[] args) {
        FileNumbering app = new FileNumbering();
        try {
            app.numberLines("input.txt", "output.txt");
            System.out.println("処理が完了しました。");
        } catch (IOException e) {
            System.err.println("エラーが発生しました: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

#### 実装ヒント
1. `BufferedReader`を使って入力ファイルを1行ずつ読み込みます。
2. `BufferedWriter`を使って出力ファイルに書き込みます。
3. 行番号を管理するための変数を用意し、1行読み込むごとにインクリメントします。
4. try-with-resourcesを使用して、リソースの解放を確実に行います。

#### テスト用入力ファイル（input.txt）
```
これは1行目です。
これは2行目です。
これは3行目です。
日本語も正しく処理できるようにしましょう。
```

### 演習2: ログファイル解析（難易度：応用）

#### 課題
アクセスログファイルを解析し、以下の情報を抽出して表示するプログラムを作成してください：
1. 合計アクセス数
2. ステータスコード別のアクセス数（200, 404, 500など）
3. アクセス元IPアドレスの一覧とそれぞれのアクセス数

#### 雛形コード
以下のクラスを作成してください：

```java
package io.log;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * ログファイル解析を行うクラス
 */
public class LogAnalyzer {
    
    // ログの形式: IPアドレス - - [日時] "リクエスト" ステータスコード サイズ
    private static final Pattern LOG_PATTERN = 
            Pattern.compile("(\\S+) - - \\[(.+?)\\] \"(.+?)\" (\\d+) (\\d+|-)");
    
    /**
     * ログファイルを解析し、結果を表示します。
     * 
     * @param logFile ログファイルのパス
     * @throws IOException 入出力エラーが発生した場合
     */
    public void analyzeLog(String logFile) throws IOException {
        // TODO: ここに処理を実装
        // ヒント1: BufferedReaderを使用してログファイルを1行ずつ読み込む
        // ヒント2: 正規表現パターン(LOG_PATTERN)を使用して各行を解析
        // ヒント3: Map<String, Integer>を使用してステータスコード別、IPアドレス別のカウントを管理
    }
    
    /**
     * 解析結果を表示します。
     * 
     * @param totalAccess 合計アクセス数
     * @param statusCounts ステータスコード別のアクセス数
     * @param ipCounts IPアドレス別のアクセス数
     */
    private void displayResults(int totalAccess, Map<String, Integer> statusCounts, Map<String, Integer> ipCounts) {
        // TODO: ここに処理を実装
        // ヒント: System.out.printlnを使用して結果を整形して表示
    }
    
    public static void main(String[] args) {
        LogAnalyzer analyzer = new LogAnalyzer();
        try {
            analyzer.analyzeLog("access.log");
        } catch (IOException e) {
            System.err.println("エラーが発生しました: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

#### 実装ヒント
1. `BufferedReader`を使ってログファイルを1行ずつ読み込みます。
2. 正規表現パターン`LOG_PATTERN`を使用して、各行からIPアドレスとステータスコードを抽出します。
3. `Map<String, Integer>`を使用して、ステータスコード別とIPアドレス別のアクセス数をカウントします。
4. 解析結果を整形して表示します。

#### テスト用ログファイル（access.log）
```
192.168.1.1 - - [28/May/2025:10:15:32 +0900] "GET /index.html HTTP/1.1" 200 1234
192.168.1.2 - - [28/May/2025:10:16:45 +0900] "GET /about.html HTTP/1.1" 200 2345
192.168.1.1 - - [28/May/2025:10:17:21 +0900] "GET /contact.html HTTP/1.1" 200 3456
192.168.1.3 - - [28/May/2025:10:18:10 +0900] "GET /nonexistent.html HTTP/1.1" 404 567
192.168.1.2 - - [28/May/2025:10:19:05 +0900] "GET /index.html HTTP/1.1" 200 1234
192.168.1.4 - - [28/May/2025:10:20:30 +0900] "GET /error.html HTTP/1.1" 500 789
192.168.1.1 - - [28/May/2025:10:21:15 +0900] "GET /products.html HTTP/1.1" 200 4567
192.168.1.3 - - [28/May/2025:10:22:40 +0900] "GET /about.html HTTP/1.1" 200 2345
192.168.1.4 - - [28/May/2025:10:23:55 +0900] "GET /nonexistent.html HTTP/1.1" 404 567
192.168.1.2 - - [28/May/2025:10:25:12 +0900] "GET /contact.html HTTP/1.1" 200 3456
```

### 演習3: CSVファイル処理（難易度：応用）

#### 課題
CSVファイルを読み込み、特定の条件に合致するレコードを抽出して別のCSVファイルに書き出すプログラムを作成してください。

**入力の前提**：この演習で読み込むのは、値を引用符（`"`）で囲んでおらず、値の中にカンマ（`,`）・引用符・改行も入っていないCSVファイルだけとします（下の `users.csv` がそうです）。この前提があるので、`split(",")` で分けられます（行の最後の値が空のとき、`split(",")` はその空の値を捨てますが、この演習で使うのは3番目の年齢だけなので、困りません）。

> 実際の業務のCSVには、`1,"山田, 太郎",35` のように、引用符で囲んだ値の中にカンマが入っているものもあります。`split(",")` はこのカンマでも分けてしまうので、3番目のフィールドが年齢ではなくなります。このようなCSVを読むときは、Apache Commons CSV などのCSV用のライブラリを使います。

#### 雛形コード
以下のクラスを作成してください：

```java
package io.csv;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * CSVファイル処理を行うクラス
 */
public class CsvProcessor {
    
    /**
     * CSVファイルを読み込み、条件に合致するレコードを抽出して別のCSVファイルに書き出します。
     * 条件: 年齢が30歳以上のレコード
     * 
     * @param inputCsv 入力CSVファイルのパス
     * @param outputCsv 出力CSVファイルのパス
     * @throws IOException 入出力エラーが発生した場合
     */
    public void processCSV(String inputCsv, String outputCsv) throws IOException {
        // TODO: ここに処理を実装
        // ヒント1: BufferedReaderとBufferedWriterを使用する
        // ヒント2: String.split(",")を使用してCSVの各フィールドを分割
        // ヒント3: 1行目はヘッダーとして扱い、そのまま出力する
        // ヒント4: 2行目以降は年齢（3番目のフィールド）が30以上のレコードのみ出力
    }
    
    public static void main(String[] args) {
        CsvProcessor processor = new CsvProcessor();
        try {
            processor.processCSV("users.csv", "filtered_users.csv");
            System.out.println("処理が完了しました。");
        } catch (IOException e) {
            System.err.println("エラーが発生しました: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

#### 実装ヒント
1. `BufferedReader`を使って入力CSVファイルを1行ずつ読み込みます。
2. 1行目はヘッダーとして扱い、そのまま出力します。
3. 2行目以降は、`String.split(",")`を使用して各フィールドに分割します。
4. 年齢（3番目のフィールド）が30以上のレコードのみを`BufferedWriter`を使って出力CSVファイルに書き出します。
5. try-with-resourcesを使用して、リソースの解放を確実に行います。

#### テスト用CSVファイル（users.csv）
```
id,name,age,email
1,山田太郎,35,yamada@example.com
2,佐藤花子,28,sato@example.com
3,鈴木一郎,42,suzuki@example.com
4,田中美咲,25,tanaka@example.com
5,伊藤健太,31,ito@example.com
6,渡辺裕子,39,watanabe@example.com
7,小林誠,27,kobayashi@example.com
8,加藤洋平,33,kato@example.com
9,松本さくら,24,matsumoto@example.com
10,井上大輔,45,inoue@example.com
```

## 発展演習（オプション）

### 発展演習1: バイナリファイルのコピー（難易度：発展）

#### 課題
バイナリファイル（画像やPDFなど）を効率的にコピーするプログラムを作成してください。バッファリングを使用して、大きなファイルでも効率よくコピーできるようにしてください。

#### 雛形コード
以下のクラスを作成してください：

```java
package io.binary;

import java.io.*;

/**
 * バイナリファイルのコピーを行うクラス
 */
public class BinaryFileCopier {
    
    /**
     * バイナリファイルをコピーします。
     * 
     * @param sourceFile コピー元ファイルのパス
     * @param targetFile コピー先ファイルのパス
     * @param bufferSize バッファサイズ（バイト単位）
     * @return コピーしたバイト数
     * @throws IOException 入出力エラーが発生した場合
     */
    public long copyFile(String sourceFile, String targetFile, int bufferSize) throws IOException {
        // TODO: ここに処理を実装
        // ヒント1: FileInputStreamとFileOutputStreamを使用する
        // ヒント2: BufferedInputStreamとBufferedOutputStreamでラップする
        // ヒント3: 指定されたバッファサイズの byte[] を用意し、read/writeを繰り返す
        // ヒント4: コピーしたバイト数を返す
        return 0; // 仮の戻り値
    }
    
    /**
     * 異なるバッファサイズでのコピー性能を比較します。
     * 
     * @param sourceFile コピー元ファイルのパス
     * @throws IOException 入出力エラーが発生した場合
     */
    public void compareBufferSizes(String sourceFile) throws IOException {
        // TODO: ここに処理を実装
        // ヒント1: 異なるバッファサイズ（例: 1KB, 8KB, 64KB, 1MB）でコピーを実行
        // ヒント2: 各コピーの実行時間を計測して表示
    }
    
    public static void main(String[] args) {
        BinaryFileCopier copier = new BinaryFileCopier();
        try {
            // 任意のバイナリファイル（画像やPDFなど）のパスを指定
            String sourceFile = "sample.jpg";
            
            // 異なるバッファサイズでの性能比較
            copier.compareBufferSizes(sourceFile);
            
            // 最適なバッファサイズでコピー
            long bytesCopied = copier.copyFile(sourceFile, "copied_" + sourceFile, 8192);
            System.out.println("コピーが完了しました。コピーしたバイト数: " + bytesCopied);
        } catch (IOException e) {
            System.err.println("エラーが発生しました: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

#### 実装ヒント
1. `FileInputStream`と`FileOutputStream`を使用してバイナリファイルを読み書きします。
2. `BufferedInputStream`と`BufferedOutputStream`でラップして、バッファリングを有効にします。
3. 指定されたバッファサイズの`byte[]`配列を用意し、`read`/`write`メソッドを使って一定量ずつデータを転送します。
4. 異なるバッファサイズでのコピー性能を比較するために、`System.currentTimeMillis()`などを使って実行時間を計測します。

### 発展演習2: プロパティファイルの操作（難易度：発展）

#### 課題
アプリケーションの設定を管理するためのプロパティファイル操作クラスを作成してください。プロパティの読み込み、更新、保存ができるようにしてください。

#### 雛形コード
以下のクラスを作成してください：

```java
package io.properties;

import java.io.*;
import java.util.*;

/**
 * プロパティファイルを操作するクラス
 */
public class ConfigManager {
    
    private Properties properties;
    private String configFile;
    
    /**
     * コンストラクタ
     * 
     * @param configFile プロパティファイルのパス
     */
    public ConfigManager(String configFile) {
        this.configFile = configFile;
        this.properties = new Properties();
    }
    
    /**
     * プロパティファイルを読み込みます。
     * 
     * @throws IOException 入出力エラーが発生した場合
     */
    public void load() throws IOException {
        // TODO: ここに処理を実装
        // ヒント: FileInputStreamとPropertiesクラスのloadメソッドを使用
    }
    
    /**
     * プロパティ値を取得します。
     * 
     * @param key プロパティのキー
     * @return プロパティの値（キーが存在しない場合はnull）
     */
    public String getProperty(String key) {
        // TODO: ここに処理を実装
        // ヒント: PropertiesクラスのgetPropertyメソッドを使用
        return null; // 仮の戻り値
    }
    
    /**
     * プロパティ値を取得します。キーが存在しない場合はデフォルト値を返します。
     * 
     * @param key プロパティのキー
     * @param defaultValue デフォルト値
     * @return プロパティの値（キーが存在しない場合はデフォルト値）
     */
    public String getProperty(String key, String defaultValue) {
        // TODO: ここに処理を実装
        // ヒント: PropertiesクラスのgetPropertyメソッドを使用
        return null; // 仮の戻り値
    }
    
    /**
     * プロパティ値を設定します。
     * 
     * @param key プロパティのキー
     * @param value プロパティの値
     */
    public void setProperty(String key, String value) {
        // TODO: ここに処理を実装
        // ヒント: PropertiesクラスのsetPropertyメソッドを使用
    }
    
    /**
     * プロパティファイルに変更を保存します。
     * 
     * @param comments コメント（ファイルの先頭に追加される）
     * @throws IOException 入出力エラーが発生した場合
     */
    public void save(String comments) throws IOException {
        // TODO: ここに処理を実装
        // ヒント: FileOutputStreamとPropertiesクラスのstoreメソッドを使用
    }
    
    /**
     * すべてのプロパティを表示します。
     */
    public void listProperties() {
        // TODO: ここに処理を実装
        // ヒント: PropertiesクラスのstringPropertyNamesメソッドを使用してキーの一覧を取得し、
        // 各キーに対応する値を表示
    }
    
    public static void main(String[] args) {
        ConfigManager configManager = new ConfigManager("config.properties");
        try {
            // 既存のプロパティファイルがあれば読み込む
            try {
                configManager.load();
                System.out.println("既存の設定を読み込みました。");
            } catch (FileNotFoundException e) {
                System.out.println("新しい設定ファイルを作成します。");
            }
            
            // プロパティを設定
            configManager.setProperty("app.name", "MyApp");
            configManager.setProperty("app.version", "1.0.0");
            configManager.setProperty("app.language", "ja");
            configManager.setProperty("db.url", "jdbc:mysql://localhost:3306/mydb");
            configManager.setProperty("db.user", "user");
            configManager.setProperty("db.password", "password");
            
            // プロパティを保存
            configManager.save("アプリケーション設定");
            System.out.println("設定を保存しました。");
            
            // すべてのプロパティを表示
            configManager.listProperties();
            
            // 特定のプロパティを取得
            System.out.println("アプリケーション名: " + configManager.getProperty("app.name"));
            System.out.println("データベースURL: " + configManager.getProperty("db.url"));
            System.out.println("存在しないプロパティ: " + configManager.getProperty("nonexistent", "デフォルト値"));
        } catch (IOException e) {
            System.err.println("エラーが発生しました: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

#### 実装ヒント
1. `Properties`クラスを使用してプロパティを管理します。
2. `load()`メソッドでは、`FileInputStream`と`Properties.load()`メソッドを使用してプロパティファイルを読み込みます。
3. `getProperty()`メソッドでは、`Properties.getProperty()`メソッドを使用してプロパティ値を取得します。
4. `setProperty()`メソッドでは、`Properties.setProperty()`メソッドを使用してプロパティ値を設定します。
5. `save()`メソッドでは、`FileOutputStream`と`Properties.store()`メソッドを使用してプロパティファイルに保存します。
6. `listProperties()`メソッドでは、`Properties.stringPropertyNames()`メソッドを使用してキーの一覧を取得し、各キーに対応する値を表示します。

## 作業の保存と提出

演習が終わったら、コマンドプロンプトで提出用のリポジトリに移動し（Macは `cd ~/work/training`）、コミットしてプッシュします。

```
cd /d C:\work\training
git status
git add JavaIO_Day1/src
git commit -m "Day1 入出力処理の演習"
git push -u origin day01
```

Day1 では、書いたソース（`src` フォルダ）だけをコミットします。演習で読み書きしたファイルは、教材に載っているサンプルか、自分で用意した画像などなので、提出しません。**自分の写真や書類を間違えて送らないように、`JavaIO_Day1` をまとめて `git add` しないでください。**

`git status` に `JavaIO_Day1/` が表示されないときは、プロジェクトを `training` フォルダの外に作っていないかを確かめてください。プッシュしたら、[Gitによる資産管理](../phase0/git.md)の「毎日の提出の流れ」の 4. のとおり、プルリクエストを作ります。

> `.class` ファイルや Eclipse の設定ファイル、`.log` のファイルは、Phase0 で作った `.gitignore` によって、コミットされません。
>
> Day2 からは、日ごとに新しいブランチでプロジェクトを作ります。前の日のプルリクエストがまだマージされていないと、Eclipse で前の日のプロジェクトのファイルが消えたように見えますが、前の日のブランチに残っています。マージして、`main` に取り込んだあとに作ったブランチでは、また表示されます。

## 解説と補足

### 入出力処理の効率化

ファイル入出力処理を効率化するためには、以下の点に注意することが重要です：

1. **適切なバッファサイズの選択**：
   - 小さすぎるバッファサイズはディスクアクセスの回数が増えて非効率
   - 大きすぎるバッファサイズはメモリ消費が増大
   - 一般的には8KB〜64KBが適切とされる

2. **リソースの適切な解放**：
   - try-with-resourcesを使用して確実にクローズする
   - 明示的にクローズしない場合、ファイルハンドルのリークが発生する可能性がある

3. **適切なストリームの選択**：
   - テキストデータには文字ストリーム（Reader/Writer）
   - バイナリデータにはバイトストリーム（InputStream/OutputStream）
   - 大量のデータを一度に処理する場合はNIOの`Files`クラスのメソッド

4. **文字エンコーディングの明示的な指定**：
   - プラットフォームのデフォルトエンコーディングに依存しない
   - 国際化対応のためにUTF-8を使用することが推奨される

### 実務での入出力処理の例

実務では、以下のような入出力処理がよく使われます：

1. **ログファイルの解析**：
   - アクセスログやエラーログを解析して統計情報を抽出
   - 特定のパターンに一致するログエントリを検索

2. **データの変換**：
   - CSVファイルからデータベースへのインポート
   - データベースからCSVファイルへのエクスポート
   - あるフォーマットから別のフォーマットへの変換

3. **設定ファイルの管理**：
   - アプリケーションの設定をプロパティファイルやXMLファイルで管理
   - 実行時に設定を読み込み、必要に応じて更新

4. **一時ファイルの作成と管理**：
   - 処理の中間結果を一時ファイルに保存
   - 処理完了後に一時ファイルを削除

5. **大容量ファイルの処理**：
   - 一度にメモリに読み込めない大きなファイルを分割して処理
   - ストリーム処理によるメモリ効率の向上

### パフォーマンスに関する考察

入出力処理のパフォーマンスは、アプリケーション全体のパフォーマンスに大きな影響を与えます。以下の点に注意することで、パフォーマンスを向上させることができます：

1. **ディスクアクセスの最小化**：
   - バッファリングの活用
   - 必要なデータのみを読み込む（全ファイルを読み込まない）
   - 書き込みの場合は、小さな書き込みを集約して一度に書き込む

2. **適切なデータ構造の選択**：
   - 大量のデータを処理する場合は、メモリ効率の良いデータ構造を選択
   - 検索が頻繁に行われる場合は、ハッシュマップなどの効率的な検索が可能なデータ構造を使用

3. **並列処理の活用**：
   - 複数のファイルを同時に処理する場合は、並列処理を検討
   - ただし、同一ファイルへの並列アクセスには注意が必要

4. **NIOの活用**：
   - チャネルとバッファを使用した効率的なI/O
   - メモリマップドファイルによる大容量ファイルの効率的な処理

## 今日のまとめ

冒頭のログは、10行なら目で数えられました。演習2のプログラムは、行が増えても、同じコードのまま数えられます。1行ずつ読んで処理するので、ファイル全体をメモリに読み込む必要もありません。

3つの演習は、どれも同じ形をしています。

1. ファイルを開く（`try-with-resources` で、終わったら必ず閉じる）
2. `readLine()` が `null` を返すまで、1行ずつ読む
3. 1行ごとに、書く・数える・選ぶのどれかをする

変わるのは3だけです。配属先でファイルを扱う仕事を頼まれたら、「1行ごとに何をするのか」を先に決めると、残りは今日の形がそのまま使えます。読み書きするときは、文字コード（今日は UTF-8）も必ず確かめてください。
