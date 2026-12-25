---
layout: default
title: "Day 6: PostgreSQL環境構築と基本操作 - 解答例"
---
# Day 6: PostgreSQL環境構築と基本操作 - 解答例

## 課題1: 書籍管理データベースの設計と実装

```sql
-- データベース practice に接続して実行する（作り方は Day6 の「3. 練習用のデータベースを作る」）

-- 著者テーブルの作成
CREATE TABLE authors (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    birth_date DATE,
    biography TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 出版社テーブルの作成
CREATE TABLE publishers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address TEXT,
    phone VARCHAR(20),
    email VARCHAR(100),
    website VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- カテゴリテーブルの作成
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 書籍テーブルの作成
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    isbn VARCHAR(20) UNIQUE NOT NULL,
    publication_year INTEGER,
    price NUMERIC(10, 2) CHECK (price >= 0),
    description TEXT,
    publisher_id INTEGER REFERENCES publishers(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 書籍と著者の中間テーブル（多対多）
CREATE TABLE book_authors (
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    author_id INTEGER REFERENCES authors(id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, author_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 書籍とカテゴリの中間テーブル（多対多）
CREATE TABLE book_categories (
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES categories(id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, category_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- インデックスの作成（今日の課題では、作らなくてよい。Day9 で、効果を確かめるときに使う）
CREATE INDEX idx_books_title ON books(title);
-- isbn には UNIQUE 制約を付けたので、インデックスが自動で作られている（自分で作る必要はない）
CREATE INDEX idx_books_publisher_id ON books(publisher_id);
CREATE INDEX idx_authors_last_name ON authors(last_name);
CREATE INDEX idx_publishers_name ON publishers(name);
CREATE INDEX idx_categories_name ON categories(name);

-- サンプルデータの挿入
-- 著者データ
INSERT INTO authors (first_name, last_name, birth_date, biography)
VALUES 
('Robert', 'Martin', '1952-12-05', 'Robert Cecil Martin is an American software engineer, instructor, and author.'),
('Martin', 'Fowler', '1963-12-18', 'Martin Fowler is a British software engineer, author and international speaker.'),
('Eric', 'Evans', '1960-01-01', 'Eric Evans is a specialist in domain modeling and design.'),
('Joshua', 'Bloch', '1961-08-28', 'Joshua J. Bloch is an American software engineer and author.'),
('Kathy', 'Sierra', '1957-01-01', 'Kathy Sierra is an American programming instructor and game developer.');

-- 出版社データ
INSERT INTO publishers (name, address, phone, email, website)
VALUES 
('Addison-Wesley', '1 Jacob Way, Reading, MA 01867, USA', '+1-617-944-3700', 'info@aw.com', 'www.aw.com'),
('O''Reilly Media', '1005 Gravenstein Highway North, Sebastopol, CA 95472, USA', '+1-707-827-7000', 'info@oreilly.com', 'www.oreilly.com'),
('Prentice Hall', 'One Lake Street, Upper Saddle River, NJ 07458, USA', '+1-201-236-7000', 'info@prenticehall.com', 'www.prenticehall.com'),
('Manning Publications', '20 Baldwin Road, Shelter Island, NY 11964, USA', '+1-631-823-9484', 'info@manning.com', 'www.manning.com');

-- カテゴリデータ
INSERT INTO categories (name, description)
VALUES 
('Programming', 'Books about programming languages and techniques'),
('Software Engineering', 'Books about software design, architecture, and best practices'),
('Database', 'Books about database design and management'),
('Web Development', 'Books about web technologies and development'),
('DevOps', 'Books about DevOps practices and tools');

-- 書籍データ
INSERT INTO books (title, isbn, publication_year, price, description, publisher_id)
VALUES 
('Clean Code', '9780132350884', 2008, 44.99, 'A handbook of agile software craftsmanship', 1),
('Refactoring', '9780201485677', 1999, 49.99, 'Improving the design of existing code', 1),
('Domain-Driven Design', '9780321125217', 2003, 54.99, 'Tackling complexity in the heart of software', 1),
('Effective Java', '9780134685991', 2017, 49.99, 'Best practices for the Java platform', 1),
('Head First Java', '9780596009205', 2005, 39.99, 'A brain-friendly guide to Java', 2);

-- 書籍と著者の関連付け
INSERT INTO book_authors (book_id, author_id)
VALUES 
(1, 1), -- Clean Code by Robert Martin
(2, 2), -- Refactoring by Martin Fowler
(3, 3), -- Domain-Driven Design by Eric Evans
(4, 4), -- Effective Java by Joshua Bloch
(5, 5); -- Head First Java by Kathy Sierra

-- 書籍とカテゴリの関連付け
INSERT INTO book_categories (book_id, category_id)
VALUES 
(1, 1), (1, 2), -- Clean Code: Programming, Software Engineering
(2, 1), (2, 2), -- Refactoring: Programming, Software Engineering
(3, 2),         -- Domain-Driven Design: Software Engineering
(4, 1),         -- Effective Java: Programming
(5, 1);         -- Head First Java: Programming

-- 複数の著者を持つ書籍の例
INSERT INTO books (title, isbn, publication_year, price, description, publisher_id)
VALUES ('Design Patterns', '9780201633610', 1994, 59.99, 'Elements of Reusable Object-Oriented Software', 1);

-- 通称「Gang of Four」の著者たち
INSERT INTO authors (first_name, last_name, birth_date, biography)
VALUES 
('Erich', 'Gamma', '1961-01-01', 'Erich Gamma is a Swiss computer scientist.'),
('Richard', 'Helm', '1960-01-01', 'Richard Helm is a computer scientist.'),
('Ralph', 'Johnson', '1955-01-01', 'Ralph Johnson is a computer scientist.'),
('John', 'Vlissides', '1961-01-01', 'John Vlissides was a computer scientist.');

-- 書籍と著者の関連付け（複数著者）
INSERT INTO book_authors (book_id, author_id)
VALUES 
(6, 6), -- Design Patterns by Erich Gamma
(6, 7), -- Design Patterns by Richard Helm
(6, 8), -- Design Patterns by Ralph Johnson
(6, 9); -- Design Patterns by John Vlissides

-- 書籍とカテゴリの関連付け
INSERT INTO book_categories (book_id, category_id)
VALUES 
(6, 1), (6, 2); -- Design Patterns: Programming, Software Engineering
```

### 最後に確かめる

```sql
-- 登録した本を1冊選び、著者・出版社とつないで表示する
SELECT b.title, a.first_name, a.last_name, p.name AS publisher, b.price
FROM books b
JOIN publishers p ON p.id = b.publisher_id
JOIN book_authors ba ON ba.book_id = b.id
JOIN authors a ON a.id = ba.author_id
WHERE b.title = 'Clean Code';
```

| title | first_name | last_name | publisher | price |
|---|---|---|---|---|
| Clean Code | Robert | Martin | Addison-Wesley | 44.99 |

著者が4人いる本（`Design Patterns`）で試すと、著者ごとに1行ずつ、4行になります。

## 課題2: データベース操作の実践

番号は、問題の要件1〜5と同じです。選んだ著者・カテゴリ・本が違えば、結果も変わります。

### 1. 著者を1人選んで検索する

`Robert Martin` を選んだ例です。

```sql
SELECT b.title, b.isbn, b.publication_year, b.price
FROM books b
JOIN book_authors ba ON b.id = ba.book_id
JOIN authors a ON ba.author_id = a.id
WHERE a.last_name = 'Martin' AND a.first_name = 'Robert'
ORDER BY b.publication_year DESC;
```

| title | isbn | publication_year | price |
|---|---|---|---|
| Clean Code | 9780132350884 | 2008 | 44.99 |

並べる順番は、問題では決めていません。ここでは、出版年の新しい順にしています。

### 2. カテゴリを1つ選び、価格の高い順に検索する

`Software Engineering` を選んだ例です。

```sql
SELECT b.title, b.isbn, b.price, p.name AS publisher
FROM books b
JOIN book_categories bc ON b.id = bc.book_id
JOIN categories c ON bc.category_id = c.id
JOIN publishers p ON b.publisher_id = p.id
WHERE c.name = 'Software Engineering'
ORDER BY b.price DESC;

```

| title | isbn | price | publisher |
|---|---|---|---|
| Design Patterns | 9780201633610 | 59.99 | Addison-Wesley |
| Domain-Driven Design | 9780321125217 | 54.99 | Addison-Wesley |
| Refactoring | 9780201485677 | 49.99 | Addison-Wesley |
| Clean Code | 9780132350884 | 44.99 | Addison-Wesley |

### 3. 本の価格を更新する

ここからは、`psql` を `practice` につないで実行します。

```sql
BEGIN;

UPDATE books
SET price = 47.99, updated_at = CURRENT_TIMESTAMP
WHERE isbn = '9780132350884'; -- Clean Code

-- 課題1の最後と同じ検索で確かめる
SELECT b.title, a.first_name, a.last_name, p.name AS publisher, b.price
FROM books b
JOIN publishers p ON p.id = b.publisher_id
JOIN book_authors ba ON ba.book_id = b.id
JOIN authors a ON a.id = ba.author_id
WHERE b.title = 'Clean Code';

-- 思ったとおりなら確定する。違っていたら、COMMIT の代わりに ROLLBACK を実行する
COMMIT;
```

| title | first_name | last_name | publisher | price |
|---|---|---|---|---|
| Clean Code | Robert | Martin | Addison-Wesley | 47.99 |

### 4. 新しい著者と書籍を追加し、関連付ける

関連付けには、追加した著者と書籍の `id` が要ります。この解答例では、`(SELECT id FROM … WHERE …)` と書いて、`id` を探しながら登録しています。SQLの中に別の `SELECT` を書く、サブクエリという書き方で、Day7 で学びます。先に `SELECT` で `id` を調べて、その番号を直接書いてもかまいません。

```sql
BEGIN;

-- 新しい著者の追加
INSERT INTO authors (first_name, last_name, birth_date, biography)
VALUES ('Kent', 'Beck', '1961-03-31', 'Kent Beck is an American software engineer and the creator of extreme programming.');

-- 新しい書籍の追加
INSERT INTO books (title, isbn, publication_year, price, description, publisher_id)
VALUES ('Test-Driven Development', '9780321146533', 2002, 39.99, 'By Example', 
        (SELECT id FROM publishers WHERE name = 'Addison-Wesley'));

-- 著者と書籍の関連付け
INSERT INTO book_authors (book_id, author_id)
VALUES (
    (SELECT id FROM books WHERE isbn = '9780321146533'),
    (SELECT id FROM authors WHERE first_name = 'Kent' AND last_name = 'Beck')
);

-- 書籍とカテゴリの関連付け
INSERT INTO book_categories (book_id, category_id)
VALUES (
    (SELECT id FROM books WHERE isbn = '9780321146533'),
    (SELECT id FROM categories WHERE name = 'Programming')
), (
    (SELECT id FROM books WHERE isbn = '9780321146533'),
    (SELECT id FROM categories WHERE name = 'Software Engineering')
);

-- 追加した書籍と著者が、つながっていることを確かめる
SELECT b.title, a.first_name, a.last_name
FROM books b
JOIN book_authors ba ON ba.book_id = b.id
JOIN authors a ON a.id = ba.author_id
WHERE b.isbn = '9780321146533';

COMMIT;
```

| title | first_name | last_name |
|---|---|---|
| Test-Driven Development | Kent | Beck |

カテゴリとの関連付けは、問題の要件にはないので、なくてもかまいません。

### 5. カテゴリの名前を変更する

`Database` を選んだ例です。

```sql
BEGIN;

UPDATE categories
SET name = 'Database Systems',
    description = 'Books about database design, management, and optimization',
    updated_at = CURRENT_TIMESTAMP
WHERE name = 'Database';

-- 選んだカテゴリだけが変わったことを確かめる
SELECT id, name FROM categories ORDER BY id;

COMMIT;
```

| id | name |
|---|---|
| 1 | Programming |
| 2 | Software Engineering |
| 3 | Database Systems |
| 4 | Web Development |
| 5 | DevOps |

## 解答の解説

### 課題1の解説

この解答例では、書籍管理データベースの設計と実装を行っています。

1. **テーブル設計**
   - 主要エンティティ（書籍、著者、出版社、カテゴリ）ごとに個別のテーブルを作成
   - 多対多の関係を表現するための中間テーブル（book_authors, book_categories）を作成
   - 各テーブルに適切な列と制約を設定

2. **正規化**
   - 第1正規形: 1冊に複数いる著者を「著者1, 著者2」のように1つの列に詰め込まず、中間テーブル（book_authors）の行に分けている
   - 第2正規形: 中間テーブルの主キーは（book_id, author_id）の組。書籍のタイトルのように book_id だけで決まる情報は中間テーブルに置かず、books に置いている
   - 第3正規形: 出版社の住所や電話番号は「出版社」で決まる情報なので、books に持たせず publishers に分けている

3. **制約の実装**
   - 主キー制約: 各テーブルの`id`列にPRIMARY KEY制約
   - 外部キー制約: 関連テーブルへの参照にREFERENCES制約
   - 一意性制約: ISBNにUNIQUE制約
   - 値の検証: 価格に対するCHECK制約（0以上）

4. **メタデータの追加**
   - 作成日時と更新日時の列を追加し、データの履歴管理をサポート
   - DEFAULT CURRENT_TIMESTAMPを使用して自動的に現在時刻を設定

5. **インデックスの作成**（今日の課題では、作らなくてよい。詳しくは Day9 で学ぶ）
   - 頻繁に検索される列（タイトル、ISBN、著者名など）にインデックスを作成
   - 外部キー列にもインデックスを作成し、結合操作のパフォーマンスを向上

### 課題2の解説

1. **検索（要件1・2）**
   - 書籍と著者、書籍とカテゴリは多対多なので、中間テーブル（`book_authors`、`book_categories`）を間にはさんで `JOIN` でつなぐ
   - `WHERE` で著者やカテゴリを1つに絞り、`ORDER BY` で並べ替える。価格の高い順なので `DESC` を付ける

2. **更新（要件3〜5）**
   - `BEGIN` で始め、`SELECT` で結果を確かめてから `COMMIT` で確定する
   - `UPDATE` には `WHERE` を書き、変える行だけに絞る
   - 要件4は、著者・書籍・関連付けを1つのトランザクションで登録する。途中でエラーになっても、著者だけが残ることはない

### 実行のポイント

1. **トランザクション管理**
   - A5M2は、トランザクションをメニューから操作する作りです。`BEGIN` や `ROLLBACK` をSQLとして実行すると、途中でエラーになったあとに取り消せないことがあります
   - `BEGIN`・`COMMIT`・`ROLLBACK` をSQLで試すときは、`psql` を `practice` につないで使います（Windowsは、`psql` を開いて `Database` を聞かれたら `practice` と打ちます。MacはPostgres.appの画面で `practice` をダブルクリックします）

2. **結果の確認**
   - クエリ実行後、結果タブで出力を確認できます
   - 結果セットはCSVやExcelにエクスポート可能です

3. **エラーになったとき**
   - SQLエラーが発生した場合、エラーメッセージが表示されます
   - `BEGIN` のあとでエラーが起きると、そのトランザクションの中ではそれ以降のSQLが実行できなくなります（`current transaction is aborted` と表示されます）。`ROLLBACK` を実行して変更を取り消し、原因を直してから `BEGIN` からやり直します
   - 例えば、課題2の要件4で同じISBNの書籍を2回追加しようとすると、UNIQUE制約違反のエラーになります。`ROLLBACK` すれば、同じトランザクションで先に追加した著者も取り消されます
