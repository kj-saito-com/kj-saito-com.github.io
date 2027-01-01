---
layout: default
title: "Day 8: 集計関数と分析関数の実践的活用"
---
# Day 8: 集計関数と分析関数の実践的活用

[元の表とデータを見る（Day 7〜9 共通）](#書籍管理のテーブル構成)

## 学習の目的と背景

Day7 と同じ書店で、売り場担当から、2つのことを頼まれました。

> **依頼1**：3冊以上あるカテゴリは専用の棚にして、残りは「その他」の棚にまとめます。専用の棚にするカテゴリを教えてください。

> **依頼2**：カテゴリごとに、価格の高い方から3位までの本に、立ち読み用の見本を置きます。どの本に置くかを教えてください。

どちらも「カテゴリごと」の依頼ですが、渡す結果の形は違います。Programming のところだけを見ると、次のようになります。

**依頼1の結果**

| カテゴリ | 書籍数 | 平均価格 |
|---|---|---|
| Programming | 11 | 49.99 |

**依頼2の結果**

| カテゴリ | 順位 | タイトル | 価格 |
|---|---|---|---|
| Programming | 1 | Design Patterns | 59.99 |
| Programming | 1 | Head First Design Patterns 2nd Edition | 59.99 |
| Programming | 3 | Java Concurrency in Practice | 54.99 |
| Programming | 3 | Refactoring 2nd Edition | 54.99 |

**先に考える**：依頼1は、`GROUP BY` でカテゴリごとに1行にまとめ、`HAVING`（まとめたあとの行を絞る条件）で3冊以上に絞ると作れます。依頼2も、同じように `GROUP BY c.name`（カテゴリの名前でまとめる）を使って作れるでしょうか。できる・できないと、その理由を、手元のメモに1〜2文で書いてください。

<details markdown="1">
<summary>書いたら開く</summary>

`GROUP BY c.name` では作れません。`GROUP BY` は、同じカテゴリの行を **1行にまとめる** ので、1冊ずつのタイトルと価格が残らないからです。依頼2では、本ごとの行を **残したまま**、カテゴリの中での順位を付けたいのです。

これをするのが、3節「分析関数（ウィンドウ関数）の基本」で学ぶ **ウィンドウ関数** です。

</details>

今日は、行をまとめる **集計関数** と、行を残したまま計算する **ウィンドウ関数** を使います。終わったときに、依頼を読んで、どちらが要るかを自分で選べるようになるのが目標です。

{% include book-tables.md %}

## 準備

### 書いたSQLの保存と提出

Day6 と同じように、`day08` ブランチを作り、書いたSQLと記録は、提出用のリポジトリの `day08` フォルダに保存して提出します。

### 演習の準備：サンプルデータを入れる

演習は、Day6で作った書籍管理データベース（`practice` データベース）を使います。結果を確かめやすいように、Day6の解答例と同じテーブルにデータを増やしたSQLを用意しました。

1. [books-sample.sql](books-sample.sql) を開き、中身を全部コピーします。
2. `practice` データベースにつないだSQLエディタに貼り付けて、全部実行します。

同じ名前のテーブルは消してから作り直すので、Day6で自分が入れたデータは消えます（残したい場合は、先に別のデータベースで試してください）。データを壊してしまったときも、もう一度実行すれば元に戻せます。

## 学習内容の解説

全部を覚えてから課題に進む必要はありません。1節と3節を先に読み、ほかの節は、課題で必要になったら戻ってきてください。

| 課題 | 主に使う節 |
|---|---|
| 課題1「集計して比べる」 | 1節「集計関数の基本」 |
| 課題2「行を残したまま、順位や前後を出す」 | 3節「分析関数（ウィンドウ関数）の基本」、4節「高度な分析関数」 |
| 課題3「構文の確認」 | 4節「高度な分析関数」、5節「集計関数と分析関数の組み合わせ」 |

### 1. 集計関数の基本

集計関数は、複数の行からデータを集約して単一の結果を返す関数です。PostgreSQLでは以下の基本的な集計関数が提供されています：

#### 基本的な集計関数

- **COUNT**: 行数をカウントします
- **SUM**: 数値の合計を計算します
- **AVG**: 数値の平均を計算します
- **MIN**: 最小値を返します
- **MAX**: 最大値を返します

```sql
-- 基本的な集計関数の例
SELECT 
    COUNT(*) AS total_books,
    SUM(price) AS total_price,
    AVG(price) AS average_price,
    MIN(price) AS min_price,
    MAX(price) AS max_price
FROM books;
```

#### GROUP BY句との組み合わせ

GROUP BY句を使用すると、指定した列の値ごとに集計を行うことができます。

```sql
-- カテゴリごとの書籍数と平均価格
SELECT 
    c.name AS category,
    COUNT(b.id) AS book_count,
    AVG(b.price) AS average_price
FROM 
    categories c
JOIN 
    book_categories bc ON c.id = bc.category_id
JOIN 
    books b ON bc.book_id = b.id
GROUP BY 
    c.id, c.name
ORDER BY 
    book_count DESC;
```

#### HAVING句による集計結果のフィルタリング

HAVING句を使用すると、集計結果に対して条件を適用できます。

```sql
-- 平均価格が40ドルを超えるカテゴリ
SELECT 
    c.name AS category,
    COUNT(b.id) AS book_count,
    AVG(b.price) AS average_price
FROM 
    categories c
JOIN 
    book_categories bc ON c.id = bc.category_id
JOIN 
    books b ON bc.book_id = b.id
GROUP BY 
    c.id, c.name
HAVING 
    AVG(b.price) > 40
ORDER BY 
    average_price DESC;
```

### 2. 高度な集計関数

PostgreSQLでは、基本的な集計関数に加えて、より高度な集計機能も提供されています。

#### 統計関数

- **STDDEV**: 標準偏差を計算します
- **VARIANCE**: 分散を計算します
- **CORR**: 相関係数を計算します
- **PERCENTILE_CONT**: 連続パーセンタイルを計算します
- **PERCENTILE_DISC**: 離散パーセンタイルを計算します

```sql
-- 価格の統計情報
SELECT 
    AVG(price) AS average_price,
    STDDEV(price) AS price_stddev,
    VARIANCE(price) AS price_variance,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price) AS median_price
FROM books;
```

#### 条件付き集計

- **COUNT(DISTINCT ...)**: 重複を除いた行数をカウントします
- **SUM(CASE WHEN ... THEN ... ELSE ... END)**: 条件に基づいて合計を計算します

```sql
-- 価格帯ごとの書籍数
SELECT 
    COUNT(*) AS total_books,
    COUNT(DISTINCT publisher_id) AS publisher_count,
    SUM(CASE WHEN price < 30 THEN 1 ELSE 0 END) AS low_price_books,
    SUM(CASE WHEN price >= 30 AND price < 50 THEN 1 ELSE 0 END) AS mid_price_books,
    SUM(CASE WHEN price >= 50 THEN 1 ELSE 0 END) AS high_price_books
FROM books;
```

#### 文字列集約

- **STRING_AGG**: 文字列を連結します

```sql
-- 出版社ごとの書籍タイトル一覧
SELECT 
    p.name AS publisher,
    STRING_AGG(b.title, ', ' ORDER BY b.publication_year) AS book_titles
FROM 
    publishers p
JOIN 
    books b ON p.id = b.publisher_id
GROUP BY 
    p.id, p.name;
```

### 3. 分析関数（ウィンドウ関数）の基本

分析関数（ウィンドウ関数）は、結果セットの「ウィンドウ」（行の集合）に対して計算を行い、各行に対して値を返します。GROUP BY句とは異なり、行の集約は行わず、各行は結果セットに残ります。

#### 基本的な構文

```sql
function_name() OVER ([PARTITION BY column1, column2, ...] [ORDER BY column3, column4, ...] [frame_clause])
```

- **PARTITION BY**: 計算を行うグループを指定します
- **ORDER BY**: 計算を行う順序を指定します
- **frame_clause**: 現在の行に対するウィンドウフレーム（範囲）を指定します

#### ランキング関数

- **ROW_NUMBER**: 各行に一意の連番を割り当てます
- **RANK**: 同じ値の行には同じランクを割り当て、次のランクはスキップします
- **DENSE_RANK**: 同じ値の行には同じランクを割り当て、次のランクはスキップしません
- **NTILE**: 行を指定した数のグループに分割します

```sql
-- 価格に基づく書籍のランキング
SELECT 
    title,
    price,
    ROW_NUMBER() OVER (ORDER BY price DESC) AS row_num,
    RANK() OVER (ORDER BY price DESC) AS price_rank,
    DENSE_RANK() OVER (ORDER BY price DESC) AS dense_rank,
    NTILE(4) OVER (ORDER BY price DESC) AS quartile
FROM books;
```

#### パーティション分割

PARTITION BY句を使用すると、指定した列の値ごとに独立した計算を行うことができます。

```sql
-- カテゴリごとの価格ランキング
SELECT 
    c.name AS category,
    b.title,
    b.price,
    RANK() OVER (PARTITION BY c.id ORDER BY b.price DESC) AS category_price_rank
FROM 
    books b
JOIN 
    book_categories bc ON b.id = bc.book_id
JOIN 
    categories c ON bc.category_id = c.id
ORDER BY 
    category, category_price_rank;
```

### 4. 高度な分析関数

PostgreSQLでは、基本的なランキング関数に加えて、より高度な分析機能も提供されています。

#### 集計ウィンドウ関数

集計関数をウィンドウ関数として使用することができます。

```sql
-- 累積合計と移動平均
SELECT 
    b.title,
    b.publication_year,
    b.price,
    SUM(b.price) OVER (ORDER BY b.publication_year) AS cumulative_sum,
    AVG(b.price) OVER (ORDER BY b.publication_year ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING) AS moving_avg
FROM 
    books b
ORDER BY 
    b.publication_year;
```

#### オフセット関数

- **LAG**: 現在の行より前の行の値を取得します
- **LEAD**: 現在の行より後の行の値を取得します
- **FIRST_VALUE**: ウィンドウの最初の行の値を取得します
- **LAST_VALUE**: ウィンドウの最後の行の値を取得します

```sql
-- 前年と翌年の書籍価格との比較
SELECT 
    b.title,
    b.publication_year,
    b.price,
    LAG(b.price) OVER (ORDER BY b.publication_year) AS prev_year_price,
    LEAD(b.price) OVER (ORDER BY b.publication_year) AS next_year_price,
    b.price - LAG(b.price) OVER (ORDER BY b.publication_year) AS price_diff_from_prev
FROM 
    books b
ORDER BY 
    b.publication_year;
```

#### ウィンドウフレーム

ウィンドウフレームを使用すると、現在の行に対する計算の範囲を細かく制御できます。

```sql
-- 様々なウィンドウフレームの例
SELECT 
    b.title,
    b.publication_year,
    b.price,
    AVG(b.price) OVER () AS overall_avg,
    AVG(b.price) OVER (ORDER BY b.publication_year) AS cumulative_avg,
    AVG(b.price) OVER (ORDER BY b.publication_year ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING) AS moving_avg_3rows,
    -- publication_year は整数なので、範囲も整数で書く（前後1年 = 1 PRECEDING / 1 FOLLOWING）
    AVG(b.price) OVER (ORDER BY b.publication_year RANGE BETWEEN 1 PRECEDING AND 1 FOLLOWING) AS moving_avg_3years
FROM 
    books b
ORDER BY 
    b.publication_year;
```

`ROWS` は「前後の **行**」、`RANGE` は「並べ替えの値が前後いくつ以内の行」を範囲にします。`publication_year` が 2017 の行なら、`RANGE BETWEEN 1 PRECEDING AND 1 FOLLOWING` は出版年が 2016〜2018 の本すべての平均です。`INTERVAL '1 YEAR'` のような期間の書き方は、並べ替えの列が日付型（`DATE` や `TIMESTAMP`）のときに使います。

### 5. 集計関数と分析関数の組み合わせ

集計関数と分析関数を組み合わせることで、より複雑なデータ分析が可能になります。

#### 集計結果と元データの比較

```sql
-- 各書籍の価格と、カテゴリ平均との差
SELECT 
    c.name AS category,
    b.title,
    b.price,
    AVG(b.price) OVER (PARTITION BY c.id) AS category_avg_price,
    b.price - AVG(b.price) OVER (PARTITION BY c.id) AS diff_from_category_avg,
    (b.price / AVG(b.price) OVER (PARTITION BY c.id) - 1) * 100 AS percent_diff
FROM 
    books b
JOIN 
    book_categories bc ON b.id = bc.book_id
JOIN 
    categories c ON bc.category_id = c.id
ORDER BY 
    category, b.price DESC;
```

#### パーセンタイルと四分位数

```sql
-- 価格の四分位数と、各書籍の位置付け
WITH price_stats AS (
    SELECT 
        PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY price) AS q1,
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price) AS median,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY price) AS q3,
        AVG(price) AS avg_price,
        STDDEV(price) AS stddev_price
    FROM books
)
SELECT 
    b.title,
    b.price,
    ps.q1,
    ps.median,
    ps.q3,
    CASE 
        WHEN b.price < ps.q1 THEN 'Low'
        WHEN b.price < ps.median THEN 'Below Median'
        WHEN b.price < ps.q3 THEN 'Above Median'
        ELSE 'High'
    END AS price_category,
    (b.price - ps.avg_price) / ps.stddev_price AS z_score
FROM 
    books b
CROSS JOIN 
    price_stats ps
ORDER BY 
    b.price;
```

#### 時系列分析

```sql
-- 年ごとの書籍数と平均価格の推移
SELECT 
    b.publication_year,
    COUNT(*) AS book_count,
    AVG(b.price) AS avg_price,
    SUM(COUNT(*)) OVER (ORDER BY b.publication_year) AS cumulative_count,
    AVG(AVG(b.price)) OVER (ORDER BY b.publication_year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS moving_avg_3years
FROM 
    books b
GROUP BY 
    b.publication_year
ORDER BY 
    b.publication_year;
```

### 6. A5M2での実行と分析

A5M2では、集計関数と分析関数を使用したクエリの結果を視覚的に確認できます。

#### 結果のエクスポートと可視化

1. クエリを実行し、結果タブで出力を確認します
2. 結果セットをCSVやExcelにエクスポートします
   - 右クリックメニューから「CSVエクスポート」または「Excelエクスポート」を選択
3. エクスポートしたデータをExcelやその他のツールで可視化します

#### クエリの保存と再利用

1. よく使用するクエリはSQLファイルとして保存します
   - 「ファイル」→「名前を付けて保存」を選択
2. クエリライブラリ機能を使用して、クエリを整理・管理します
   - 「ツール」→「クエリライブラリ」を選択

## 実践課題（演習）

### 課題の舞台

課題では、Day7 と同じ書店で、社内システムを担当しているつもりで、店の人から頼まれた一覧を作ります。冒頭の依頼1は課題1の3、依頼2は課題2の1で答えます。頼む人は次の3人です。

| 頼む人 | 仕事 |
|---|---|
| 仕入れ担当 | 出版社と話して、店に置く本を決める |
| 売り場担当 | カテゴリごとの棚に本を並べ、フェア（特集の棚）を作る |
| 通販サイト担当 | 通販サイトに載せる情報を決める |

**どの課題も、次の順に進めます。**

1. 「依頼」と「決まり」を読み、結果が何行になるか、どんな列がいるかを先に考えます。
2. クエリを書いて実行します。
3. 「確かめ方」と比べます。行数が合っていても、書いてある行の値まで確かめます。

**完了の条件**（課題1・課題2の全部）

- 「決まり」のとおりの結果になり、「確かめ方」と合っている
- 使った集計関数・ウィンドウ関数を選んだ理由を、クエリの上にコメントで1行書いてある

課題3は、使う機会の少ない書き方を短く試す **確認問題** です。時間が足りなければ、あとに回してかまいません。

### 課題1: 集計して比べる

#### 1. 出版社ごとの冊数と価格

**依頼（仕入れ担当）**：来月の仕入れの打ち合わせで、出版社ごとに、扱っている冊数と価格の幅を見比べます。まだ本がない出版社も、これから増やす相手なので入れてください。

**決まり**
- 出版社ごとに、書籍数・平均価格・最高価格・最低価格を出す。平均は小数第2位までにする
- 本がない出版社は、書籍数を 0、価格を空（NULL）にする
- 書籍数の多い順に並べる。同じ冊数なら、出版社の名前順

**確かめ方**：6行。Addison-Wesley は 12冊・平均 51.66・最高 64.99・最低 39.99。Manning Publications と No Starch Press は 0冊で、価格は3つとも空。

#### 2. 出版年ごとの冊数

**依頼（仕入れ担当）**：棚の本が、どの年に偏っているかを知りたいです。偏っていたら、次の仕入れで調整します。

**決まり**
- 出版年ごとに、書籍数と平均価格（小数第2位まで）を出す
- 出版年が登録されていない書籍は入れない。本がない年は出さなくてよい
- 書籍数の多い順に並べる。同じ冊数なら、出版年の古い順

**確かめ方**：14行。1行目は 2020年・4冊・平均 54.99、2行目は 2017年・3冊・平均 49.32。

#### 3. 専用の棚を作るカテゴリ

**依頼（売り場担当）**：3冊以上あるカテゴリは専用の棚にして、残りは「その他」の棚にまとめます。専用の棚にするカテゴリを教えてください。

**決まり**
- 書籍が3冊以上あるカテゴリだけを、書籍数と平均価格（小数第2位まで）と一緒に出す
- 2つのカテゴリに入っている本は、両方で1冊と数える（両方の棚に置くため）
- 書籍数の多い順に並べる。同じ冊数なら、カテゴリの名前順

**確かめ方**：2行。Software Engineering は 14冊・平均 50.92、Programming は 11冊・平均 49.99。

#### 4. 著者ごとの冊数

**依頼（売り場担当）**：著者名の仕切り板を棚に入れます。何冊ある著者の仕切り板を作るかを決めたいので、著者ごとの冊数を出してください。

**決まり**
- 著者ごとに、書籍数と平均価格（小数第2位まで）を出す。本がない著者は出さない
- 共著の本は、それぞれの著者で1冊と数える
- 書籍数の多い順に並べる。同じ冊数なら、著者の名前（名・姓の順につないだもの）順

**確かめ方**：24行。1行目は Robert Martin・4冊・平均 41.99。書籍数を全部足すと 32 になり、書籍の数（21冊）より多くなります。なぜ多くなるのかを、クエリの上のコメントに書いてください。

### 課題2: 行を残したまま、順位や前後を出す

`GROUP BY` では行がまとまってしまい、1冊ずつの情報が残りません。この課題では、ウィンドウ関数を使います。

#### 1. 見本を置く本

**依頼（売り場担当）**：高い本ほど、中身を確かめてから買いたいというお客さんが多いので、カテゴリごとに、価格の高い方から3位までの本に、立ち読み用の見本を置きます。

**決まり**
- カテゴリごとに、価格の高い順の順位を付け、3位までの本を出す。価格が登録されていない（NULL の）本は、順位を付けない
- 同じ価格の本は、同じ順位にする。その分、次の順位は飛ばす（1位が2冊なら、次は3位）
- 同じ順位の本が何冊あっても、3位までに入っていれば全部出す。3冊より多くなってもよい
- カテゴリの名前順、その中は順位の順に並べる。同じ順位の本の順番は決めない

**確かめ方**：13行（Database 2行、DevOps 2行、Programming 4行、Software Engineering 4行、Web Development 1行）。Programming の順位は 1・1・3・3。

#### 2. 商品ページの「前の本・次の本」

**依頼（通販サイト担当）**：商品ページに、同じ出版社の本を出版年の順にたどれる「前の本」「次の本」のリンクを付けます。リンクに出すタイトルを用意してください。

**決まり**
- 書籍ごとに、同じ出版社の1つ前の本と1つ次の本のタイトルを出す。出版社が登録されていない書籍は、たどる相手がないので出さない
- 出版年の古い順に並べる。同じ年の本は、`id` の小さい順
- 最初の本の「前」と、最後の本の「次」は、空（NULL）にする
- 出版社の名前順、その中は上の順に並べる

**確かめ方**：21行。Prentice Hall の The Clean Coder は、前が空、次が Clean Architecture。The DevOps Handbook 2nd Edition は、前も次も空。同じ2020年の本が4冊ある O'Reilly Media では、Fundamentals of Software Architecture の前が Head First Design Patterns 2nd Edition、次が Learning SQL 3rd Edition。

> **課題2が終わったら**：Day 7 の課題2の「2. 著者フェアの候補と、目立たせる本」は、相関サブクエリの代わりに、今日学んだ `ROW_NUMBER` でも書けます。[Day 7 の解答例](answers/day7#2-著者フェアの候補と目立たせる本)の折りたたみ「別解」で、2つの書き方を見比べてみてください。読むだけでよく、提出は要りません。

### 課題3: 構文の確認（余裕があれば）

業務の依頼ではなく、書き方を確かめるための問題です。

1. **四分位**：全部の書籍の価格の四分位数（25%・50%・75%の位置の価格）を `PERCENTILE_CONT` で求め、書籍を4つに分けて、それぞれの冊数と平均価格を出してください。境目と同じ価格の本は、安い方に入れます。冊数は、安い方から 8・4・4・5 冊です。
2. **累積の合計**：出版社ごとに、出版年の古い順に、その年までの書籍数の合計を出してください。17行で、O'Reilly Media は 2005年が1、2017年が2、2020年が6です。
3. **ウィンドウフレーム**：著者ごとに、本を出版年の古い順（同じ年なら `id` の小さい順）に並べ、「1つ前・その本・1つ次」の3冊の平均価格（小数第2位まで）を出してください。前や次がない本は、ある分だけで平均します。32行で、Martin Fowler は 57.49・56.66・59.99 です。

## 解説と補足

### 集計関数の選択に関するポイント

1. **基本的な集計と高度な集計の使い分け**
   - 単純な合計や平均を求める場合は基本的な集計関数（SUM, AVG, COUNT）を使用
   - データの分布や統計的特性を分析する場合は高度な集計関数（STDDEV, PERCENTILE_CONT）を使用

2. **NULL値の扱い**
   - COUNT(*)はNULL値を含む全ての行をカウントしますが、COUNT(column)はNULL値を除外します
   - 他の集計関数（SUM, AVG, MIN, MAX）もNULL値を無視します
   - NULL値を特別に扱いたい場合は、COALESCE関数を使用して代替値を設定できます

3. **GROUP BY句の列選択**
   - GROUP BY句には、集計しない全ての列を含める必要があります
   - 集計関数を適用した列はGROUP BY句に含めません
   - PostgreSQLでは、GROUP BY句に含まれていない列をSELECT句に含めるとエラーになります

4. **HAVING句とWHERE句の使い分け**
   - WHERE句は集計前の行に対するフィルタリングに使用します
   - HAVING句は集計後の結果に対するフィルタリングに使用します
   - パフォーマンスを考慮すると、可能な限りWHERE句でフィルタリングを行うべきです

### 分析関数の活用ポイント

1. **パーティション分割の考慮**
   - データをどのようにグループ化するかを考慮し、適切なPARTITION BY句を設定します
   - パーティションが大きすぎると計算が遅くなり、小さすぎると意味のある結果が得られない可能性があります

2. **順序付けの重要性**
   - 累積計算や移動平均などの場合、ORDER BY句の順序が結果に大きく影響します
   - 日付や連番などの明確な順序を持つ列を使用することが望ましいです

3. **ウィンドウフレームの選択**
   - デフォルトのフレームは、ORDER BY句がない場合は全パーティション、ある場合は「現在の行までの全ての行」です
   - 移動平均などの計算には、ROWS BETWEEN n PRECEDING AND n FOLLOWINGのようなフレームが適しています
   - 時間ベースの分析には、RANGE BETWEEN INTERVAL ... PRECEDING AND INTERVAL ... FOLLOWINGが便利です

4. **複数の分析関数の組み合わせ**
   - 同じクエリ内で複数の分析関数を使用できます
   - 各関数に異なるパーティションや順序を指定できます
   - 複雑な分析では、共通テーブル式（WITH句）を使用して段階的に計算を行うと理解しやすくなります

### A5M2での実行と分析のポイント

1. **大量データの扱い**
   - 大量のデータに対して集計や分析を行う場合、クエリの実行に時間がかかる可能性があります
   - LIMIT句を使用して、開発中は少量のデータでテストすることが効率的です
   - 本番実行前にEXPLAIN ANALYZEでクエリプランを確認することをお勧めします

2. **結果の検証**
   - 集計結果や分析結果が期待通りかを確認するために、簡単なケースで手計算と比較することが有効です
   - 異常値や外れ値がある場合、集計結果に大きな影響を与える可能性があるため、データの前処理を検討します

3. **パフォーマンスの最適化**
   - 集計や分析に使用する列にインデックスを作成することで、パフォーマンスが向上する場合があります
   - 特に、GROUP BY句やPARTITION BY句、ORDER BY句で使用される列にインデックスを作成すると効果的です
   - 複雑な計算を行う場合は、マテリアライズドビューの使用を検討します

## 今日のまとめ

冒頭の2つの依頼は、どちらも「カテゴリごと」でした。違ったのは、**結果の1行が何を表すか** です。

| 依頼 | 結果の1行 | 使ったもの |
|---|---|---|
| 専用の棚にするカテゴリ | カテゴリ1つ | `GROUP BY`、`HAVING` |
| 見本を置く本 | カテゴリの中の本1冊 | `RANK()` と `PARTITION BY` |
| 商品ページの「前の本・次の本」 | 本1冊 | `LAG()`、`LEAD()` |

課題1の「4. 著者ごとの冊数」で、足した冊数が書籍の数より多くなったのも、1行が何を表すかの話です。著者とつなぐと、共著の本は、著者の人数だけ行が増えます。

集計の依頼を受けたら、先に「結果の1行は、何1つ分か」を決めます。決まれば、まとめるのか、残すのかも決まります。
