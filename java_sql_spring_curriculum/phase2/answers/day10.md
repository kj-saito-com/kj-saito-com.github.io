---
layout: default
title: "Day 10: SQLトラブルシューティングとトランザクション管理 - 解答例"
---
# Day 10: SQLトラブルシューティングとトランザクション管理 - 解答例

演習はデータベース `day10` で行います（作り方は Day10 の「演習の準備」）。問題ページでは、課題2を先に行います。

## 課題1: トラブルシューティング

まず、問題ページの課題1の「準備」にあるテーブルとデータを作っておきます。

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

## 課題2: 送金を、2つの接続で観察する

```sql
CREATE TABLE accounts (
    id SERIAL PRIMARY KEY,
    owner_name VARCHAR(100) NOT NULL,
    balance NUMERIC(15, 2) NOT NULL CHECK (balance >= 0)  -- 残高はマイナスにできない
);

INSERT INTO accounts (owner_name, balance) VALUES
('Alice', 10000), ('Bob', 5000), ('Charlie', 2000);
```

### 観察1：途中で失敗したら、どうなるか

<!-- sql-check: expect-error accounts_balance_check -->
```sql
-- ① 送金先に足す
BEGIN;
UPDATE accounts SET balance = balance + 3000 WHERE owner_name = 'Alice';
SELECT owner_name, balance FROM accounts ORDER BY id;

-- ② 送金元から引く
UPDATE accounts SET balance = balance - 3000 WHERE owner_name = 'Charlie';
```

- ①のあと：A では Alice の残高が 13000 と見えます。まだ確定していないので、B で見ると 10000 のままです。
- ②：`new row for relation "accounts" violates check constraint "accounts_balance_check"` というエラーになります。Charlie の残高が -1000 になるので、`CHECK (balance >= 0)` に違反するためです。
- ③：`current transaction is aborted, commands ignored until end of transaction block` というエラーになります。途中でエラーが起きたトランザクションでは、`ROLLBACK` するまで、`SELECT` もできません。
- ④：全員が最初の残高に戻っています（Alice 10000、Bob 5000、Charlie 2000）。

<!-- sql-check: skip ②でエラーになった接続で続けて実行するため -->
```sql
-- ④ 取り消してから、もう一度残高を見る
ROLLBACK;
SELECT owner_name, balance FROM accounts ORDER BY id;
```

### 観察2：読む前に行をロックすると、どうなるか

| 順番 | A | B |
|---|---|---|
| ① | 残高 10000 と出る（Alice の行をロックした） | |
| ② | | 結果が返ってこない（A のロックが外れるのを待っている） |
| ③ | 2つの `UPDATE` ができる | まだ待っている |
| ④ | 確定する（ロックが外れる） | その瞬間に、残高 **2000** と出る |
| ⑤ | | 5000 は送れないので、`ROLLBACK` する |

最後の残高は、Alice 2000、Bob 13000、Charlie 2000 です。

### 観察3：先の送金が取り消されたら、どうなるか

A が `ROLLBACK` した瞬間に、B に残高 **10000** と出ます。A の送金はなかったことになったので、B は 5000 を送れます。最後の残高は、Alice 5000、Bob 5000、Charlie 7000 です。

### 観察4：読む前に行をロックしないと、どうなるか

最初の `SELECT` に `FOR UPDATE` を付けないので、②の B は待たずに、すぐに残高 10000 と出ます。5000 は送れると判断して `UPDATE` すると、`accounts_balance_check` の違反でエラーになります。A が 8000 を送ったあとなので、Alice の残高は、もう 2000 しかないからです。`ROLLBACK` すると、最後の残高は、Alice 2000、Bob 13000、Charlie 2000 です。

### 4つの質問の答え

1. 2つの更新を、1つのトランザクションに入れたからです。途中で失敗したトランザクションは、`ROLLBACK` で **全部** 取り消されます（原子性）。`BEGIN` を付けずに1つずつ実行していたら、Alice に足した 3000 は、その場で確定して残っていました。
2. B の `SELECT … FOR UPDATE` が、同じ行をロックしようとして、A が終わるまで待ったからです。待ったあとで、確定した最新の残高を読むので、A の送金のあとの残高が見えます。これは、分離レベルが初期値の `READ COMMITTED` のときの動きです（`REPEATABLE READ` や `SERIALIZABLE` では、待ったあとにエラーになり、トランザクションを始めからやり直します）。
3. `balance` に付けた `CHECK (balance >= 0)` のおかげです。確かめてから更新するまでの間に、ほかの人が残高を変えるかもしれないので、「確かめてから送る」だけでは足りません。確かめる **前に** ロックすると、自分が終わるまで、ほかの人はその行を変えられません。

4. 観察2の B は、送る前に「2000 しかない」と分かり、自分で送金をやめられました。観察4の B は、「送れる」と判断したあとで、更新して初めてエラーになりました。
   - **ロックが防いだこと**：残高を確かめてから送るまでの間に、ほかの人が残高を変えて、判断が古くなること。
   - **`CHECK` が防いだこと**：判断が古くても、間違った値（マイナスの残高）が保存されること。

   業務の処理では、制約の違反のエラーをそのまま見せるより、先に確かめて「残高が足りません」と伝える方が親切です。一方で、ロックを書き忘れた処理があっても、`CHECK` があれば残高はマイナスになりません。そのため、両方を使うのが基本です。

> `CHECK` で残高を守れたのは、1つの行を見れば分かるルールだからです。「未完了の ToDo は5件まで」のように、いくつもの行を数えるルールではどうなるかは、Day14 で確かめます。

## 発展課題1: 送金のストアドプロシージャ

残高を最初に戻し、送金の履歴のテーブルを作ります。問題ページの準備で作ったテーブルがあっても、このまま実行できるように、先に `transactions` を消しています（`accounts` を参照しているテーブルがあると、`TRUNCATE accounts` はエラーになるため）。

```sql
DROP TABLE IF EXISTS transactions;
TRUNCATE accounts RESTART IDENTITY;
INSERT INTO accounts (owner_name, balance) VALUES
('Alice', 10000), ('Bob', 5000), ('Charlie', 2000);

CREATE TABLE transactions (
    id SERIAL PRIMARY KEY,
    from_account INTEGER NOT NULL REFERENCES accounts(id),
    to_account INTEGER NOT NULL REFERENCES accounts(id),
    amount NUMERIC(15, 2) NOT NULL CHECK (amount > 0),
    transaction_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

### ストアドプロシージャ

持ち主の名前で口座を探すので、この演習では、同じ名前の口座は2つないものとします（実際のシステムでは、口座番号のように重ならない値で探します）。

```sql
CREATE OR REPLACE PROCEDURE transfer_funds(
    p_from VARCHAR(100),
    p_to VARCHAR(100),
    p_amount NUMERIC(15, 2)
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

    IF p_from = p_to THEN
        RAISE EXCEPTION '同じ口座への送金はできません';
    END IF;

    -- 2つの口座を、id の小さい順にまとめてロックする。
    -- どの送金でも同じ順番でロックするので、デッドロックが起きない（下の解説を参照）
    PERFORM 1
    FROM accounts
    WHERE owner_name IN (p_from, p_to)
    ORDER BY id
    FOR UPDATE;

    SELECT * INTO v_from FROM accounts WHERE owner_name = p_from;
    IF NOT FOUND THEN
        RAISE EXCEPTION '送金元口座 % が見つかりません', p_from;
    END IF;

    SELECT * INTO v_to FROM accounts WHERE owner_name = p_to;
    IF NOT FOUND THEN
        RAISE EXCEPTION '送金先口座 % が見つかりません', p_to;
    END IF;

    -- ロックを取ったあとで残高を確認する（確認と更新の間に、他の送金に割り込まれない）
    IF v_from.balance < p_amount THEN
        RAISE EXCEPTION '残高不足です（残高: %、送金額: %）', v_from.balance, p_amount;
    END IF;

    UPDATE accounts SET balance = balance - p_amount WHERE id = v_from.id;
    UPDATE accounts SET balance = balance + p_amount WHERE id = v_to.id;

    INSERT INTO transactions (from_account, to_account, amount)
    VALUES (v_from.id, v_to.id, p_amount)
    RETURNING id INTO v_transaction_id;

    RAISE NOTICE '送金が完了しました。取引ID: %', v_transaction_id;
END;
$$;
```

**原子性（全部成功か、全部取り消しか）について**

このプロシージャには `COMMIT` も `ROLLBACK` も書いていません。`CALL` したプロシージャは1つのトランザクションの中で動き、途中で `RAISE EXCEPTION` などのエラーが起きると、それまでの `UPDATE` も含めてすべて取り消されます。これで「送金元から引いたのに、送金先に足されていない」という状態は起きません。

> プロシージャの中の `BEGIN … EXCEPTION … END` ブロックで `COMMIT` を呼ぶと、PostgreSQL では `cannot commit while a subtransaction is active` というエラーになります。

### テストケース

**テストケース1: 正常な送金処理**

```sql
CALL transfer_funds('Alice', 'Bob', 1000.00);

-- Alice が 9000、Bob が 6000 になり、取引が1件記録されている
SELECT owner_name, balance FROM accounts ORDER BY id;
SELECT * FROM transactions;
```

**テストケース2: 残高不足による送金失敗**

<!-- sql-check: expect-error 残高不足です -->
```sql
-- Charlie の残高は 2000 なので、3000 は送れない
CALL transfer_funds('Charlie', 'Alice', 3000.00);
```

`ERROR: 残高不足です（残高: 2000.00、送金額: 3000.00）` と表示されます。残高と取引履歴が変わっていないことを確認します。

```sql
-- 残高はテストケース1のあとのまま、取引も1件のまま
SELECT owner_name, balance FROM accounts ORDER BY id;
SELECT COUNT(*) AS transaction_count FROM transactions;
```

**テストケース3: 同時実行による競合**

課題2と同じように `psql` を2つ開き、A・Bと呼びます。それぞれで、上から順に交互に実行します。

<!-- sql-check: skip -->
```sql
-- ① A：トランザクションを始めて、Alice → Charlie に送金する（まだ COMMIT しない）
BEGIN;
CALL transfer_funds('Alice', 'Charlie', 500.00);

-- ② B：逆向きに Charlie → Alice へ送金する
CALL transfer_funds('Charlie', 'Alice', 300.00);
--    → B は「実行中」のまま止まる（A が Alice と Charlie の行をロックしているため）

-- ③ A：確定する
COMMIT;
--    → A のロックが外れた瞬間に、B の送金が実行されて終わる

-- ④ どちらかで確認する：Alice は 9000 - 500 + 300 = 8800、Charlie は 2000 + 500 - 300 = 2200
SELECT owner_name, balance FROM accounts ORDER BY id;
```

### 同時実行テストの結果分析

- **ロックで待たされる**：A が `FOR UPDATE` で2つの口座の行をロックしているので、同じ口座を使う B は、A が `COMMIT`（または `ROLLBACK`）するまで待ちます。B は A の送金が終わったあとの残高を見て処理するので、どちらの送金も失われません（ロストアップデートが起きない）。
- **デッドロックを防ぐ工夫**：もし「送金元 → 送金先」の順にロックしていたら、A は Alice → Charlie、B は Charlie → Alice の順にロックしようとします。A が Alice を、B が Charlie を取った時点で、お互いが相手の持っている行を待ち続ける「デッドロック」になります（PostgreSQL が検出して片方をエラーにします）。このプロシージャは、どの送金でも **id の小さい順** にロックするので、2つの送金が同じ順番でロックを取りに行き、デッドロックが起きません。
- **待ち時間に注意**：ロックを持ったまま長く待つ（今回の A のように `COMMIT` しない）と、他の処理がすべて止まります。トランザクションは短く保ち、終わったらすぐ確定します。

## 発展課題2: 制約とトリガーで、データの整合性を守る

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
