-- =====================================================================
-- Day9 用：書籍管理データベースのデータを大量に増やす
--
-- 先に books-sample.sql を実行してから、このファイルを実行します。
-- 出版社 100社・著者 約5,000人・書籍 約20万冊になります（数十秒かかります）。
--
-- データが数十行しかないと、PostgreSQL は「インデックスを使うより全部読んだ方が
-- 速い」と判断するので、インデックスの効果を確かめられません。そのためにデータを増やします。
-- generate_series(1, N) は 1 から N までの数を N 行作る関数で、テスト用データ作りによく使います。
-- 乱数ではなく番号から値を決めているので、誰が実行しても同じデータになります。
-- =====================================================================

-- 出版社を 100社にする（7〜100）
INSERT INTO publishers (name)
SELECT 'Publisher ' || n
FROM generate_series(7, 100) AS n;

-- 著者を 5,000人足す（id は 26〜5025）。姓は下の20種類を順番に使う（S で始まるのは Smith だけ）
INSERT INTO authors (first_name, last_name)
SELECT
    'Author' || n,
    (ARRAY['Smith', 'Tanaka', 'Brown', 'Jones', 'Garcia', 'Miller', 'Wilson', 'Taylor', 'Kato', 'Ito',
           'Yamamoto', 'Nakamura', 'Kobayashi', 'Lee', 'Walker', 'Hall', 'Young', 'King', 'Wright', 'Lopez'])[n % 20 + 1]
FROM generate_series(1, 5000) AS n;

-- 書籍を 20万冊足す（id は 22〜200021）
--   出版年：1990〜2025 年を順番に
--   価格  ：10.00〜99.99 ドルにばらける
--   出版社：1〜100 を順番に
INSERT INTO books (title, isbn, publication_year, price, publisher_id)
SELECT
    'Book ' || n,
    '978' || LPAD(n::text, 10, '0'),
    1990 + n % 36,
    10 + (n * 37 % 9000) / 100.0,
    1 + n % 100
FROM generate_series(1, 200000) AS n;

-- 書籍と著者：全部の本に著者を1人、3冊に1冊は2人目も付ける
INSERT INTO book_authors (book_id, author_id)
SELECT b.id, 26 + (b.id % 5000)
FROM books b
WHERE b.id > 21;

INSERT INTO book_authors (book_id, author_id)
SELECT b.id, 26 + ((b.id + 1) % 5000)
FROM books b
WHERE b.id > 21 AND b.id % 3 = 0;

-- 書籍とカテゴリ：6つのカテゴリに順番に振り分ける
INSERT INTO book_categories (book_id, category_id)
SELECT b.id, 1 + b.id % 6
FROM books b
WHERE b.id > 21;

-- 統計情報を更新する（プランナーが「どの値が何行くらいあるか」を正しく見積もれるように）
ANALYZE;
