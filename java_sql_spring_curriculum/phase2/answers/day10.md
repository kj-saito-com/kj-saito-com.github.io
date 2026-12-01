---
layout: default
title: "Day 10: SQLトラブルシューティングとトランザクション管理 - 解答例"
---
# Day 10: SQLトラブルシューティングとトランザクション管理 - 解答例

演習はデータベース `day10` で行います（作り方は Day10 の「演習の準備」）。

## 課題1: トラブルシューティング

まず、問題ページの「演習の準備」にあるテーブルとデータを作っておきます。

```sql
CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY,
    department_name VARCHAR(50) NOT NULL,
    location VARCHAR(50)
);

CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    salary NUMERIC(10, 2),
    department_id INTEGER REFERENCES departments (department_id)
);

INSERT INTO departments (department_id, department_name, location) VALUES
(30, 'Sales', 'Tokyo'),
(40, 'IT', 'Osaka');

INSERT INTO employees (employee_id, first_name, last_name, salary, department_id) VALUES
(1, 'Taro', 'Yamada', 6000, 30),
(2, 'Hanako', 'Suzuki', 4500, 30),
(3, 'Ichiro', 'Sato', 7000, 40);
```

### クエリ1の解析と修正

**元のクエリ:**

<!-- sql-check: expect-error syntax error at or near "salary" -->
```sql
SELECT employee_id, first_name last_name, salary
FROM employees
WHERE department_id = 10
ORDER salary DESC;
```

**エラーメッセージ:** `ERROR: syntax error at or near "salary"`（4行目の `salary` の手前がおかしい、という意味）

**エラーの特定:**
1. `ORDER` の後に `BY` がない（構文エラー）。エラーメッセージが指しているのはこちらです。
2. `first_name last_name` の間にカンマがない。**これはエラーになりません。** `first_name last_name` は「`first_name` 列に `last_name` という別名を付ける」（`first_name AS last_name` の `AS` を省略した形）と解釈されるからです。結果の列名が `last_name` なのに中身は名前、という見つけにくい間違いになります。

**修正したクエリ:**
```sql
SELECT employee_id, first_name, last_name, salary
FROM employees
WHERE department_id = 30
ORDER BY salary DESC;
```

> 準備したデータには部門10がないので、確認のため部門30で実行しています（クエリ2を直したあとなら、部門10でも結果が出ます）。

**ベストプラクティス:**
- エラーメッセージの `at or near "…"` を手がかりに、その **手前** を確認する
- 列の別名には `AS` を省略せずに書く（`first_name AS name`）。カンマ忘れと見分けやすくなる
- 実行結果の列名と中身が合っているかも確認する

### クエリ2の解析と修正

**元のクエリ:**

<!-- sql-check: expect-error employees_department_id_fkey -->
```sql
INSERT INTO departments (department_id, department_name, location)
VALUES (10, 'Finance', 'New York');
INSERT INTO employees (employee_id, first_name, last_name, salary, department_id)
VALUES (101, 'John', 'Doe', 5000, 20);
UPDATE employees
SET department_id = 10
WHERE employee_id = 101;
DELETE FROM departments
WHERE department_id = 20;
```

**エラーメッセージ:** `ERROR: insert or update on table "employees" violates foreign key constraint "employees_department_id_fkey"`、`DETAIL: Key (department_id)=(20) is not present in table "departments".`

**エラーの特定:**
- 2つ目の `INSERT` で、存在しない部門20 に従業員を登録しようとしているため、外部キー制約違反になります（制約違反）。
- 最後の `DELETE` で部門20 を消そうとしていることから、本来は「部門20 に入った従業員を部門10 に移し、部門20 をなくす」処理だと分かります。部門20 を先に作っておく必要があります。
- **注意**：1文ずつ確定する設定（自動コミット）で実行すると、エラーの前の **1つ目の `INSERT`（部門10）は成功して残っています**。そのまま修正版を実行すると、今度は部門10 が二重登録になってエラーになります。

**修正したクエリ:**

残ってしまった部門10 を消してから、一連の処理を1つのトランザクションにまとめて実行します。

```sql
-- 失敗したときに残ってしまった部門10を消す
DELETE FROM departments WHERE department_id = 10;

BEGIN;
INSERT INTO departments (department_id, department_name, location)
VALUES (10, 'Finance', 'New York');
-- 従業員を登録する前に、部門20を作っておく
INSERT INTO departments (department_id, department_name, location)
VALUES (20, 'HR', 'Chicago');
INSERT INTO employees (employee_id, first_name, last_name, salary, department_id)
VALUES (101, 'John', 'Doe', 5000, 20);
-- 従業員を部門10に移してから、部門20を消す（先に消すと外部キー制約違反になる）
UPDATE employees
SET department_id = 10
WHERE employee_id = 101;
DELETE FROM departments
WHERE department_id = 20;
COMMIT;
```

**ベストプラクティス:**
- 外部キーでつながったテーブルは、「親（departments）を先に作り、子（employees）を先に消す（または移す）」順番にする
- 関連する複数の更新は `BEGIN` 〜 `COMMIT` で1つのトランザクションにする。途中で失敗したら `ROLLBACK` すれば、中途半端な状態が残らない

### クエリ3の解析と修正

**元のクエリ:**

<!-- sql-check: expect-error must appear in the GROUP BY clause -->
```sql
SELECT e.employee_id, e.first_name, e.last_name, d.department_name
FROM employees e
JOIN departments d ON e.department_id = d.department_id
WHERE salary > 5000
GROUP BY department_name;
```

**エラーメッセージ:** `ERROR: column "e.employee_id" must appear in the GROUP BY clause or be used in an aggregate function`

**エラーの特定:**
`GROUP BY department_name` で部門ごとに1行にまとめようとしていますが、SELECT句には従業員ごとに違う値（`employee_id` など）があります。1つの部門に従業員が何人もいると、どの値を出せばよいか決まらないのでエラーになります。

**修正したクエリ:**

目的によって直し方が変わります。

給与5000より多い従業員の一覧が欲しいなら、`GROUP BY` は不要です。
```sql
SELECT e.employee_id, e.first_name, e.last_name, d.department_name
FROM employees e
JOIN departments d ON e.department_id = d.department_id
WHERE e.salary > 5000
ORDER BY d.department_name, e.employee_id;
```

部門ごとの人数などを知りたいなら、SELECT句を集約関数にします。
```sql
SELECT d.department_name, COUNT(*) AS employee_count, MAX(e.salary) AS max_salary
FROM employees e
JOIN departments d ON e.department_id = d.department_id
WHERE e.salary > 5000
GROUP BY d.department_name
ORDER BY d.department_name;
```

**ベストプラクティス:**
- `GROUP BY` を使うときは、SELECT句の列が「GROUP BY に書いた列」か「集約関数（COUNT, SUM, MAX など）」のどちらかになっているか確認する
- 複数のテーブルを結合するときは、`e.salary` のようにテーブルの別名を付けて書く（どのテーブルの列か分かりやすく、同じ名前の列があってもエラーにならない）

## 課題2: トランザクション管理

### テーブル作成

```sql
-- accountsテーブルの作成
CREATE TABLE accounts (
    id SERIAL PRIMARY KEY,
    account_number VARCHAR(20) UNIQUE NOT NULL,
    owner_name VARCHAR(100) NOT NULL,
    balance NUMERIC(15, 2) NOT NULL CHECK (balance >= 0)
);

-- transactionsテーブルの作成
CREATE TABLE transactions (
    id SERIAL PRIMARY KEY,
    from_account INTEGER NOT NULL REFERENCES accounts(id),
    to_account INTEGER NOT NULL REFERENCES accounts(id),
    amount NUMERIC(15, 2) NOT NULL CHECK (amount > 0),
    transaction_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);

-- サンプルデータの挿入
INSERT INTO accounts (account_number, owner_name, balance)
VALUES
    ('1001-2345-6789', 'Alice Smith', 10000.00),
    ('2002-3456-7890', 'Bob Johnson', 5000.00),
    ('3003-4567-8901', 'Charlie Brown', 2000.00);
```

`balance` に `CHECK (balance >= 0)` を付けているので、もしプログラムの確認が漏れても、残高がマイナスになる更新はデータベースが拒否します（二重の守り）。

### 送金処理のストアドプロシージャ

```sql
CREATE OR REPLACE PROCEDURE transfer_funds(
    p_from_account VARCHAR(20),
    p_to_account VARCHAR(20),
    p_amount NUMERIC(15, 2),
    p_description TEXT DEFAULT NULL
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_from accounts%ROWTYPE;   -- accounts テーブルの1行分を入れる変数
    v_to accounts%ROWTYPE;
    v_transaction_id INTEGER;
BEGIN
    IF p_amount IS NULL OR p_amount <= 0 THEN
        RAISE EXCEPTION '送金額は0より大きい値にしてください（指定された値: %）', p_amount;
    END IF;

    IF p_from_account = p_to_account THEN
        RAISE EXCEPTION '同じ口座への送金はできません';
    END IF;

    -- 2つの口座を、id の小さい順にまとめてロックする。
    -- どの送金でも同じ順番でロックするので、デッドロックが起きない（下の解説を参照）
    PERFORM 1
    FROM accounts
    WHERE account_number IN (p_from_account, p_to_account)
    ORDER BY id
    FOR UPDATE;

    SELECT * INTO v_from FROM accounts WHERE account_number = p_from_account;
    IF NOT FOUND THEN
        RAISE EXCEPTION '送金元口座 % が見つかりません', p_from_account;
    END IF;

    SELECT * INTO v_to FROM accounts WHERE account_number = p_to_account;
    IF NOT FOUND THEN
        RAISE EXCEPTION '送金先口座 % が見つかりません', p_to_account;
    END IF;

    -- ロックを取ったあとで残高を確認する（確認と更新の間に、他の送金に割り込まれない）
    IF v_from.balance < p_amount THEN
        RAISE EXCEPTION '残高不足です（残高: %、送金額: %）', v_from.balance, p_amount;
    END IF;

    UPDATE accounts SET balance = balance - p_amount WHERE id = v_from.id;
    UPDATE accounts SET balance = balance + p_amount WHERE id = v_to.id;

    INSERT INTO transactions (from_account, to_account, amount, description)
    VALUES (v_from.id, v_to.id, p_amount, p_description)
    RETURNING id INTO v_transaction_id;

    RAISE NOTICE '送金が完了しました。取引ID: %', v_transaction_id;
END;
$$;
```

**原子性（全部成功か、全部取り消しか）について**

このプロシージャには `COMMIT` も `ROLLBACK` も書いていません。`CALL` したプロシージャは1つのトランザクションの中で動き、途中で `RAISE EXCEPTION` などのエラーが起きると、それまでの `UPDATE` も含めてすべて取り消されます。これで「送金元から引いたのに、送金先に足されていない」という状態は起きません。

> 元の解答例では、プロシージャの中の `BEGIN … EXCEPTION … END` ブロックで `COMMIT` / `ROLLBACK` を呼んでいました。PostgreSQL では、`EXCEPTION` 付きのブロックの中で `COMMIT` すると `cannot commit while a subtransaction is active` というエラーになります。

### テストケース

**テストケース1: 正常な送金処理**

```sql
CALL transfer_funds('1001-2345-6789', '2002-3456-7890', 1000.00, '正常な送金テスト');

-- Alice が 9000、Bob が 6000 になり、取引が1件記録されている
SELECT account_number, owner_name, balance FROM accounts ORDER BY id;
SELECT * FROM transactions;
```

**テストケース2: 残高不足による送金失敗**

<!-- sql-check: expect-error 残高不足です -->
```sql
-- Charlie の残高は 2000 なので、3000 は送れない
CALL transfer_funds('3003-4567-8901', '1001-2345-6789', 3000.00, '残高不足テスト');
```

`ERROR: 残高不足です（残高: 2000.00、送金額: 3000.00）` と表示されます。残高と取引履歴が変わっていないことを確認します。

```sql
-- 残高はテストケース1のあとのまま、取引も1件のまま
SELECT account_number, owner_name, balance FROM accounts ORDER BY id;
SELECT COUNT(*) AS transaction_count FROM transactions;
```

**テストケース3: 同時実行による競合**

SQLエディタを2つ開き、A・Bと呼びます。それぞれで、上から順に交互に実行します。

<!-- sql-check: skip -->
```sql
-- ① A：トランザクションを始めて、Alice → Charlie に送金する（まだ COMMIT しない）
BEGIN;
CALL transfer_funds('1001-2345-6789', '3003-4567-8901', 500.00, '競合テストA');

-- ② B：逆向きに Charlie → Alice へ送金する
CALL transfer_funds('3003-4567-8901', '1001-2345-6789', 300.00, '競合テストB');
--    → B は「実行中」のまま止まる（A が Alice と Charlie の行をロックしているため）

-- ③ A：確定する
COMMIT;
--    → A のロックが外れた瞬間に、B の送金が実行されて終わる

-- ④ どちらかで確認する：Alice は 9000 - 500 + 300 = 8800、Charlie は 2000 + 500 - 300 = 2200
SELECT account_number, owner_name, balance FROM accounts ORDER BY id;
```

### 同時実行テストの結果分析

- **ロックで待たされる**：A が `FOR UPDATE` で2つの口座の行をロックしているので、同じ口座を使う B は、A が `COMMIT`（または `ROLLBACK`）するまで待ちます。B は A の送金が終わったあとの残高を見て処理するので、どちらの送金も失われません（ロストアップデートが起きない）。
- **デッドロックを防ぐ工夫**：もし「送金元 → 送金先」の順にロックしていたら、A は Alice → Charlie、B は Charlie → Alice の順にロックしようとします。A が Alice を、B が Charlie を取った時点で、お互いが相手の持っている行を待ち続ける「デッドロック」になります（PostgreSQL が検出して片方をエラーにします）。このプロシージャは、どの送金でも **id の小さい順** にロックするので、2つの送金が同じ順番でロックを取りに行き、デッドロックが起きません。
- **待ち時間に注意**：ロックを持ったまま長く待つ（今回の A のように `COMMIT` しない）と、他の処理がすべて止まります。トランザクションは短く保ち、終わったらすぐ確定します。

## 課題3: データ整合性の確保

### テーブル作成と制約の実装

```sql
-- authorsテーブルの作成
CREATE TABLE authors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    birth_year INTEGER CHECK (birth_year > 0),
    nationality VARCHAR(50)
);

-- publishersテーブルの作成
CREATE TABLE publishers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(50)
);

-- booksテーブルの作成
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL, -- タイトルは必須
    author_id INTEGER REFERENCES authors(id),
    publisher_id INTEGER REFERENCES publishers(id),
    publication_year INTEGER CHECK (publication_year > 0),
    price NUMERIC(10, 2) CHECK (price > 0), -- 価格は0より大きい
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0), -- 在庫数は0以上
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- book_price_historyテーブルの作成（価格変更履歴用）
CREATE TABLE book_price_history (
    id SERIAL PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id),
    old_price NUMERIC(10, 2),
    new_price NUMERIC(10, 2),
    change_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    change_user VARCHAR(100) DEFAULT CURRENT_USER
);

-- ordersテーブルの作成
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    order_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL CHECK (status IN ('pending', 'shipped', 'delivered', 'cancelled')), -- ステータスの制約
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- order_itemsテーブルの作成
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    book_id INTEGER NOT NULL REFERENCES books(id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    price NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

### トリガーの実装

```sql
-- 注文作成時に在庫を減少させるトリガー関数
CREATE OR REPLACE FUNCTION decrease_book_stock()
RETURNS TRIGGER AS $$
BEGIN
    -- 在庫の確認と減少
    UPDATE books
    SET stock = stock - NEW.quantity
    WHERE id = NEW.book_id AND stock >= NEW.quantity;
    
    -- 在庫が足りない場合はエラーを発生
    IF NOT FOUND THEN
        RAISE EXCEPTION '書籍ID % の在庫が不足しています', NEW.book_id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_decrease_book_stock
AFTER INSERT ON order_items
FOR EACH ROW
EXECUTE FUNCTION decrease_book_stock();

-- 注文キャンセル時に在庫を元に戻すトリガー関数
CREATE OR REPLACE FUNCTION restore_book_stock()
RETURNS TRIGGER AS $$
BEGIN
    -- 注文がキャンセルされた場合のみ処理
    IF NEW.status = 'cancelled' AND OLD.status != 'cancelled' THEN
        -- 注文に含まれる全ての商品の在庫を元に戻す
        UPDATE books b
        SET stock = b.stock + oi.quantity
        FROM order_items oi
        WHERE oi.order_id = NEW.id AND oi.book_id = b.id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_restore_book_stock
AFTER UPDATE ON orders
FOR EACH ROW
EXECUTE FUNCTION restore_book_stock();

-- 書籍の価格変更を記録するトリガー関数
CREATE OR REPLACE FUNCTION log_book_price_change()
RETURNS TRIGGER AS $$
BEGIN
    -- 価格が変更された場合のみ記録する。
    -- != だと、どちらかが NULL のとき結果が NULL になり「変更なし」扱いになるので、
    -- NULL も比べられる IS DISTINCT FROM を使う
    IF NEW.price IS DISTINCT FROM OLD.price THEN
        INSERT INTO book_price_history (book_id, old_price, new_price)
        VALUES (OLD.id, OLD.price, NEW.price);
    END IF;
    
    -- updated_atを更新
    NEW.updated_at = CURRENT_TIMESTAMP;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_log_book_price_change
BEFORE UPDATE ON books
FOR EACH ROW
EXECUTE FUNCTION log_book_price_change();

-- 注文ステータス更新時にupdated_atを更新するトリガー
CREATE OR REPLACE FUNCTION update_order_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_update_order_timestamp
BEFORE UPDATE ON orders
FOR EACH ROW
EXECUTE FUNCTION update_order_timestamp();
```

### データ整合性検証のためのテストケース

```sql
-- サンプルデータの挿入
INSERT INTO authors (name, birth_year, nationality)
VALUES 
    ('J.K. Rowling', 1965, 'British'),
    ('George Orwell', 1903, 'British'),
    ('Haruki Murakami', 1949, 'Japanese');

INSERT INTO publishers (name, country)
VALUES 
    ('Bloomsbury', 'UK'),
    ('Penguin Books', 'UK'),
    ('Kodansha', 'Japan');

INSERT INTO books (title, author_id, publisher_id, publication_year, price, stock)
VALUES 
    ('Harry Potter and the Philosopher''s Stone', 1, 1, 1997, 15.99, 100),
    ('1984', 2, 2, 1949, 12.50, 50),
    ('Norwegian Wood', 3, 3, 1987, 14.75, 30);

-- テストケース1: 正常な注文処理
INSERT INTO orders (customer_id, status)
VALUES (1, 'pending');

INSERT INTO order_items (order_id, book_id, quantity, price)
VALUES (1, 1, 2, 15.99);

-- 在庫の確認
SELECT id, title, stock FROM books WHERE id = 1;

-- テストケース2: 在庫不足による注文失敗（注文を作る）
INSERT INTO orders (customer_id, status)
VALUES (2, 'pending');
```

<!-- sql-check: expect-error 在庫が不足しています -->
```sql
-- 以下はエラーになるはず（書籍2の在庫は50冊しかない）
INSERT INTO order_items (order_id, book_id, quantity, price)
VALUES (2, 2, 100, 12.50);
```

```sql
-- 書籍2の在庫は50のまま変わっていない
SELECT id, title, stock FROM books WHERE id = 2;

-- テストケース3: 注文キャンセルと在庫の復元
INSERT INTO orders (customer_id, status)
VALUES (3, 'pending');

INSERT INTO order_items (order_id, book_id, quantity, price)
VALUES (3, 3, 5, 14.75);

-- 在庫の確認
SELECT id, title, stock FROM books WHERE id = 3;

-- 注文をキャンセル
UPDATE orders SET status = 'cancelled' WHERE id = 3;

-- 在庫が元に戻ったことを確認
SELECT id, title, stock FROM books WHERE id = 3;

-- テストケース4: 価格変更と履歴記録
UPDATE books SET price = 16.99 WHERE id = 1;

-- 価格変更履歴の確認
SELECT * FROM book_price_history;

```

テストケース5: 制約違反のテスト。それぞれエラーになることを確かめます（1つずつ実行します）。

<!-- sql-check: expect-error violates not-null constraint -->
```sql
-- タイトルなしの書籍を挿入（NOT NULL 制約違反）
INSERT INTO books (author_id, publisher_id, publication_year, price, stock)
VALUES (1, 1, 2000, 19.99, 10);
```

<!-- sql-check: expect-error books_price_check -->
```sql
-- 負の価格の書籍を挿入（CHECK 制約違反）
INSERT INTO books (title, author_id, publisher_id, publication_year, price, stock)
VALUES ('Invalid Book', 1, 1, 2000, -19.99, 10);
```

<!-- sql-check: expect-error books_stock_check -->
```sql
-- 在庫をマイナスにする更新（CHECK 制約違反）
UPDATE books SET stock = -1 WHERE id = 1;
```

<!-- sql-check: expect-error orders_status_check -->
```sql
-- 無効なステータスの注文を作成（CHECK 制約違反）
INSERT INTO orders (customer_id, status)
VALUES (4, 'invalid_status');
```

### テスト結果の分析

上記のテストケースを実行すると、以下のような結果が期待されます：

1. **正常な注文処理**: 注文が作成され、対応する書籍の在庫が減少します。
2. **在庫不足による注文失敗**: 在庫が足りない場合、エラーが発生し、注文項目の挿入が失敗します。
3. **注文キャンセルと在庫の復元**: 注文がキャンセルされると、対応する書籍の在庫が元に戻ります。
4. **価格変更と履歴記録**: 書籍の価格が変更されると、変更履歴がbook_price_historyテーブルに記録されます。
5. **制約違反のテスト**: 制約に違反するデータの挿入や更新は、エラーになります。

これらのテストケースにより、実装した制約とトリガーが正しく機能していることを確認できます。データ整合性が保たれ、ビジネスルールが適切に実装されていることが検証できます。

### 追加の改善点

1. **トランザクション管理の強化**:
   - 複数のテーブルを更新する操作は、トランザクション内で行うべきです。
   - 特に、注文処理と在庫更新は、原子的に行われるべきです。

2. **エラー処理の改善**:
   - より詳細なエラーメッセージを提供することで、問題の診断と解決が容易になります。
   - 特定のエラーに対して、適切な回復処理を実装することも検討すべきです。

3. **監査ログの拡張**:
   - 価格変更だけでなく、在庫変更や注文ステータス変更なども記録することで、より完全な監査証跡を提供できます。

4. **パフォーマンスの最適化**:
   - 大量の注文や在庫更新がある場合、トリガーのパフォーマンスが問題になる可能性があります。
   - バッチ処理や非同期処理の導入を検討すべきです。

5. **ビジネスルールの拡張**:
   - 割引や税金の計算
   - 顧客ごとの購入制限
   - 予約注文と在庫管理の連携
   - 返品処理と在庫の調整

これらの改善点を実装することで、より堅牢で柔軟なシステムを構築できます。
