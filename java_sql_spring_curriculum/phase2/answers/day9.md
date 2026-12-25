---
layout: default
title: "Day 9: SQLパフォーマンスチューニングの実践 - 解答例"
---
# Day 9: SQLパフォーマンスチューニングの実践 - 解答例

<!-- sql-check: setup ../books-sample.sql -->
<!-- sql-check: setup ../books-bulk.sql -->

この解答例は、Day9の「演習の準備」で [books-sample.sql](../books-sample.sql) と [books-bulk.sql](../books-bulk.sql) を実行し、書籍が約20万冊ある状態で実行しています。

実行計画は、PostgreSQL 18 で実際に取ったものです（課題2の「1. カテゴリごとの書籍数」は手元のパソコン、ほかは GitHub Actions 上で取りました。別の課題どうしで時間は比べられません）。`cost` や `actual time` の数値はパソコンの性能やデータの状態で変わりますが、**どの読み方（Seq Scan / Index Scan など）が選ばれるか** は、同じデータならほぼ同じになります。自分の結果と見比べてください。

> PostgreSQL 18 の `EXPLAIN ANALYZE` は、何もしなくても `Buffers:`（読んだデータの量）や `Index Searches:` の行を表示します。このページでは読みやすくするため、それらの行を省略して載せています。また、`rows=155511.00` のように実際の行数に小数が付くのも PostgreSQL 18 からの表示です。

## 冒頭の相談：答える前に確かめること

同僚への最初の返事の例です。

> 相談ありがとうございます。足すかどうかを決める前に、少し教えてください。誰が、何をするための画面ですか。どんな条件の書籍を、どの順番で、1ページに何件出しますか。一覧が開かれる回数と、書籍が登録・更新される回数は、私が利用記録で調べます。そのあと、今の SQL の実行計画を取って、どこに時間がかかっているかを見てみます。

画面の仕様は、画面を知っている同僚に聞きます。回数は記録で、時間のかかっているところは実行計画で、自分で確かめられます。

## 課題1: 実行計画の分析

### 1. クエリの実行計画の取得と分析

```sql
EXPLAIN ANALYZE
SELECT b.title, p.name AS publisher, STRING_AGG(a.first_name || ' ' || a.last_name, ', ') AS authors
FROM books b
JOIN publishers p ON b.publisher_id = p.id
LEFT JOIN book_authors ba ON b.id = ba.book_id
LEFT JOIN authors a ON ba.author_id = a.id
WHERE b.price > 30
GROUP BY b.id, b.title, p.name
ORDER BY b.title;
```

**実行計画（インデックス作成前）:**

```
 Sort  (cost=73469.81..73988.71 rows=207560 width=60) (actual time=598.834..642.260 rows=155511.00 loops=1)
   Sort Key: b.title
   Sort Method: external merge  Disk: 9688kB
   ->  GroupAggregate  (cost=41626.08..47333.98 rows=207560 width=60) (actual time=265.341..375.097 rows=155511.00 loops=1)
         Group Key: b.id, p.name
         ->  Sort  (cost=41626.08..42144.98 rows=207560 width=44) (actual time=265.331..289.511 rows=207352.00 loops=1)
               Sort Key: b.id, p.name
               Sort Method: external merge  Disk: 11936kB
               ->  Hash Left Join  (cost=7988.43..16907.74 rows=207560 width=44) (actual time=55.464..217.243 rows=207352.00 loops=1)
                     Hash Cond: (ba.author_id = a.id)
                     ->  Hash Join  (cost=7832.36..16206.38 rows=207560 width=32) (actual time=54.239..182.170 rows=207352.00 loops=1)
                           Hash Cond: (b.publisher_id = p.id)
                           ->  Hash Right Join  (cost=7829.11..15635.19 rows=207560 width=23) (actual time=54.192..151.481 rows=207352.00 loops=1)
                                 Hash Cond: (ba.book_id = b.id)
                                 ->  Seq Scan on book_authors ba  (cost=0.00..4108.98 rows=266698 width=8) (actual time=0.010..21.445 rows=266698.00 loops=1)
                                 ->  Hash  (cost=4970.26..4970.26 rows=155668 width=19) (actual time=53.675..53.676 rows=155511.00 loops=1)
                                       Buckets: 131072  Batches: 2  Memory Usage: 4974kB
                                       ->  Seq Scan on books b  (cost=0.00..4970.26 rows=155668 width=19) (actual time=0.008..30.772 rows=155511.00 loops=1)
                                             Filter: (price > '30'::numeric)
                                             Rows Removed by Filter: 44510
                           ->  Hash  (cost=2.00..2.00 rows=100 width=17) (actual time=0.036..0.036 rows=100.00 loops=1)
                                 Buckets: 1024  Batches: 1  Memory Usage: 14kB
                                 ->  Seq Scan on publishers p  (cost=0.00..2.00 rows=100 width=17) (actual time=0.007..0.014 rows=100.00 loops=1)
                     ->  Hash  (cost=93.25..93.25 rows=5025 width=20) (actual time=1.177..1.178 rows=5025.00 loops=1)
                           Buckets: 8192  Batches: 1  Memory Usage: 334kB
                           ->  Seq Scan on authors a  (cost=0.00..93.25 rows=5025 width=20) (actual time=0.005..0.452 rows=5025.00 loops=1)
 Planning Time: 1.166 ms
 Execution Time: 654.304 ms
```

実行計画は、**いちばん内側（字下げが深い行）から外側へ** 読みます。

1. `Seq Scan on books b`：books を最初から最後まで全部読み、`Filter: (price > 30)` で絞り込んでいます。`Rows Removed by Filter` が捨てた行数です。約20万冊のうち、**約15万5千冊（8割近く）が条件に合っています**。
2. `Seq Scan on book_authors` / `publishers` / `authors`：結合する相手のテーブルも全部読んでいます。
3. `Hash Join` / `Hash Right Join`：片方のテーブルからハッシュ表（値から行をすぐ引ける表）を作り、もう片方を1行ずつ照らし合わせて結合しています。たくさんの行どうしを結合するときに選ばれやすい方法です。
4. `Sort`（`Sort Key: b.id, p.name`）→ `GroupAggregate`：書籍ごとに並べてから、`GROUP BY` で1行にまとめています。
5. いちばん外側の `Sort`：最後に `ORDER BY b.title` で並べ替えています。
6. `Sort Method: external merge  Disk: …kB`：並べ替えるデータがメモリ（`work_mem`）に収まらず、一時ファイル（ディスク）を使っています。行数が多いと、こうした余分な作業も増えます。

全体の時間は `Execution Time` で分かります。このクエリは **約15万行を全部まとめて並べ替えて返す** ので、どこか1か所が遅いのではなく、扱う行数そのものが多いことが分かります。

### 2. price のインデックスの作成

まず、すでにあるインデックスを確認します。演習の準備で実行した `books-sample.sql` で、`books(title)` と `books(publisher_id)` にインデックスを作ってあります。主キー（`books.id` など）と `UNIQUE` 制約（`books.isbn`）には、PostgreSQLが自動でインデックスを作ります。中間テーブル `book_authors` の主キーは `(book_id, author_id)` なので、`book_id` で探すときはこの主キーのインデックスが使えます。

```sql
-- 今あるインデックスの一覧
SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;
```

相談された案のとおり、`price` にインデックスを作ってみます。

```sql
CREATE INDEX idx_books_price ON books(price);
```

### 3. インデックス作成後の実行計画の取得と分析

```sql
EXPLAIN ANALYZE
SELECT b.title, p.name AS publisher, STRING_AGG(a.first_name || ' ' || a.last_name, ', ') AS authors
FROM books b
JOIN publishers p ON b.publisher_id = p.id
LEFT JOIN book_authors ba ON b.id = ba.book_id
LEFT JOIN authors a ON ba.author_id = a.id
WHERE b.price > 30
GROUP BY b.id, b.title, p.name
ORDER BY b.title;
```

**実行計画（インデックス作成後）:**

```
 Sort  (cost=73469.81..73988.71 rows=207560 width=60) (actual time=585.422..629.053 rows=155511.00 loops=1)
   Sort Key: b.title
   Sort Method: external merge  Disk: 9688kB
   ->  GroupAggregate  (cost=41626.08..47333.98 rows=207560 width=60) (actual time=250.622..360.389 rows=155511.00 loops=1)
         Group Key: b.id, p.name
         ->  Sort  (cost=41626.08..42144.98 rows=207560 width=44) (actual time=250.610..274.892 rows=207352.00 loops=1)
               Sort Key: b.id, p.name
               Sort Method: external merge  Disk: 11936kB
               ->  Hash Left Join  (cost=7988.43..16907.74 rows=207560 width=44) (actual time=48.917..204.584 rows=207352.00 loops=1)
                     Hash Cond: (ba.author_id = a.id)
                     ->  Hash Join  (cost=7832.36..16206.38 rows=207560 width=32) (actual time=47.900..169.622 rows=207352.00 loops=1)
                           Hash Cond: (b.publisher_id = p.id)
                           ->  Hash Right Join  (cost=7829.11..15635.19 rows=207560 width=23) (actual time=47.864..139.556 rows=207352.00 loops=1)
                                 Hash Cond: (ba.book_id = b.id)
                                 ->  Seq Scan on book_authors ba  (cost=0.00..4108.98 rows=266698 width=8) (actual time=0.010..19.292 rows=266698.00 loops=1)
                                 ->  Hash  (cost=4970.26..4970.26 rows=155668 width=19) (actual time=47.758..47.759 rows=155511.00 loops=1)
                                       Buckets: 131072  Batches: 2  Memory Usage: 4974kB
                                       ->  Seq Scan on books b  (cost=0.00..4970.26 rows=155668 width=19) (actual time=0.005..27.863 rows=155511.00 loops=1)
                                             Filter: (price > '30'::numeric)
                                             Rows Removed by Filter: 44510
                           ->  Hash  (cost=2.00..2.00 rows=100 width=17) (actual time=0.028..0.029 rows=100.00 loops=1)
                                 Buckets: 1024  Batches: 1  Memory Usage: 14kB
                                 ->  Seq Scan on publishers p  (cost=0.00..2.00 rows=100 width=17) (actual time=0.007..0.015 rows=100.00 loops=1)
                     ->  Hash  (cost=93.25..93.25 rows=5025 width=20) (actual time=1.009..1.010 rows=5025.00 loops=1)
                           Buckets: 8192  Batches: 1  Memory Usage: 334kB
                           ->  Seq Scan on authors a  (cost=0.00..93.25 rows=5025 width=20) (actual time=0.005..0.435 rows=5025.00 loops=1)
 Planning Time: 0.644 ms
 Execution Time: 640.733 ms
```

**`Seq Scan on books` のままで、インデックスは使われていません。** これは失敗ではなく、PostgreSQLが正しく判断した結果です。

- インデックスは「本の索引」と同じで、**少しの行を探す** ときに速くなります。索引で場所を調べてから、そのページを1つずつ開きに行くからです。
- 全体の8割の行が条件に合うなら、索引を引いて1行ずつ取りに行くより、テーブルを頭から全部読む方が速くなります。
- PostgreSQLは統計情報（どの値が何行くらいあるか）から「何行が条件に合いそうか」を見積もり、速い方を選びます。

同じインデックスでも、条件に合う行が少なければ使われます。価格が 99 ドルより高い本（全体の1%くらい）を探すと、次のようになります。

```sql
EXPLAIN ANALYZE
SELECT id, title, price FROM books WHERE price > 99;
```

```
 Bitmap Heap Scan on books  (cost=40.90..2554.19 rows=2127 width=21) (actual time=0.316..1.179 rows=2198.00 loops=1)
   Recheck Cond: (price > '99'::numeric)
   Heap Blocks: exact=836
   ->  Bitmap Index Scan on idx_books_price  (cost=0.00..40.37 rows=2127 width=0) (actual time=0.219..0.219 rows=2198.00 loops=1)
         Index Cond: (price > '99'::numeric)
 Planning Time: 0.176 ms
 Execution Time: 1.269 ms
```

`Bitmap Index Scan on idx_books_price` で条件に合う行の場所を集め、`Bitmap Heap Scan` でその行だけを読んでいます。

**同僚への返事の例**

> `price` のインデックスは、この一覧のためには足さない方がよいと思います。試しに練習用のデータベースで作ってみましたが、実行計画は `Seq Scan on books` のままで、使われませんでした。`price > 30` に合う本が、約20万冊のうち約15万5千冊（8割近く）もあるからです。`price > 99` のように少しの本だけを探す画面があるなら、そのときは役に立ちます。

インデックスを作ったら、**必ず実行計画で使われているかを確かめる** ことが大切です。使われないインデックスは、追加・更新のたびに更新の手間がかかるだけなので、消すことも検討します（この教材では、`idx_books_price` を課題2の「3. 価格の高い書籍と、出版社の平均・最高価格」で使うので、残しておきます）。

## 課題2: クエリの最適化

### 1. カテゴリごとの書籍数

#### 手順1：結果を直す

確かめるためのデータを足します。

```sql
-- 本をまだ登録していないカテゴリ
INSERT INTO categories (name) VALUES ('Cloud');

-- 2020年より前の書籍しかないカテゴリ
INSERT INTO categories (name) VALUES ('COBOL');

INSERT INTO books (title, isbn, publication_year, price, publisher_id)
VALUES ('COBOL Basics', '9799999999997', 1995, 50.00, 1);

INSERT INTO book_categories (book_id, category_id)
SELECT b.id, c.id
FROM books b CROSS JOIN categories c
WHERE b.isbn = '9799999999997' AND c.name = 'COBOL';

-- 出版年が登録されていない書籍（カテゴリは Security）
INSERT INTO books (title, isbn, publication_year, price, publisher_id)
VALUES ('Year Unknown Book', '9799999999998', NULL, 50.00, 1);

INSERT INTO book_categories (book_id, category_id)
SELECT b.id, c.id
FROM books b CROSS JOIN categories c
WHERE b.isbn = '9799999999998' AND c.name = 'Security';
```

**元のクエリ:**

```sql
SELECT c.name AS category, COUNT(*) AS book_count
FROM categories c
LEFT JOIN book_categories bc ON c.id = bc.category_id
LEFT JOIN books b ON bc.book_id = b.id
WHERE b.publication_year >= 2020 OR b.publication_year IS NULL
GROUP BY c.id, c.name
HAVING COUNT(*) > 0
ORDER BY book_count DESC;
```

```
       category       | book_count
----------------------+------------
 Software Engineering |       5557
 Programming          |       5557
 Web Development      |       5556
 Database             |       5556
 Security             |       5556
 DevOps               |       5556
 Cloud                |          1
```

正しい結果と違うのは、次の3か所です。

- **`Cloud` が 0 ではなく 1**：本のないカテゴリも、`LEFT JOIN` すると、書籍の列がすべて NULL の行が1行できます。その行は `OR b.publication_year IS NULL` に合うので残り、`COUNT(*)` は行の数を数えるので 1 になります。
- **`COBOL` が 0 ではなく、一覧から消えている**：1995年の書籍がつながった行は、`publication_year >= 2020` にも `IS NULL` にも合わないので、`WHERE` で消えます。カテゴリの行が1つも残らないので、一覧に出ません。
- **`Security` が 5555 ではなく 5556**：出版年が登録されていない書籍も `b.publication_year IS NULL` に合うので、2020年以降の書籍と一緒に数えられています。

`b.publication_year IS NULL` という条件では、「本がつながらなかった行」と「出版年のない書籍」を区別できません。また、`HAVING COUNT(*) > 0` は、`COUNT(*)` が 0 になるグループがないので、意味がありません。

**結果を直したクエリ:**

```sql
SELECT c.name AS category, COUNT(b.id) AS book_count
FROM categories c
LEFT JOIN book_categories bc ON c.id = bc.category_id
LEFT JOIN books b ON bc.book_id = b.id AND b.publication_year >= 2020
GROUP BY c.id, c.name
ORDER BY book_count DESC;
```

```
       category       | book_count
----------------------+------------
 Software Engineering |       5557
 Programming          |       5557
 Web Development      |       5556
 Database             |       5556
 DevOps               |       5556
 Security             |       5555
 COBOL                |          0
 Cloud                |          0
```

1. 出版年の条件を、`WHERE` から `LEFT JOIN` の `ON` に移しました。`ON` の条件に合わない書籍は「つながらなかった」ことになるだけで、カテゴリの行は消えません。
2. `COUNT(*)` を `COUNT(b.id)` に変えました。`COUNT(列)` は NULL を数えないので、書籍がつながらなかった行は 0 になります。

同じ冊数のカテゴリの順番は、実行するたびに変わることがあります。

確かめたら、足したデータを消します。

```sql
DELETE FROM book_categories
WHERE book_id IN (SELECT id FROM books WHERE isbn IN ('9799999999997', '9799999999998'));
DELETE FROM books WHERE isbn IN ('9799999999997', '9799999999998');
DELETE FROM categories WHERE name IN ('Cloud', 'COBOL');
```

#### 手順2：速くする

**速くする前（手順1で直したクエリ）の実行計画:**

```sql
EXPLAIN ANALYZE
SELECT c.name AS category, COUNT(b.id) AS book_count
FROM categories c
LEFT JOIN book_categories bc ON c.id = bc.category_id
LEFT JOIN books b ON bc.book_id = b.id AND b.publication_year >= 2020
GROUP BY c.id, c.name
ORDER BY book_count DESC;
```

```
 Sort  (cost=10891.91..10891.93 rows=6 width=24) (actual time=47.268..47.271 rows=6.00 loops=1)
   Sort Key: (count(b.id)) DESC
   Sort Method: quicksort  Memory: 25kB
   ->  HashAggregate  (cost=10891.78..10891.84 rows=6 width=24) (actual time=47.258..47.261 rows=6.00 loops=1)
         Group Key: c.id
         Batches: 1  Memory Usage: 32kB
         ->  Hash Left Join  (cost=5388.27..9891.63 rows=200030 width=20) (actual time=8.117..37.992 rows=200030.00 loops=1)
               Hash Cond: (bc.book_id = b.id)
               ->  Hash Right Join  (cost=1.14..3979.40 rows=200030 width=20) (actual time=0.011..17.249 rows=200030.00 loops=1)
                     Hash Cond: (bc.category_id = c.id)
                     ->  Seq Scan on book_categories bc  (cost=0.00..3082.30 rows=200030 width=8) (actual time=0.002..5.007 rows=200030.00 loops=1)
                     ->  Hash  (cost=1.06..1.06 rows=6 width=16) (actual time=0.004..0.005 rows=6.00 loops=1)
                           Buckets: 1024  Batches: 1  Memory Usage: 9kB
                           ->  Seq Scan on categories c  (cost=0.00..1.06 rows=6 width=16) (actual time=0.002..0.003 rows=6.00 loops=1)
               ->  Hash  (cost=4970.26..4970.26 rows=33350 width=4) (actual time=7.999..7.999 rows=33336.00 loops=1)
                     Buckets: 65536  Batches: 1  Memory Usage: 1684kB
                     ->  Seq Scan on books b  (cost=0.00..4970.26 rows=33350 width=4) (actual time=0.002..6.078 rows=33336.00 loops=1)
                           Filter: (publication_year >= 2020)
                           Rows Removed by Filter: 166685
 Planning Time: 0.287 ms
 Execution Time: 47.354 ms
```

`Hash Left Join` の `rows=200030.00` に注目してください。数えるのは約3万3千冊なのに、カテゴリと書籍の組を約20万行すべて残したまま、集計（`HashAggregate`）まで運んでいます。

**速くしたクエリ:**

```sql
-- 出版年で絞り込むためのインデックス
CREATE INDEX idx_books_publication_year ON books(publication_year);
```

```sql
EXPLAIN ANALYZE
SELECT c.name AS category, COUNT(rb.book_id) AS book_count
FROM categories c
LEFT JOIN (
    -- 先に「2020年以降の書籍とカテゴリの組」だけに絞る
    SELECT bc.category_id, bc.book_id
    FROM books b
    JOIN book_categories bc ON bc.book_id = b.id
    WHERE b.publication_year >= 2020
) rb ON rb.category_id = c.id
GROUP BY c.id, c.name
ORDER BY book_count DESC;
```

```
 Sort  (cost=7607.32..7607.34 rows=6 width=24) (actual time=23.917..23.919 rows=6.00 loops=1)
   Sort Key: (count(bc.book_id)) DESC
   Sort Method: quicksort  Memory: 25kB
   ->  HashAggregate  (cost=7607.19..7607.25 rows=6 width=24) (actual time=23.907..23.909 rows=6.00 loops=1)
         Group Key: c.id
         Batches: 1  Memory Usage: 32kB
         ->  Hash Right Join  (cost=3683.64..7440.43 rows=33352 width=20) (actual time=5.813..22.199 rows=33337.00 loops=1)
               Hash Cond: (bc.category_id = c.id)
               ->  Hash Join  (cost=3682.51..7289.90 rows=33352 width=8) (actual time=5.803..20.220 rows=33337.00 loops=1)
                     Hash Cond: (bc.book_id = b.id)
                     ->  Seq Scan on book_categories bc  (cost=0.00..3082.30 rows=200030 width=8) (actual time=0.003..5.092 rows=200030.00 loops=1)
                     ->  Hash  (cost=3265.63..3265.63 rows=33350 width=4) (actual time=5.679..5.680 rows=33336.00 loops=1)
                           Buckets: 65536  Batches: 1  Memory Usage: 1684kB
                           ->  Bitmap Heap Scan on books b  (cost=378.76..3265.63 rows=33350 width=4) (actual time=0.651..4.024 rows=33336.00 loops=1)
                                 Recheck Cond: (publication_year >= 2020)
                                 Heap Blocks: exact=2470
                                 ->  Bitmap Index Scan on idx_books_publication_year  (cost=0.00..370.42 rows=33350 width=0) (actual time=0.502..0.502 rows=33336.00 loops=1)
                                       Index Cond: (publication_year >= 2020)
               ->  Hash  (cost=1.06..1.06 rows=6 width=16) (actual time=0.005..0.005 rows=6.00 loops=1)
                     Buckets: 1024  Batches: 1  Memory Usage: 9kB
                     ->  Seq Scan on categories c  (cost=0.00..1.06 rows=6 width=16) (actual time=0.003..0.003 rows=6.00 loops=1)
 Planning Time: 0.327 ms
 Execution Time: 24.004 ms
```

**最適化の説明:**

1. **集計する行数を減らした**：先に2020年以降の書籍とカテゴリの組だけに絞ってから、カテゴリに `LEFT JOIN` しています。結合した後の行数が、約20万行（`rows=200030.00`）から約3万3千行（`rows=33337.00`）に減りました。
2. **インデックス**：`idx_books_publication_year` を `Bitmap Index Scan` で使い、2020年以降の書籍だけを読んでいます。全体の約6分の1なので、インデックスを使う方が速いと判断されています。
3. **効いたのは書き換えの方**：手元で、2つを別々に試した時間は次のとおりです。書き換えでは時間が半分近くになりましたが、インデックスだけでは、ほとんど変わりませんでした。時間がかかっていたのは、`books` を読むところよりも、その後の結合と集計だったからです。

   | クエリ | インデックスなし | インデックスあり |
   |---|---|---|
   | 手順1で直したクエリ | 約47ミリ秒 | 約45ミリ秒 |
   | 絞ってから結合するクエリ | 約26ミリ秒 | 約24ミリ秒 |

4. **結果は同じ**：書籍がないカテゴリは `rb` が NULL になり、`COUNT(rb.book_id)` で 0 になります。手順1のデータをもう一度足して実行すると、`Cloud` と `COBOL` は 0、`Security` は 5555 のままです。

### 2. 姓が S で始まる著者の一覧

**元のクエリ（実行計画）:**

```sql
EXPLAIN ANALYZE
SELECT a.first_name || ' ' || a.last_name AS author_name,
       COUNT(DISTINCT b.id) AS book_count,
       AVG(b.price) AS avg_price,
       STRING_AGG(b.title, ', ' ORDER BY b.publication_year) AS book_titles
FROM authors a
LEFT JOIN book_authors ba ON a.id = ba.author_id
LEFT JOIN books b ON ba.book_id = b.id
WHERE UPPER(a.last_name) LIKE 'S%'
GROUP BY a.id, a.first_name, a.last_name
ORDER BY book_count DESC;
```

```
 Sort  (cost=5655.53..5655.59 rows=25 width=124) (actual time=70.096..70.110 rows=252.00 loops=1)
   Sort Key: (count(DISTINCT b.id)) DESC
   Sort Method: quicksort  Memory: 209kB
   ->  GroupAggregate  (cost=5637.86..5654.95 rows=25 width=124) (actual time=64.720..70.033 rows=252.00 loops=1)
         Group Key: a.id
         ->  Sort  (cost=5637.86..5641.18 rows=1327 width=45) (actual time=64.700..65.283 rows=13335.00 loops=1)
               Sort Key: a.id, b.id
               Sort Method: quicksort  Memory: 1302kB
               ->  Nested Loop Left Join  (cost=119.11..5569.03 rows=1327 width=45) (actual time=2.443..58.588 rows=13335.00 loops=1)
                     ->  Hash Right Join  (cost=118.69..4928.34 rows=1327 width=24) (actual time=2.434..35.226 rows=13335.00 loops=1)
                           Hash Cond: (ba.author_id = a.id)
                           ->  Seq Scan on book_authors ba  (cost=0.00..4108.98 rows=266698 width=8) (actual time=0.006..13.695 rows=266698.00 loops=1)
                           ->  Hash  (cost=118.38..118.38 rows=25 width=20) (actual time=2.424..2.425 rows=252.00 loops=1)
                                 Buckets: 1024  Batches: 1  Memory Usage: 22kB
                                 ->  Seq Scan on authors a  (cost=0.00..118.38 rows=25 width=20) (actual time=0.096..2.364 rows=252.00 loops=1)
                                       Filter: (upper((last_name)::text) ~~ 'S%'::text)
                                       Rows Removed by Filter: 4773
                     ->  Index Scan using books_pkey on books b  (cost=0.42..0.48 rows=1 width=25) (actual time=0.001..0.001 rows=1.00 loops=13335)
                           Index Cond: (id = ba.book_id)
 Planning Time: 0.481 ms
 Execution Time: 70.175 ms
```

遅い原因は2つあります。

1. `Seq Scan on authors` の `Filter: (upper(...) ~~ 'S%')`：列に `UPPER()` をかけているので、`last_name` の普通のインデックスは使えません。
2. `Seq Scan on book_authors`：条件に合う著者は約250人だけなのに、中間テーブル約27万行を全部読んでいます。`book_authors` の主キーは `(book_id, author_id)` の順なので、**`author_id` だけで探すときには使えません**（電話帳が「名字→名前」の順に並んでいると、名前だけでは探せないのと同じです）。

**最適化（インデックスの作成）:**

```sql
-- UPPER(last_name) の値で作る「式インデックス」。
-- text_pattern_ops を付けると、LIKE 'S%' のような前方一致に使えるインデックスになる
CREATE INDEX idx_authors_upper_last_name ON authors (UPPER(last_name) text_pattern_ops);

-- 著者から書籍を探すためのインデックス（主キーの2番目の列なので、別に作る）
CREATE INDEX idx_book_authors_author_id ON book_authors(author_id);
```

クエリはそのままで、もう一度実行計画を取ります。

```sql
EXPLAIN ANALYZE
SELECT a.first_name || ' ' || a.last_name AS author_name,
       COUNT(DISTINCT b.id) AS book_count,
       AVG(b.price) AS avg_price,
       STRING_AGG(b.title, ', ' ORDER BY b.publication_year) AS book_titles
FROM authors a
LEFT JOIN book_authors ba ON a.id = ba.author_id
LEFT JOIN books b ON ba.book_id = b.id
WHERE UPPER(a.last_name) LIKE 'S%'
GROUP BY a.id, a.first_name, a.last_name
ORDER BY book_count DESC;
```

```
 Sort  (cost=4169.23..4169.29 rows=25 width=124) (actual time=48.527..48.540 rows=252.00 loops=1)
   Sort Key: (count(DISTINCT b.id)) DESC
   Sort Method: quicksort  Memory: 209kB
   ->  GroupAggregate  (cost=4151.56..4168.64 rows=25 width=124) (actual time=43.226..48.465 rows=252.00 loops=1)
         Group Key: a.id
         ->  Sort  (cost=4151.56..4154.87 rows=1327 width=45) (actual time=43.209..43.738 rows=13335.00 loops=1)
               Sort Key: a.id, b.id
               Sort Method: quicksort  Memory: 1302kB
               ->  Nested Loop Left Join  (cost=9.51..4082.73 rows=1327 width=45) (actual time=0.054..37.003 rows=13335.00 loops=1)
                     ->  Bitmap Heap Scan on authors a  (cost=4.54..43.99 rows=25 width=20) (actual time=0.044..0.250 rows=252.00 loops=1)
                           Filter: (upper((last_name)::text) ~~ 'S%'::text)
                           Heap Blocks: exact=43
                           ->  Bitmap Index Scan on idx_authors_upper_last_name  (cost=0.00..4.53 rows=25 width=0) (actual time=0.026..0.026 rows=252.00 loops=1)
                                 Index Cond: ((upper((last_name)::text) ~>=~ 'S'::text) AND (upper((last_name)::text) ~<~ 'T'::text))
                     ->  Nested Loop Left Join  (cost=4.97..161.02 rows=53 width=29) (actual time=0.017..0.140 rows=52.91 loops=252)
                           ->  Bitmap Heap Scan on book_authors ba  (cost=4.55..135.43 rows=53 width=8) (actual time=0.014..0.043 rows=52.91 loops=252)
                                 Recheck Cond: (a.id = author_id)
                                 Heap Blocks: exact=13334
                                 ->  Bitmap Index Scan on idx_book_authors_author_id  (cost=0.00..4.54 rows=53 width=0) (actual time=0.009..0.009 rows=52.91 loops=252)
                                       Index Cond: (author_id = a.id)
                           ->  Index Scan using books_pkey on books b  (cost=0.42..0.48 rows=1 width=25) (actual time=0.001..0.001 rows=1.00 loops=13334)
                                 Index Cond: (id = ba.book_id)
 Planning Time: 0.588 ms
 Execution Time: 48.601 ms
```

**最適化の説明:**

1. `Bitmap Index Scan on idx_authors_upper_last_name`：式インデックスで、姓が S で始まる著者だけを探しています。
2. `Bitmap Index Scan on idx_book_authors_author_id`（`loops=252`）：見つかった著者252人それぞれについて、その著者の書籍だけを中間テーブルから引いています。27万行を全部読む必要がなくなりました。
3. **残っている時間**：それでも約1万3千冊分の書籍を `books_pkey` で1冊ずつ引いているので（`loops=13334`）、時間は半分程度にしかなっていません。結果に必要な行なので、ここはこれ以上減らせません。インデックスで速くなるのは「読まなくてよい行を読まずに済む」部分だけ、ということも覚えておきましょう。
4. **見積もりのずれ**：`Bitmap Index Scan on idx_authors_upper_last_name` の見積もりは `rows=25` ですが、実際は `252.00` 行です。式インデックスを作った直後は、式の値（`UPPER(last_name)`）の統計情報がまだないためです。`ANALYZE authors;` を実行すると、見積もりが実際に近づきます。
5. **`text_pattern_ops` を付ける理由**：データベースの照合順序（文字の並べ方のルール）が `C` 以外（日本語の Windows など）だと、普通のインデックスは `LIKE 'S%'` に使えません。`text_pattern_ops` を付けると、照合順序に関係なく前方一致に使えます。なお、`LIKE '%S'`（後方一致）や `LIKE '%S%'`（部分一致）には、このインデックスは使えません（部分一致には、PostgreSQL の拡張機能 `pg_trgm` を入れて作る GIN インデックスを使います）。
6. **元のクエリの `LEFT JOIN` について**：書籍がまだない著者も0冊として出す決まりなので、`LEFT JOIN` のままにします。`JOIN` に変えると、書籍のない著者1人が消えて251行になります。「結果が変わる」書き換えを、速さのためだけにしてはいけません。
7. **結果は同じ**：クエリは変えずにインデックスを足しただけなので、結果は変わりません。問題ページの「結果が同じことの確かめ方」で比べると、0行が返ります。

### 3. 価格の高い書籍と、出版社の平均・最高価格

**元のクエリ（実行計画）:**

<!-- sql-check: skip -->
```sql
EXPLAIN ANALYZE
SELECT b1.title, b1.price,
       (SELECT AVG(b2.price) FROM books b2 WHERE b2.publisher_id = b1.publisher_id) AS publisher_avg_price,
       (SELECT MAX(b3.price) FROM books b3 WHERE b3.publisher_id = b1.publisher_id) AS publisher_max_price
FROM books b1
WHERE b1.price > (SELECT AVG(price) * 1.5 FROM books)
ORDER BY b1.price DESC;
```

> **注意**：このクエリは数十秒〜数分かかります。試すときは、実行中に止めたくなったら A5M2 の「中断」ボタン（pgAdmin では「Cancel」）を押してください。`EXPLAIN`（`ANALYZE` なし）なら、実行せずに計画だけを一瞬で表示できます。

```
 Index Scan Backward using idx_books_price on books b1  (cost=4970.70..167942123.36 rows=66674 width=81) (actual time=264.074..57407.585 rows=38922.00 loops=1)
   Index Cond: (price > (InitPlan 4).col1)
   InitPlan 4
     ->  Aggregate  (cost=4970.26..4970.28 rows=1 width=32) (actual time=29.582..29.583 rows=1.00 loops=1)
           ->  Seq Scan on books  (cost=0.00..4470.21 rows=200021 width=6) (actual time=0.017..11.138 rows=200021.00 loops=1)
   SubPlan 1
     ->  Aggregate  (cost=2510.12..2510.13 rows=1 width=32) (actual time=1.182..1.182 rows=1.00 loops=38922)
           ->  Bitmap Heap Scan on books b2  (cost=27.80..2505.12 rows=2000 width=6) (actual time=0.344..0.994 rows=2000.21 loops=38922)
                 Recheck Cond: (publisher_id = b1.publisher_id)
                 Heap Blocks: exact=77844379
                 ->  Bitmap Index Scan on idx_books_publisher_id  (cost=0.00..27.30 rows=2000 width=0) (actual time=0.133..0.133 rows=2000.21 loops=38922)
                       Index Cond: (publisher_id = b1.publisher_id)
   SubPlan 3
     ->  Result  (cost=8.46..8.47 rows=1 width=32) (actual time=0.284..0.284 rows=1.00 loops=38922)
           InitPlan 2
             ->  Limit  (cost=0.42..8.46 rows=1 width=6) (actual time=0.284..0.284 rows=1.00 loops=38922)
                   ->  Index Scan Backward using idx_books_price on books b3  (cost=0.42..16088.71 rows=2000 width=6) (actual time=0.283..0.283 rows=1.00 loops=38922)
                         Index Cond: (price IS NOT NULL)
                         Filter: (publisher_id = b1.publisher_id)
                         Rows Removed by Filter: 1083
 Planning Time: 0.254 ms
 JIT:
   Functions: 22
   Options: Inlining true, Optimization true, Expressions true, Deforming true
   Timing: Generation 0.615 ms (Deform 0.299 ms), Inlining 53.795 ms, Optimization 107.500 ms, Emission 71.280 ms, Total 233.191 ms
 Execution Time: 57428.442 ms
```

`SubPlan 1`（平均）と `SubPlan 3`（最大）が、SELECT句の2つの相関サブクエリです。`loops=38922` に注目してください。条件に合う書籍は約3万9千冊あり、**その1冊ごとに**「同じ出版社の書籍（約2千冊）の平均」と「最大」を計算し直しています。出版社は100社しかないのに、同じ計算を何万回も繰り返しているのが遅い原因です（`Execution Time` は約57秒）。

> `MAX` の方は、PostgreSQL が「価格のインデックスを大きい順に読み、最初に見つかった同じ出版社の本が最大」という工夫をしています（`Index Scan Backward` と `Limit`）。それでも3万9千回くり返すので遅くなります。`JIT:` の行は、時間のかかるクエリを速くするために PostgreSQL が実行時にプログラムを作った、という情報です。

**最適化したクエリ:**

```sql
EXPLAIN ANALYZE
WITH publisher_stats AS (
    -- 出版社ごとの平均と最大を、1回だけまとめて計算する（100行になる）
    SELECT publisher_id,
           AVG(price) AS avg_price,
           MAX(price) AS max_price
    FROM books
    GROUP BY publisher_id
)
SELECT b.title, b.price,
       ps.avg_price AS publisher_avg_price,
       ps.max_price AS publisher_max_price
FROM books b
-- LEFT JOIN にする：出版社が登録されていない（publisher_id が NULL の）書籍も、元のクエリと同じく結果に残す
LEFT JOIN publisher_stats ps ON b.publisher_id = ps.publisher_id
WHERE b.price > (SELECT AVG(price) * 1.5 FROM books)
ORDER BY b.price DESC;
```

```
 Sort  (cost=23805.68..23972.36 rows=66674 width=81) (actual time=85.110..87.278 rows=38922.00 loops=1)
   Sort Key: b.price DESC
   Sort Method: quicksort  Memory: 3286kB
   InitPlan 1
     ->  Aggregate  (cost=4970.26..4970.28 rows=1 width=32) (actual time=31.141..31.142 rows=1.00 loops=1)
           ->  Seq Scan on books books_1  (cost=0.00..4470.21 rows=200021 width=6) (actual time=0.025..12.388 rows=200021.00 loops=1)
   ->  Hash Left Join  (cost=6815.34..10301.20 rows=66674 width=81) (actual time=63.986..74.198 rows=38922.00 loops=1)
         Hash Cond: (b.publisher_id = ps.publisher_id)
         ->  Bitmap Heap Scan on books b  (cost=1257.14..4560.57 rows=66674 width=21) (actual time=33.330..36.957 rows=38922.00 loops=1)
               Recheck Cond: (price > (InitPlan 1).col1)
               Heap Blocks: exact=1300
               ->  Bitmap Index Scan on idx_books_price  (cost=0.00..1240.48 rows=66674 width=0) (actual time=33.192..33.192 rows=38922.00 loops=1)
                     Index Cond: (price > (InitPlan 1).col1)
         ->  Hash  (cost=5556.94..5556.94 rows=100 width=68) (actual time=30.651..30.749 rows=100.00 loops=1)
               Buckets: 1024  Batches: 1  Memory Usage: 14kB
               ->  Subquery Scan on ps  (cost=5533.62..5556.94 rows=100 width=68) (actual time=30.475..30.731 rows=100.00 loops=1)
                     ->  Finalize GroupAggregate  (cost=5533.62..5555.94 rows=100 width=68) (actual time=30.474..30.718 rows=100.00 loops=1)
                           Group Key: books.publisher_id
                           ->  Gather Merge  (cost=5533.62..5552.99 rows=170 width=68) (actual time=30.466..30.594 rows=200.00 loops=1)
                                 Workers Planned: 1
                                 Workers Launched: 1
                                 ->  Sort  (cost=4533.61..4533.86 rows=100 width=68) (actual time=28.397..28.403 rows=100.00 loops=2)
                                       Sort Key: books.publisher_id
                                       Sort Method: quicksort  Memory: 34kB
                                       Worker 0:  Sort Method: quicksort  Memory: 34kB
                                       ->  Partial HashAggregate  (cost=4529.04..4530.29 rows=100 width=68) (actual time=28.344..28.366 rows=100.00 loops=2)
                                             Group Key: books.publisher_id
                                             Batches: 1  Memory Usage: 88kB
                                             Worker 0:  Batches: 1  Memory Usage: 88kB
                                             ->  Parallel Seq Scan on books  (cost=0.00..3646.59 rows=117659 width=10) (actual time=0.007..7.642 rows=100010.50 loops=2)
 Planning Time: 0.550 ms
 Execution Time: 88.816 ms
```

**最適化の説明:**

1. **相関サブクエリをやめた**：出版社ごとの平均・最大は、`GROUP BY publisher_id` で1回だけ計算すれば済みます（100社分＝100行）。それを書籍に結合するので、同じ計算の繰り返しがなくなりました。
2. **結果を変えない**：`books.publisher_id` は NULL を許しています。元のクエリでは、出版社が登録されていない書籍も条件に合えば結果に出て、出版社の平均・最大は NULL になります。`JOIN`（内部結合）にすると、結合相手のないその書籍が結果から消えてしまうので、`LEFT JOIN` にしています。**速くする書き換えでは、元のクエリと同じ結果になるかを必ず確かめましょう**（下の確認用SQLを参照）。
3. **効果**：`Execution Time` が約57秒から約0.09秒になりました。インデックスを足すより、**書き方を変えて計算の回数を減らす** 方が効くことがある例です。
4. **インデックス**：課題1で作った `idx_books_price` が、ここでは `Bitmap Index Scan` で使われています。条件に合うのが全体の約2割と少なめなので、インデックスを使う方が速いと判断されました（データの状態によっては Seq Scan になることもあります）。

**結果が同じになるかの確認**

出版社が登録されていない高い本を1冊足し、元のクエリと書き換えたクエリの結果を比べます。`EXCEPT ALL` は「左の結果にあって右の結果にない行」を返します。**両方向**（元にあって書き換え後にない行・書き換え後にあって元にない行）を調べ、どちらも0行なら同じ結果です。片方向だけだと、書き換え後に余計な行が増えたことに気付けません。`EXCEPT` ではなく `EXCEPT ALL` にしているのは、同じ行が何回出てくるか（重複の数）まで比べるためです。

問題ページのように、結果をテーブルに保存して全部の行を比べても、0行になります。ここでは、短い時間で終わるように、比べる範囲を価格の高い本に絞り、保存せずに1つのSQLで比べています。

```sql
-- 出版社なしの本を1冊足す（price は条件に合う高さにする）
INSERT INTO books (title, isbn, publication_year, price, publisher_id)
VALUES ('Publisher Unknown Book', '9799999999999', 2024, 99.90, NULL);

WITH original AS (
    -- 元のクエリ（相関サブクエリ）
    SELECT b1.title, b1.price,
           (SELECT AVG(b2.price) FROM books b2 WHERE b2.publisher_id = b1.publisher_id) AS publisher_avg_price,
           (SELECT MAX(b3.price) FROM books b3 WHERE b3.publisher_id = b1.publisher_id) AS publisher_max_price
    FROM books b1
    WHERE b1.price > (SELECT AVG(price) * 1.5 FROM books) AND b1.price >= 99.5
),
rewritten AS (
    -- 書き換えたクエリ
    SELECT b.title, b.price, ps.avg_price, ps.max_price
    FROM books b
    LEFT JOIN (
        SELECT publisher_id, AVG(price) AS avg_price, MAX(price) AS max_price
        FROM books
        GROUP BY publisher_id
    ) ps ON b.publisher_id = ps.publisher_id
    WHERE b.price > (SELECT AVG(price) * 1.5 FROM books) AND b.price >= 99.5
)
-- どちらの方向も0行なら、2つのクエリの結果は同じ（0行が返ればOK）
SELECT 'only_in_original' AS diff, * FROM (SELECT * FROM original EXCEPT ALL SELECT * FROM rewritten) AS o
UNION ALL
SELECT 'only_in_rewritten' AS diff, * FROM (SELECT * FROM rewritten EXCEPT ALL SELECT * FROM original) AS r;

-- 確認が終わったら、足した本を消しておく
DELETE FROM books WHERE isbn = '9799999999999';
```

試しに `LEFT JOIN` を `JOIN` に変えて実行すると、`only_in_original` として `Publisher Unknown Book` の行が1行返ってきます（元のクエリにはあるのに、書き換えたクエリにはない）。

## 課題3: 一覧の改善を同僚に提案する

提案なので、書き方も、最初に試す改善も、1つではありません。**実行計画の事実と、画面の使われ方を結び付けて、理由と負担を説明できること** が大切です。

### 提案の例

> 一覧の件、続きを調べました。先に1ページ分の20冊を決めて、その20冊にだけ出版社と著者を結合するように、SQL を書き換えるところから試しませんか。
>
> 今の SQL の実行計画を見ると、`books` から155,511行を取り出し、著者まで結合した207,352行を並べ替えて集約し、最後に155,511行をタイトル順に並べ替えていました。並べ替えは2回ともメモリに収まらず、ディスクを使っています。練習用のデータベースで測ると、全体で約0.6秒でした。
>
> 画面に出すのは20件なのに、開くたびに約15万5千冊分の結合と並べ替えをして、全件を返しているのが問題だと考えています。検索は1日1万回あるので、この処理が毎回繰り返されています。
>
> 先に20冊に絞れば、結合や集約をする行が大きく減るので、速くなる見込みです。ただ、まだ測っていません。負担は、SQL と、結果から20件を取り出している画面のプログラムを直して、確かめる手間です。手間は主に最初の1回なので、毎日1万回の検索が軽くなるなら、見合うと思います。
>
> 相談してもらった `price` のインデックスは、今は見送りませんか。作っても、この一覧では使われませんでした。更新は1日100件なので負担は小さそうですが、効果がないなら、足す理由がありません。少しの書籍だけを価格で探す検索が増えたら、また考えましょう。
>
> 書き換えたら、まず結果を確かめます。今の SQL の結果から取り出した1ページ目の20件と、書名・出版社名・著者名、並び順が同じかを比べます。2ページ目以降も、抜けや重複がないかを見ます。同じタイトルの書籍の順番が入れ替わらないように、タイトルの次は `id` の順と決めて、両方をそろえてから比べるつもりです。そのあと、同じデータで書き換える前と後の `EXPLAIN ANALYZE` を取り、扱う行数と `Execution Time` を比べます。

- **実測と見込みを分ける**：約0.6秒は、約15万5千冊を全部返すときに測った値です。20冊だけを返す時間は、必須の範囲では測っていないので、「速くなる見込み」と書いています。
- **結果の正しさは、絞る条件でも変わる**：今の SQL は `publishers` と `JOIN` しているので、出版社が登録されていない書籍は一覧に出ません。そのような書籍があるなら、20冊を決める段階でも除かないと、1ページの件数が足りなくなります（今の練習用のデータにはありません）。
- **見送るのは、この一覧のために使うこと**：`idx_books_price` は、課題2の「3. 価格の高い書籍と、出版社の平均・最高価格」のクエリでは使われていました。ほかの検索で使っているインデックスを消してよい、という意味ではありません。

### 任意. 提案した書き換えを試す

課題3の「余裕があれば」で、上の提案を試した例です。先に「表示する20冊」をタイトル順に決めてから、著者などを結合します。1ページ目だけを取り出しています。

```sql
EXPLAIN ANALYZE
WITH page AS (
    -- タイトル順の最初の20冊だけを先に決める
    SELECT id, title, publisher_id
    FROM books
    WHERE price > 30
    ORDER BY title
    LIMIT 20
)
SELECT pg.title, p.name AS publisher, STRING_AGG(a.first_name || ' ' || a.last_name, ', ') AS authors
FROM page pg
JOIN publishers p ON pg.publisher_id = p.id
LEFT JOIN book_authors ba ON pg.id = ba.book_id
LEFT JOIN authors a ON ba.author_id = a.id
GROUP BY pg.id, pg.title, p.name
ORDER BY pg.title;
```

```
 GroupAggregate  (cost=181.46..182.36 rows=30 width=60) (actual time=0.150..0.165 rows=20.00 loops=1)
   Group Key: pg.title, pg.id, p.name
   ->  Sort  (cost=181.46..181.53 rows=30 width=44) (actual time=0.145..0.148 rows=26.00 loops=1)
         Sort Key: pg.title, pg.id, p.name
         Sort Method: quicksort  Memory: 26kB
         ->  Nested Loop Left Join  (cost=3.83..180.72 rows=30 width=44) (actual time=0.051..0.132 rows=26.00 loops=1)
               ->  Hash Join  (cost=3.13..5.70 rows=20 width=28) (actual time=0.041..0.056 rows=20.00 loops=1)
                     Hash Cond: (p.id = pg.publisher_id)
                     ->  Seq Scan on publishers p  (cost=0.00..2.00 rows=100 width=17) (actual time=0.006..0.010 rows=100.00 loops=1)
                     ->  Hash  (cost=2.88..2.88 rows=20 width=19) (actual time=0.032..0.033 rows=20.00 loops=1)
                           Buckets: 1024  Batches: 1  Memory Usage: 10kB
                           ->  Subquery Scan on pg  (cost=0.42..2.88 rows=20 width=19) (actual time=0.011..0.028 rows=20.00 loops=1)
                                 ->  Limit  (cost=0.42..2.68 rows=20 width=19) (actual time=0.011..0.026 rows=20.00 loops=1)
                                       ->  Index Scan using idx_books_title on books  (cost=0.42..17561.06 rows=155668 width=19) (actual time=0.010..0.024 rows=20.00 loops=1)
                                             Filter: (price > '30'::numeric)
                                             Rows Removed by Filter: 36
               ->  Nested Loop Left Join  (cost=0.70..8.74 rows=1 width=20) (actual time=0.003..0.003 rows=1.30 loops=20)
                     ->  Index Only Scan using book_authors_pkey on book_authors ba  (cost=0.42..8.44 rows=1 width=8) (actual time=0.001..0.002 rows=1.30 loops=20)
                           Index Cond: (book_id = pg.id)
                           Heap Fetches: 26
                     ->  Index Scan using authors_pkey on authors a  (cost=0.28..0.30 rows=1 width=20) (actual time=0.001..0.001 rows=1.00 loops=26)
                           Index Cond: (id = ba.author_id)
 Planning Time: 0.357 ms
 Execution Time: 0.197 ms
```

`Limit` の下の `Index Scan using idx_books_title`：タイトルのインデックス（`books-sample.sql` で作成済み）は **タイトル順に並んでいる** ので、それを先頭から読めば並べ替えなしで「タイトル順の最初の20冊」が取れます（`Rows Removed by Filter: 36` は、途中で見つけた30ドル以下の本を飛ばした数）。20冊集まった時点で読むのをやめられるため、全体で1ミリ秒もかかりません。結合も20冊分だけなので、`book_authors_pkey` や `authors_pkey` のインデックスで1冊ずつ引いています（`Nested Loop Left Join`）。

これは1ページ目の実測です。後ろのページは、読み飛ばす行が増えるので、別に測って確かめます。また、この SQL の並び順はタイトルだけなので、同じタイトルの書籍があるなら、提案に書いたように `id` も並び順に足します。

ここから下の「任意1」〜「任意4」は、テーブル設計なども考えてみたい人向けの資料です。課題3の完了には要りません。載せているインデックスや設定も、上の一覧のために全部入れるという意味ではありません。

### 任意1. テーブル設計の最適化提案

1. **データ型**
   - ISBN は13桁の数字の文字列なので `CHAR(13)` にし、`CHECK (isbn ~ '^[0-9]{13}$')` で形式も確かめる。数値型にすると先頭の0が消えるので、文字列のままにする。
   - 価格は `NUMERIC(10, 2)` のままにする。`REAL` や `DOUBLE PRECISION` は計算で誤差が出るので、お金には使わない。
   - 出版年は年だけなので `INTEGER`（または `SMALLINT`）で十分。日付まで必要になったら `DATE` にする。
2. **非正規化は慎重に**
   - 「著者数」や「出版社ごとの冊数」を列として持たせると、一覧表示は速くなるが、書籍を追加・削除するたびに更新し忘れる危険がある。まずはインデックスや書き方で解決できないかを考え、どうしても必要なときだけにする。
3. **よく使う列と、ほとんど使わない列を分ける**
   - 一覧で使わない長い文章（`description` など）が多い場合、別テーブルに分けると、一覧で読むデータ量が減る。ただし、詳細画面では結合が1つ増える。

### 任意2. インデックス戦略の提案

課題3の一覧だけでなく、結合や、出版社・出版年での検索も多い場合の例です。

```sql
-- 外部キーの列（結合や、親を消すときのチェックで使う）。
-- 主キーと違い、外部キーにはインデックスが自動では作られない
CREATE INDEX IF NOT EXISTS idx_books_publisher_id ON books(publisher_id);
CREATE INDEX IF NOT EXISTS idx_book_authors_author_id ON book_authors(author_id);
CREATE INDEX IF NOT EXISTS idx_book_categories_category_id ON book_categories(category_id);
-- book_authors.book_id と book_categories.book_id は、主キーの先頭の列なので作らなくてよい

-- 検索・並べ替えに使う列
CREATE INDEX IF NOT EXISTS idx_books_title ON books(title);
CREATE INDEX IF NOT EXISTS idx_books_publication_year ON books(publication_year);

-- 「出版社を指定して、出版年で絞る」検索が多いなら複合インデックス。
-- 等しいかで比べる列（publisher_id）を先に、範囲で比べる列（publication_year）を後にする
CREATE INDEX IF NOT EXISTS idx_books_publisher_year ON books(publisher_id, publication_year);
```

- 複合インデックス `(publisher_id, publication_year)` があれば、`publisher_id` だけの検索にも使えるので、`idx_books_publisher_id` は消してもよくなります（インデックスが多すぎると、追加・更新が遅くなるため）。
- 作ったインデックスが本当に使われているかは、次のSQLで確かめられます。`idx_scan`（使われた回数）が 0 のままのインデックスは、消すことを検討します。

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan
FROM pg_stat_user_indexes
ORDER BY relname, indexrelname;
```

### 任意3. パーティショニング戦略の提案

パーティショニングは、1つの大きなテーブルを、値の範囲などで複数のテーブル（パーティション）に分けて持つ仕組みです。検索条件にパーティションの列が入っていれば、関係ないパーティションを読まずに済みます。

書籍20万冊程度なら、インデックスで十分速く、パーティショニングは **不要** です。数千万行を超え、「古い年のデータをまとめて消したい」といった要件が出てきたときに検討します。

出版年で分ける例を、別の名前のテーブルで試してみます。

```sql
CREATE TABLE books_by_year (
    id BIGINT NOT NULL,
    title VARCHAR(200) NOT NULL,
    publication_year INTEGER NOT NULL,
    price NUMERIC(10, 2),
    publisher_id INTEGER REFERENCES publishers(id),
    -- パーティションに分けたテーブルの主キー・UNIQUE制約には、分ける列（publication_year）を必ず含める
    PRIMARY KEY (id, publication_year)
) PARTITION BY RANGE (publication_year);

-- 10年ごとのパーティション（FROM は含む、TO は含まない）
CREATE TABLE books_by_year_before_2000 PARTITION OF books_by_year FOR VALUES FROM (MINVALUE) TO (2000);
CREATE TABLE books_by_year_2000s PARTITION OF books_by_year FOR VALUES FROM (2000) TO (2010);
CREATE TABLE books_by_year_2010s PARTITION OF books_by_year FOR VALUES FROM (2010) TO (2020);
CREATE TABLE books_by_year_2020s PARTITION OF books_by_year FOR VALUES FROM (2020) TO (2030);

-- books のデータをコピーする（出版年が NULL の本は、どのパーティションにも入らないので除く）
INSERT INTO books_by_year (id, title, publication_year, price, publisher_id)
SELECT id, title, publication_year, price, publisher_id
FROM books
WHERE publication_year IS NOT NULL;

-- 統計情報を作ってから、2020年代のパーティションだけを読んでいる
-- （Seq Scan on books_by_year_2020s だけが出る）ことを確認する
ANALYZE books_by_year;
EXPLAIN
SELECT COUNT(*) FROM books_by_year WHERE publication_year >= 2020;
```

**利点と注意点:**

- 利点：検索条件に `publication_year` があれば、関係ないパーティションを読まない。古いパーティションは `DROP TABLE` で一瞬で消せる（`DELETE` で大量の行を消すより速い）。
- 注意点：`publication_year` を条件に含まない検索（ISBN で1冊探すなど）は、全パーティションを見に行く。主キー・UNIQUE制約に `publication_year` を含める必要があるので、「ISBN だけで一意」という制約は作れない。仕組みが複雑になり、管理の手間が増える。

### 任意4. その他のパフォーマンス最適化提案

1. **統計情報を新しく保つ**
   - 大量のデータを入れた直後は `ANALYZE テーブル名;` を実行する。統計情報が古いと、プランナーが行数を見誤り、遅い実行計画を選ぶことがある。普段は自動バキューム（autovacuum）が自動で行う。
2. **よく使う集計はマテリアライズドビューにする**
   - 結果を保存しておくビュー。計算済みなので速く読めるが、元のデータが変わっても自動では更新されないので、`REFRESH` するタイミングを決める必要がある。

   ```sql
   CREATE MATERIALIZED VIEW category_book_stats AS
   SELECT c.name AS category,
          COUNT(*) AS book_count,
          AVG(b.price) AS avg_price
   FROM categories c
   JOIN book_categories bc ON c.id = bc.category_id
   JOIN books b ON bc.book_id = b.id
   GROUP BY c.id, c.name;

   SELECT * FROM category_book_stats ORDER BY book_count DESC;

   -- 元のデータが変わったら作り直す
   REFRESH MATERIALIZED VIEW category_book_stats;
   ```

3. **遅いクエリを見つける仕組みを入れる**
   - `log_min_duration_statement` を設定すると、指定した時間より遅いSQLがログに出る。
   - 拡張機能 `pg_stat_statements` を入れると、「どのSQLが合計で何秒使ったか」を集計できる。入れるにはサーバーの設定変更と **再起動** が必要なので、研修用のパソコンで試すときだけ、次の手順で行う（管理者ユーザーで実行）。

   <!-- sql-check: skip -->
   ```sql
   -- 1秒以上かかったSQLをログに出す（設定を読み直せば反映される）
   ALTER SYSTEM SET log_min_duration_statement = '1s';
   SELECT pg_reload_conf();

   -- pg_stat_statements を読み込む設定（この設定は PostgreSQL の再起動が必要）
   ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';
   -- ここで PostgreSQL を再起動する
   --   Windows：「サービス」アプリで postgresql-x64-18 を右クリック →「再起動」
   --   Mac（Postgres.app）：「Stop」→「Start」

   -- 再起動したあと、使うデータベース（practice）で拡張機能を作る
   CREATE EXTENSION pg_stat_statements;

   -- 合計時間の長いSQLを10件表示する（PostgreSQL 13 から列名は total_exec_time / mean_exec_time）
   SELECT query, calls, total_exec_time, mean_exec_time, rows
   FROM pg_stat_statements
   ORDER BY total_exec_time DESC
   LIMIT 10;
   ```

4. **メモリなどのサーバー設定**
   - `shared_buffers`（データを置いておくメモリ）や `work_mem`（並べ替えや集計に使うメモリ）は、サーバーのメモリ量に合わせて調整する。ただし、値を大きくすれば必ず速くなるわけではない（`work_mem` は同時に動くSQLの数だけ使われるので、大きすぎるとメモリ不足になる）。設定を変えたら、変える前後で実行計画と時間を比べる。
5. **実行計画を「固定」したくなったら**
   - PostgreSQL本体には、Oracleのヒント句のように実行計画を指定する機能はありません（`pg_hint_plan` という別の拡張機能はあります）。まずは統計情報の更新、インデックス、書き方の見直しで解決するのが基本です。
