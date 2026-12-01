-- =====================================================================
-- Day7〜Day9 で使う「書籍管理データベース」のサンプルデータ
--
-- テーブルの形は Day6 の解答例と同じです。Day7 以降の演習で結果が分かりやすく
-- なるよう、データを増やしています（3冊以上書いている著者、本が1冊もない
-- 出版社・カテゴリ・著者、2020年以降の本など）。
--
-- 使い方：Day6 で作ったデータベース practice に接続し、このファイルの中身を
-- 全部コピーして実行します。同じ名前のテーブルがあれば、消してから作り直します。
-- 何度実行しても同じ状態に戻るので、データを壊してしまったときにも使えます。
-- =====================================================================

-- 作り直すために、まず消す（CASCADE：このテーブルを参照している外部キーごと消す）
DROP TABLE IF EXISTS book_categories, book_authors, books, categories, publishers, authors CASCADE;

-- 著者
CREATE TABLE authors (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    birth_date DATE,
    biography TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 出版社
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

-- カテゴリ
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 書籍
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

-- 書籍と著者（多対多の中間テーブル）
CREATE TABLE book_authors (
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    author_id INTEGER REFERENCES authors(id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, author_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 書籍とカテゴリ（多対多の中間テーブル）
CREATE TABLE book_categories (
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES categories(id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, category_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Day6 の解答例で作ったインデックス
CREATE INDEX idx_books_title ON books(title);
CREATE INDEX idx_books_publisher_id ON books(publisher_id);
CREATE INDEX idx_authors_last_name ON authors(last_name);
CREATE INDEX idx_publishers_name ON publishers(name);
CREATE INDEX idx_categories_name ON categories(name);

-- ---------------------------------------------------------------------
-- データ（id は上から 1, 2, 3 ... の順に振られます）
-- ---------------------------------------------------------------------

INSERT INTO publishers (name, address, phone, email, website) VALUES
('Addison-Wesley',        '1 Jacob Way, Reading, MA, USA',          '+1-617-944-3700', 'info@aw.example.com',       'www.aw.example.com'),        -- 1
('O''Reilly Media',       '1005 Gravenstein Highway North, CA, USA', '+1-707-827-7000', 'info@oreilly.example.com',  'www.oreilly.example.com'),   -- 2
('Prentice Hall',         'One Lake Street, NJ, USA',                '+1-201-236-7000', 'info@ph.example.com',       'www.ph.example.com'),        -- 3
('Manning Publications',  '20 Baldwin Road, NY, USA',                '+1-631-823-9484', 'info@manning.example.com',  'www.manning.example.com'),   -- 4（本が1冊もない）
('IT Revolution',         'Portland, OR, USA',                       NULL,              'info@itrev.example.com',    'www.itrev.example.com'),     -- 5
('No Starch Press',       'San Francisco, CA, USA',                  NULL,              'info@nostarch.example.com', 'www.nostarch.example.com');  -- 6（本が1冊もない）

INSERT INTO categories (name, description) VALUES
('Programming',          'プログラミング言語と書き方'),        -- 1
('Software Engineering', '設計・アーキテクチャ・開発手法'),    -- 2
('Database',             'データベースの設計と運用'),          -- 3
('Web Development',      'Webの技術と開発'),                   -- 4
('DevOps',               'DevOpsの考え方と道具'),              -- 5
('Security',             'セキュリティ');                      -- 6（本が1冊もない）

INSERT INTO authors (first_name, last_name, birth_date) VALUES
('Robert',    'Martin',    '1952-12-05'),  -- 1（4冊）
('Martin',    'Fowler',    '1963-12-18'),  -- 2（3冊）
('Eric',      'Evans',     NULL),          -- 3
('Joshua',    'Bloch',     '1961-08-28'),  -- 4
('Kathy',     'Sierra',    NULL),          -- 5
('Bert',      'Bates',     NULL),          -- 6
('Erich',     'Gamma',     NULL),          -- 7
('Richard',   'Helm',      NULL),          -- 8
('Ralph',     'Johnson',   NULL),          -- 9
('John',      'Vlissides', NULL),          -- 10
('Kent',      'Beck',      '1961-03-31'),  -- 11
('Martin',    'Kleppmann', NULL),          -- 12
('Brian',     'Goetz',     NULL),          -- 13
('Gene',      'Kim',       NULL),          -- 14
('Jez',       'Humble',    NULL),          -- 15
('David',     'Farley',    NULL),          -- 16
('Andrew',    'Hunt',      NULL),          -- 17
('David',     'Thomas',    NULL),          -- 18
('Eric',      'Freeman',   NULL),          -- 19
('Elisabeth', 'Robson',    NULL),          -- 20
('Mark',      'Richards',  NULL),          -- 21
('Neal',      'Ford',      NULL),          -- 22
('Alan',      'Beaulieu',  NULL),          -- 23
('Andrew',    'Hoffman',   NULL),          -- 24
('Bruce',     'Schneier',  '1963-01-15');  -- 25（本が1冊もない）

INSERT INTO books (title, isbn, publication_year, price, publisher_id) VALUES
('Clean Code',                                         '9780132350884', 2008, 44.99, 1),  -- 1
('Refactoring',                                        '9780201485677', 1999, 49.99, 1),  -- 2
('Domain-Driven Design',                               '9780321125217', 2003, 54.99, 1),  -- 3
('Effective Java',                                     '9780134685991', 2017, 49.99, 1),  -- 4
('Head First Java',                                    '9780596009205', 2005, 39.99, 2),  -- 5
('Design Patterns',                                    '9780201633610', 1994, 59.99, 1),  -- 6
('Clean Architecture',                                 '9780134494166', 2017, 37.99, 3),  -- 7
('The Clean Coder',                                    '9780137081073', 2011, 39.99, 3),  -- 8
('Patterns of Enterprise Application Architecture',    '9780321127426', 2002, 64.99, 1),  -- 9
('Refactoring 2nd Edition',                            '9780134757599', 2018, 54.99, 1),  -- 10
('Test-Driven Development',                            '9780321146533', 2002, 39.99, 1),  -- 11
('Designing Data-Intensive Applications',              '9781449373320', 2017, 59.99, 2),  -- 12
('Java Concurrency in Practice',                       '9780321349606', 2006, 54.99, 1),  -- 13
('The DevOps Handbook 2nd Edition',                    '9781950508402', 2021, 34.99, 5),  -- 14
('Continuous Delivery',                                '9780321601919', 2010, 49.99, 1),  -- 15
('The Pragmatic Programmer 20th Anniversary Edition',  '9780135957059', 2019, 49.99, 1),  -- 16
('Head First Design Patterns 2nd Edition',             '9781492078005', 2020, 59.99, 2),  -- 17
('Clean Craftsmanship',                                '9780136915713', 2021, 44.99, 1),  -- 18
('Fundamentals of Software Architecture',              '9781492043454', 2020, 59.99, 2),  -- 19
('Learning SQL 3rd Edition',                           '9781492057611', 2020, 44.99, 2),  -- 20
('Web Application Security',                           '9781492053118', 2020, 54.99, 2);  -- 21

INSERT INTO book_authors (book_id, author_id) VALUES
(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (5, 6),
(6, 7), (6, 8), (6, 9), (6, 10),
(7, 1), (8, 1), (9, 2), (10, 2), (10, 11), (11, 11),
(12, 12), (13, 13), (13, 4), (14, 14), (14, 15), (15, 15), (15, 16),
(16, 17), (16, 18), (17, 19), (17, 20), (18, 1), (19, 21), (19, 22),
(20, 23), (21, 24);

INSERT INTO book_categories (book_id, category_id) VALUES
(1, 1), (1, 2), (2, 1), (2, 2), (3, 2), (4, 1), (5, 1), (6, 1), (6, 2),
(7, 2), (8, 2), (9, 2), (10, 1), (10, 2), (11, 1), (11, 2),
(12, 2), (12, 3), (13, 1), (14, 5), (15, 2), (15, 5), (16, 1), (16, 2),
(17, 1), (18, 1), (18, 2), (19, 2), (20, 3), (21, 4);
