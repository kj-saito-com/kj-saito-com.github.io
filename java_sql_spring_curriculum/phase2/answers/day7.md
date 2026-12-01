---
layout: default
title: "Day 7: 複雑なJOINとサブクエリの活用 - 解答例"
---

<!-- sql-check: setup ../books-sample.sql -->
# Day 7: 複雑なJOINとサブクエリの活用 - 解答例

## 課題1: 複雑なJOIN操作の実践

### 1. 各出版社ごとに、出版した書籍の数、著者の数（重複なし）、カテゴリの数（重複なし）を取得するクエリ

```sql
SELECT 
    p.name AS publisher_name,
    COUNT(DISTINCT b.id) AS book_count,
    COUNT(DISTINCT a.id) AS author_count,
    COUNT(DISTINCT c.id) AS category_count
FROM 
    publishers p
LEFT JOIN 
    books b ON p.id = b.publisher_id
LEFT JOIN 
    book_authors ba ON b.id = ba.book_id
LEFT JOIN 
    authors a ON ba.author_id = a.id
LEFT JOIN 
    book_categories bc ON b.id = bc.book_id
LEFT JOIN 
    categories c ON bc.category_id = c.id
GROUP BY 
    p.id, p.name
ORDER BY 
    book_count DESC, publisher_name;
```

### 2. 各著者ごとに、執筆した書籍のタイトル一覧と、共著者の名前一覧を取得するクエリ

```sql
SELECT 
    a.first_name || ' ' || a.last_name AS author_name,
    STRING_AGG(DISTINCT b.title, ', ' ORDER BY b.title) AS book_titles,
    -- FILTER (WHERE ...)：条件に合う行だけを集計する。著者本人は共著者に含めない
    STRING_AGG(DISTINCT co.first_name || ' ' || co.last_name, ', '
               ORDER BY co.first_name || ' ' || co.last_name)
        FILTER (WHERE co.id <> a.id) AS co_authors
FROM 
    authors a
LEFT JOIN 
    book_authors ba ON a.id = ba.author_id
LEFT JOIN 
    books b ON ba.book_id = b.id
LEFT JOIN 
    book_authors ba2 ON b.id = ba2.book_id
LEFT JOIN 
    authors co ON ba2.author_id = co.id
GROUP BY 
    a.id, a.first_name, a.last_name
ORDER BY 
    author_name;
```

### 3. 書籍と著者と出版社とカテゴリを全て結合し、書籍が存在しない著者や、書籍が存在しないカテゴリも含めて取得するクエリ

```sql
SELECT 
    b.title AS book_title,
    a.first_name || ' ' || a.last_name AS author_name,
    p.name AS publisher_name,
    c.name AS category_name
FROM 
    books b
FULL JOIN 
    book_authors ba ON b.id = ba.book_id
FULL JOIN 
    authors a ON ba.author_id = a.id
FULL JOIN 
    publishers p ON b.publisher_id = p.id
FULL JOIN 
    book_categories bc ON b.id = bc.book_id
FULL JOIN 
    categories c ON bc.category_id = c.id
ORDER BY 
    book_title NULLS LAST, 
    author_name NULLS LAST, 
    publisher_name NULLS LAST, 
    category_name NULLS LAST;
```

### 4. 自己結合を使用して、同じ出版社から出版された他の書籍のリストを各書籍ごとに取得するクエリ

```sql
SELECT 
    b1.title AS book_title,
    p.name AS publisher_name,
    STRING_AGG(b2.title, ', ' ORDER BY b2.publication_year, b2.title) AS other_books_by_same_publisher
FROM 
    books b1
JOIN 
    publishers p ON b1.publisher_id = p.id
JOIN 
    books b2 ON b1.publisher_id = b2.publisher_id AND b1.id != b2.id
GROUP BY 
    b1.id, b1.title, p.name
ORDER BY 
    p.name, b1.title;
```

## 課題2: サブクエリの活用

### 1. 平均価格より高い書籍を、カテゴリごとに取得するクエリ（サブクエリを使用）

```sql
SELECT 
    c.name AS category_name,
    b.title,
    b.price
FROM 
    books b
JOIN 
    book_categories bc ON b.id = bc.book_id
JOIN 
    categories c ON bc.category_id = c.id
WHERE 
    b.price > (SELECT AVG(price) FROM books)
ORDER BY 
    c.name, b.price DESC;
```

### 2. 3冊以上の書籍を執筆している著者の一覧と、その著者が執筆した最新の書籍を取得するクエリ

```sql
WITH prolific_authors AS (
    SELECT 
        a.id,
        a.first_name || ' ' || a.last_name AS author_name,
        COUNT(DISTINCT ba.book_id) AS book_count
    FROM 
        authors a
    JOIN 
        book_authors ba ON a.id = ba.author_id
    GROUP BY 
        a.id, a.first_name, a.last_name
    HAVING 
        COUNT(DISTINCT ba.book_id) >= 3
),
latest_books AS (
    SELECT 
        a.id AS author_id,
        b.title,
        b.publication_year,
        ROW_NUMBER() OVER (PARTITION BY a.id ORDER BY b.publication_year DESC, b.title) AS rn
    FROM 
        authors a
    JOIN 
        book_authors ba ON a.id = ba.author_id
    JOIN 
        books b ON ba.book_id = b.id
    WHERE 
        a.id IN (SELECT id FROM prolific_authors)
)
SELECT 
    pa.author_name,
    pa.book_count,
    lb.title AS latest_book,
    lb.publication_year
FROM 
    prolific_authors pa
JOIN 
    latest_books lb ON pa.id = lb.author_id AND lb.rn = 1
ORDER BY 
    pa.book_count DESC, pa.author_name;
```

### 3. 各カテゴリにおいて、最も高価な書籍と最も安価な書籍を取得するクエリ

```sql
WITH category_books AS (
    -- カテゴリと書籍を結合した一覧（FROM句のサブクエリの代わりに WITH で名前を付ける）
    SELECT
        c.id AS category_id,
        c.name AS category_name,
        b.title,
        b.price
    FROM
        categories c
    JOIN
        book_categories bc ON c.id = bc.category_id
    JOIN
        books b ON bc.book_id = b.id
),
price_range AS (
    -- カテゴリごとの最安値と最高値
    SELECT
        category_id,
        MIN(price) AS min_price,
        MAX(price) AS max_price
    FROM
        category_books
    GROUP BY
        category_id
)
SELECT
    cb.category_name,
    pr.min_price,
    STRING_AGG(cb.title, ', ' ORDER BY cb.title) FILTER (WHERE cb.price = pr.min_price) AS cheapest_books,
    pr.max_price,
    STRING_AGG(cb.title, ', ' ORDER BY cb.title) FILTER (WHERE cb.price = pr.max_price) AS most_expensive_books
FROM
    category_books cb
JOIN
    price_range pr ON cb.category_id = pr.category_id
GROUP BY
    cb.category_id, cb.category_name, pr.min_price, pr.max_price
ORDER BY
    cb.category_name;
```

### 4. 書籍を1冊も出版していない出版社を取得するクエリ（EXISTS演算子を使用）

```sql
SELECT 
    p.id,
    p.name,
    p.address,
    p.phone,
    p.email,
    p.website
FROM 
    publishers p
WHERE 
    NOT EXISTS (
        SELECT 1
        FROM books b
        WHERE b.publisher_id = p.id
    )
ORDER BY 
    p.name;
```

### 5. 各出版社の平均書籍価格と、全体の平均価格との差を計算するクエリ

```sql
SELECT 
    p.name AS publisher_name,
    COUNT(b.id) AS book_count,
    ROUND(AVG(b.price)::numeric, 2) AS avg_price,
    ROUND((AVG(b.price) - (SELECT AVG(price) FROM books))::numeric, 2) AS diff_from_overall_avg,
    CASE 
        WHEN AVG(b.price) > (SELECT AVG(price) FROM books) THEN 'Above Average'
        WHEN AVG(b.price) < (SELECT AVG(price) FROM books) THEN 'Below Average'
        ELSE 'Average'
    END AS price_category
FROM 
    publishers p
JOIN 
    books b ON p.id = b.publisher_id
GROUP BY 
    p.id, p.name
ORDER BY 
    diff_from_overall_avg DESC;
```

参考：HAVING句でサブクエリを使うと、「平均価格が全体の平均より高い出版社」だけに絞り込めます。

```sql
SELECT
    p.name AS publisher_name,
    ROUND(AVG(b.price), 2) AS avg_price
FROM
    publishers p
JOIN
    books b ON p.id = b.publisher_id
GROUP BY
    p.id, p.name
HAVING
    AVG(b.price) > (SELECT AVG(price) FROM books)
ORDER BY
    avg_price DESC;
```

## 解答の解説

### 課題1の解説

#### 1. 各出版社ごとの書籍数、著者数、カテゴリ数

このクエリでは、LEFT JOINを使用して、書籍が存在しない出版社も結果に含めています。COUNT(DISTINCT ...)を使用することで、重複を排除しています。例えば、同じ著者が複数の書籍を執筆している場合でも、その著者は1人としてカウントされます。

#### 2. 各著者ごとの書籍タイトル一覧と共著者一覧

このクエリでは、自己結合（著者テーブルを2回参照）を使用して、各著者とその共著者を関連付けています。STRING_AGG関数を使用して、書籍タイトルと共著者名を連結しています。`FILTER (WHERE co.id <> a.id)` で、著者自身が共著者リストに含まれないようにしています。

**注意：`DISTINCT` と `ORDER BY` を一緒に使うとき**
`STRING_AGG(DISTINCT 式, ', ' ORDER BY …)` の `ORDER BY` には、`DISTINCT` を付けた式と **同じ式** しか書けません。`STRING_AGG(DISTINCT 姓名, ', ' ORDER BY 名, 姓)` のように別の列で並べようとすると、`in an aggregate with DISTINCT, ORDER BY expressions must appear in argument list` というエラーになります。重複を取り除いたあとの値の並べ方が決まらないためです。

#### 3. 書籍、著者、出版社、カテゴリの完全外部結合

このクエリでは、FULL JOINを使用して、関連するレコードが存在しない場合でも全てのエンティティを結果に含めています。ORDER BY句のNULLS LAST指定により、NULL値を持つレコードを最後に表示しています。

#### 4. 同じ出版社の他の書籍リスト

このクエリでは、自己結合（書籍テーブルを2回参照）を使用して、同じ出版社から出版された他の書籍を関連付けています。b1.id != b2.idの条件により、書籍自身が結果に含まれないようにしています。STRING_AGG関数を使用して、他の書籍タイトルを連結しています。

### 課題2の解説

#### 1. 平均価格より高い書籍

このクエリでは、WHERE句でスカラーサブクエリを使用して、全体の平均価格を計算し、その値より高い価格の書籍のみを抽出しています。

#### 2. 3冊以上執筆している著者と最新書籍

このクエリでは、共通テーブル式（CTE）を2つ使用しています。1つ目のCTEでは、3冊以上の書籍を執筆している著者を特定し、2つ目のCTEでは、ウィンドウ関数（ROW_NUMBER）を使用して各著者の書籍を出版年の降順でランク付けしています。最後に、ランクが1の書籍（最新の書籍）のみを選択しています。

#### 3. 各カテゴリの最高価格と最低価格の書籍

このクエリでは、共通テーブル式（CTE）を2つ使っています。`category_books` でカテゴリと書籍を結合し、`price_range` でカテゴリごとの最安値・最高値を求めます。最後に2つを結合し、価格が最安値（最高値）と同じ書籍のタイトルを `FILTER` 付きの `STRING_AGG` でまとめています。

**同じ価格の書籍が複数あるとき（同率）に注意**
サンプルデータの Programming には、最安値 39.99 の本が2冊、最高値 59.99 の本が2冊あります。「最安の本の一覧」と「最高値の本の一覧」をそれぞれ別の行として結合すると、2 × 2 = 4 行に増えてしまいます。この解答例では、同じ価格の本を1つのセルにまとめて、カテゴリごとに1行になるようにしています。最大・最小を求める問題では、「同率があったらどうするか」を必ず確認しましょう。

#### 4. 書籍を出版していない出版社

このクエリでは、NOT EXISTS演算子と相関サブクエリを使用して、関連する書籍が存在しない出版社を特定しています。EXISTS演算子は、サブクエリが少なくとも1行を返す場合にtrueとなります。

#### 5. 出版社ごとの平均価格と全体平均との差

このクエリでは、SELECT句でスカラーサブクエリを使用して、全体の平均価格を計算し、各出版社の平均価格との差を計算しています。CASE式を使用して、平均価格が全体平均より高いか低いかを示す分類も追加しています。

### 制約条件との対応

| 制約条件 | 使っている場所 |
|---|---|
| WHERE句のサブクエリ | 課題2-1（全体の平均価格）、課題2-2（`IN (SELECT …)`）、課題2-4（`NOT EXISTS`） |
| FROM句のサブクエリ | 課題2-2・2-3（`WITH` で名前を付けたサブクエリ。FROM句にそのまま書いても同じ意味） |
| SELECT句のサブクエリ | 課題2-5（全体の平均価格との差） |
| HAVING句のサブクエリ | 課題2-5 の参考クエリ |
| 相関サブクエリ | 課題2-4（外側の `p.id` を内側で使っている） |
| 非相関サブクエリ | 課題2-1・2-5（外側の値を使わず、1回計算すれば済む） |

### A5M2での実行のポイント

1. **複雑なクエリの段階的な構築**
   - 複雑なクエリは、まず基本的な部分から始めて、徐々に機能を追加していくと理解しやすくなります
   - A5M2では、クエリの一部を選択して実行することができるため、部分的なテストが容易です

2. **共通テーブル式（CTE）の活用**
   - WITH句を使用した共通テーブル式は、複雑なクエリを読みやすく、管理しやすくします
   - A5M2では、CTEの結果を個別に確認することはできませんが、クエリの構造化に役立ちます

3. **結果セットの検証**
   - 複雑なJOINやサブクエリを使用する場合は、予期しない結果（重複レコードや欠落レコードなど）がないか注意深く確認することが重要です
   - A5M2の結果タブでは、列ヘッダーをクリックしてソートしたり、フィルタを適用したりして、結果を検証できます

4. **パフォーマンスの最適化**
   - EXPLAIN ANALYZEを使用して、クエリの実行計画とパフォーマンスを確認します
   - 特に大きなテーブルに対するクエリでは、インデックスの有無や結合順序が重要になります
