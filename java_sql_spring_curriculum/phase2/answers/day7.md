---
layout: default
title: "Day 7: 複雑なJOINとサブクエリの活用 - 解答例"
---

<!-- sql-check: setup ../books-sample.sql -->
# Day 7: 複雑なJOINとサブクエリの活用 - 解答例

## 課題1: JOINで一覧を作る

### 1. 出版社ごとの取り扱い状況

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

このクエリでは、LEFT JOINを使用して、書籍が存在しない出版社も結果に含めています。COUNT(DISTINCT ...)を使用することで、重複を排除しています。例えば、同じ著者が複数の書籍を執筆している場合でも、その著者は1人としてカウントされます。

`DISTINCT` がないと、1冊に著者が4人・カテゴリが2つある本は 4 × 2 = 8行に増え、8冊と数えられてしまいます。多対多の中間テーブルを2つ以上つなぐときは、行が増えることを前提にします。

### 2. 著者フェアのための、著者と共著者の一覧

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

このクエリでは、自己結合（著者テーブルを2回参照）を使用して、各著者とその共著者を関連付けています。STRING_AGG関数を使用して、書籍タイトルと共著者名を連結しています。`FILTER (WHERE co.id <> a.id)` で、著者自身が共著者リストに含まれないようにしています。

**注意：`DISTINCT` と `ORDER BY` を一緒に使うとき**
`STRING_AGG(DISTINCT 式, ', ' ORDER BY …)` の `ORDER BY` には、`DISTINCT` を付けた式と **同じ式** しか書けません。`STRING_AGG(DISTINCT 姓名, ', ' ORDER BY 名, 姓)` のように別の列で並べようとすると、`in an aggregate with DISTINCT, ORDER BY expressions must appear in argument list` というエラーになります。重複を取り除いたあとの値の並べ方が決まらないためです。

### 3. 商品ページの「同じ出版社の本」

```sql
SELECT 
    b1.title AS book_title,
    p.name AS publisher_name,
    STRING_AGG(b2.title, ', ' ORDER BY b2.publication_year, b2.title) AS other_books_by_same_publisher
FROM 
    books b1
LEFT JOIN 
    publishers p ON b1.publisher_id = p.id
LEFT JOIN 
    books b2 ON b1.publisher_id = b2.publisher_id AND b1.id != b2.id
GROUP BY 
    b1.id, b1.title, p.name
ORDER BY 
    p.name, b1.title;
```

このクエリでは、自己結合（書籍テーブルを2回参照）を使用して、同じ出版社の他の書籍を関連付けています。`b1.id != b2.id` の条件により、書籍自身が入らないようにしています。

`books b2` は `LEFT JOIN` にします。`JOIN` にすると、IT Revolution の本は1冊しかないので、相手のない The DevOps Handbook 2nd Edition が一覧から消え、20行になります。

`publishers p` も `LEFT JOIN` です。`books.publisher_id` は NULL でもよい列なので、`JOIN` にすると、出版社が登録されていない書籍が一覧から消えます（サンプルデータには、そのような書籍はありません）。

## 課題2: サブクエリで絞り込む

### 1. カバーを付ける本の一覧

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

このクエリでは、WHERE句でスカラーサブクエリを使用して、全体の平均価格を計算し、その値より高い価格の書籍のみを抽出しています。このサブクエリは、外側の行の値を使わないので、1回計算すれば済みます（**非相関サブクエリ**）。

### 2. 著者フェアの候補と、目立たせる本

```sql
SELECT
    pa.author_name,
    pa.book_count,
    b.title AS latest_book,
    b.publication_year
FROM
    (
        -- 3冊以上の本を書いている著者と、その冊数
        SELECT
            a.id,
            a.first_name || ' ' || a.last_name AS author_name,
            COUNT(ba.book_id) AS book_count
        FROM
            authors a
        JOIN
            book_authors ba ON a.id = ba.author_id
        GROUP BY
            a.id, a.first_name, a.last_name
        HAVING
            COUNT(ba.book_id) >= 3
    ) pa
JOIN
    books b ON b.id = (
        -- その著者の本を新しい順に並べ、先頭の1冊の id を返す
        SELECT b2.id
        FROM book_authors ba2
        JOIN books b2 ON ba2.book_id = b2.id
        WHERE ba2.author_id = pa.id
        ORDER BY b2.publication_year DESC NULLS LAST, b2.title
        LIMIT 1
    )
ORDER BY
    pa.book_count DESC, pa.author_name;
```

このクエリでは、サブクエリを2つ使っています。

1. **FROM句のサブクエリ（`pa`）**：著者ごとに冊数を数え、`HAVING` で3冊以上の著者だけに絞ります。
2. **JOINの条件の相関サブクエリ**：外側の著者（`pa.id`）の本だけを並べ、先頭の1冊の `id` を返します。その `id` の本をつなぐので、著者ごとに1行になり、タイトルと出版年の両方を出せます。

`LIMIT 1` は、並べた結果の先頭の1行だけを返します。どの本が先頭になるかは、`ORDER BY` で決まります。`publication_year DESC` で新しい年の本を先にし、同じ年の本は `title` の順に並べるので、「いちばん新しい年の本が2冊以上あるときは、タイトル順で最初の1冊」という決まりのとおりになります。`title` がないと、同じ年の本のどれが出るかが決まりません。

`NULLS LAST` は、NULL を最後に並べる指定です。PostgreSQL の `DESC` は NULL を先頭に並べるので、これがないと、出版年が登録されていない本が「いちばん新しい本」になってしまいます（サンプルデータには、そのような本はありません）。

<details markdown="1">
<summary>別解：Day 8 で学ぶ ROW_NUMBER を使う書き方（Day 8 のあとに読めば大丈夫です）</summary>

[Day 8](../day8) の3節「分析関数（ウィンドウ関数）の基本」で学ぶ `ROW_NUMBER` を使っても、同じ結果になります。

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
        ROW_NUMBER() OVER (PARTITION BY a.id ORDER BY b.publication_year DESC NULLS LAST, b.title) AS rn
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

このクエリでは、共通テーブル式（CTE）を2つ使用しています。1つ目のCTEでは、3冊以上の書籍を執筆している著者を特定し、2つ目のCTEでは、ウィンドウ関数（ROW_NUMBER）を使用して、各著者の書籍に、出版年の新しい順（同じ年ならタイトル順）で1から番号を付けています。最後に、番号が1の書籍（最新の書籍）のみを選択しています。

</details>

### 3. 棚の案内に書く価格の範囲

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

このクエリでは、共通テーブル式（CTE）を2つ使っています。`category_books` でカテゴリと書籍を結合し、`price_range` でカテゴリごとの最安値・最高値を求めます。最後に2つを結合し、価格が最安値（最高値）と同じ書籍のタイトルを `FILTER` 付きの `STRING_AGG` でまとめています。

**同じ価格の書籍が複数あるとき（同率）に注意**
サンプルデータの Programming には、最安値 39.99 の本が2冊、最高値 59.99 の本が2冊あります。「最安の本の一覧」と「最高値の本の一覧」をそれぞれ別の行として結合すると、2 × 2 = 4 行に増えてしまいます。この解答例では、同じ価格の本を1つのセルにまとめて、カテゴリごとに1行になるようにしています。最大・最小を求める問題では、「同率があったらどうするか」を必ず確認しましょう。

### 4. 連絡する出版社

```sql
SELECT 
    p.name,
    p.phone,
    p.email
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

このクエリでは、NOT EXISTS演算子と相関サブクエリを使用して、関連する書籍が存在しない出版社を特定しています。EXISTS演算子は、サブクエリが少なくとも1行を返す場合にtrueとなります。外側の行の値（`p.id`）を内側で使うので、**相関サブクエリ** といいます。

## 課題3: 構文の確認

### 1. FULL JOIN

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

このクエリでは、FULL JOINを使用して、関連するレコードが存在しない場合でも全てのエンティティを結果に含めています。ORDER BY句のNULLS LAST指定により、NULL値を持つレコードを最後に表示しています。

書籍のない著者・出版社・カテゴリだけを知りたいときは、全部つなぐより、課題2の「4. 連絡する出版社」のように `NOT EXISTS` で1つずつ調べる方が、読みやすくなります。

### 2. SELECT句のサブクエリ

```sql
SELECT 
    p.name AS publisher_name,
    COUNT(b.id) AS book_count,
    ROUND(AVG(b.price)::numeric, 2) AS avg_price,
    ROUND((AVG(b.price) - (SELECT AVG(price) FROM books))::numeric, 2) AS diff_from_overall_avg
FROM 
    publishers p
JOIN 
    books b ON p.id = b.publisher_id
GROUP BY 
    p.id, p.name
ORDER BY 
    diff_from_overall_avg DESC;
```

SELECT句のサブクエリで全体の平均価格を計算し、各出版社の平均価格から引いています。

### 3. HAVING句のサブクエリ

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

`WHERE` はまとめる前の行を、`HAVING` はまとめたあとの出版社を絞り込みます。平均価格はまとめたあとに決まるので、`HAVING` に書きます。

## A5M2での実行のポイント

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
