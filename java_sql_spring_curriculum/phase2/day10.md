---
layout: default
title: "Day 10: SQLトラブルシューティングとトランザクション管理"
---
# Day 10: SQLトラブルシューティングとトランザクション管理

## 学習の目的と背景

データベースシステムの運用において、問題が発生した際の効果的なトラブルシューティングとトランザクション管理は非常に重要なスキルです。本日の学習では、PostgreSQLにおける一般的な問題の診断・解決方法と、データの整合性を保つためのトランザクション管理について学びます。これらのスキルは、安定したデータベースシステムの運用と保守に不可欠です。

## 学習内容の解説

> ここのSQLとコマンドは、書き方の見本です。**実行しません**（使っているテーブルは、Day6〜9 の `practice` のものとは違います。ユーザーを作るSQLなど、実行すると残るものもあります）。実行するのは「実践課題（演習）」からです。

### 1. SQLトラブルシューティングの基本

#### 一般的なSQLエラーとその解決方法

**構文エラー**

```sql
-- エラー例: FROM のつづりの間違い
SELECT id, name FORM employees;
-- エラーメッセージ: ERROR: syntax error at or near "employees"

-- 修正例
SELECT id, name FROM employees;
```

列の間のカンマを忘れた `SELECT id name FROM employees;` は、**エラーになりません**。`id` 列に `name` という別名を付けた、と解釈されるからです。

**テーブルや列の不存在**

```sql
-- エラー例: 存在しないテーブル
SELECT * FROM employee;
-- エラーメッセージ: ERROR: relation "employee" does not exist

-- 修正例: 正しいテーブル名を使用
SELECT * FROM employees;

-- エラー例: 存在しない列
SELECT employee_id FROM employees;
-- エラーメッセージ: ERROR: column "employee_id" does not exist

-- 修正例: 正しい列名を使用
SELECT id FROM employees;
```

**データ型の不一致**

```sql
-- エラー例: 数値と文字列の比較
SELECT * FROM employees WHERE id = 'abc';
-- エラーメッセージ: ERROR: invalid input syntax for type integer: "abc"

-- 修正例: 適切なデータ型を使用
SELECT * FROM employees WHERE id = 123;
```

**制約違反**

```sql
-- エラー例: 一意制約違反
INSERT INTO employees (id, name) VALUES (1, 'John');
-- エラーメッセージ: ERROR: duplicate key value violates unique constraint "employees_pkey"

-- 修正例: 一意の値を使用
INSERT INTO employees (id, name) VALUES (2, 'John');

-- エラー例: 外部キー制約違反
INSERT INTO tasks (id, employee_id) VALUES (1, 999);
-- エラーメッセージ: ERROR: insert or update on table "tasks" violates foreign key constraint "tasks_employee_id_fkey"

-- 修正例: 存在する従業員IDを使用
INSERT INTO tasks (id, employee_id) VALUES (1, 1);
```

#### パフォーマンス問題の診断

**スロークエリの特定**

A5M2などのSQLクライアントツールでは、クエリの実行時間が表示されます。また、PostgreSQLのスロークエリログを有効にすることで、実行時間が長いクエリを記録できます。

```sql
-- スロークエリログの設定（管理者ユーザーで、1文ずつ実行する）
ALTER SYSTEM SET log_min_duration_statement = 1000; -- 1000ミリ秒以上のクエリをログに記録
SELECT pg_reload_conf();  -- 設定を読み直して反映する
```

**実行計画の分析**

EXPLAINコマンドを使用して、クエリの実行計画を確認できます。

```sql
-- 基本的な実行計画の確認
EXPLAIN
SELECT * FROM employees WHERE department_id = 1;

-- 実際の実行時間も含めた詳細な実行計画
EXPLAIN ANALYZE
SELECT * FROM employees WHERE department_id = 1;
```

実行計画では、以下の点に注目します：
- シーケンシャルスキャンが使用されている場合、インデックスの作成を検討
- 推定行数と実際の行数に大きな差がある場合、統計情報の更新を検討
- 高コストの操作（ソート、ハッシュ結合など）が含まれている場合、クエリの書き換えを検討

**インデックスの確認**

```sql
-- テーブルのインデックスを確認
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'employees';
```

**テーブル統計の確認**

```sql
-- テーブルの統計情報を確認
SELECT schemaname, relname, n_live_tup, n_dead_tup, last_vacuum, last_analyze
FROM pg_stat_user_tables
WHERE relname = 'employees';
```

#### ロック問題の解決

**ロックの確認**

```sql
-- 現在のロック状況を確認
SELECT relation::regclass, mode, granted, pid, pg_blocking_pids(pid) AS blocked_by
FROM pg_locks
WHERE relation IN (
    SELECT oid FROM pg_class WHERE relname = 'employees'
);

-- アクティブなトランザクションを確認
SELECT pid, usename, application_name, client_addr, state, query_start, query
FROM pg_stat_activity
WHERE state != 'idle';
```

**デッドロックの解決**

デッドロックが発生した場合、PostgreSQLは自動的に検出し、一方のトランザクションをロールバックします。デッドロックを防ぐためには：
- トランザクション内でのテーブルアクセス順序を一貫させる
- 長時間のトランザクションを避ける
- 必要に応じてロックレベルを調整する（例：FOR UPDATE句の使用）

**ロックの解除**

問題のあるクエリやトランザクションを終了させることで、ロックを解除できます。

```sql
-- 特定のプロセスを終了する。12345 には pg_stat_activity で調べた pid を入れる
SELECT pg_terminate_backend(12345);
```

### 2. トランザクション管理

#### トランザクションの基本概念

トランザクションは、データベースの状態を変更する一連の操作をまとめたものです。トランザクションは、ACID特性（原子性、一貫性、独立性、耐久性）を持ちます。

- **原子性（Atomicity）**: トランザクションは「全て実行されるか、全く実行されないか」のいずれかです。
- **一貫性（Consistency）**: トランザクションの実行前後で、データベースは一貫した状態を保ちます。
- **独立性（Isolation）**: 複数のトランザクションが同時に実行されても、互いに影響を与えません。
- **耐久性（Durability）**: トランザクションが完了すると、その結果は永続的に保存されます。

#### トランザクションの制御

```sql
-- トランザクションの開始
BEGIN;

-- または
START TRANSACTION;

-- トランザクションのコミット（確定）
COMMIT;

-- トランザクションのロールバック（取り消し）
ROLLBACK;

-- セーブポイントの作成
SAVEPOINT my_savepoint;

-- セーブポイントへのロールバック
ROLLBACK TO my_savepoint;

-- セーブポイントの削除
RELEASE SAVEPOINT my_savepoint;
```

#### トランザクション分離レベル

PostgreSQLでは、以下のトランザクション分離レベルがサポートされています：

- **READ UNCOMMITTED**: PostgreSQLでは、READ COMMITTEDとして扱われます。
- **READ COMMITTED**: コミットされたデータのみを読み取ります（デフォルト）。
- **REPEATABLE READ**: トランザクション内で同じクエリを実行すると、常に同じ結果が返されます。
- **SERIALIZABLE**: トランザクションが順番に実行されたかのように動作します。

```sql
-- 分離レベルは、トランザクションを始めた直後（最初のSELECTなどより前）に指定する
BEGIN;
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
-- 現在のトランザクション分離レベルの確認
SHOW transaction_isolation;
COMMIT;

-- BEGIN と同時に指定することもできる
BEGIN ISOLATION LEVEL SERIALIZABLE;
COMMIT;
```

#### 同時実行制御の問題

**ダーティリード（Dirty Read）**

コミットされていない変更を他のトランザクションが読み取る問題です。PostgreSQLでは、どの分離レベルでも起きません（READ UNCOMMITTEDを指定しても、READ COMMITTEDとして動くため）。

**ノンリピータブルリード（Non-repeatable Read）**

トランザクション内で同じクエリを実行したときに、異なる結果が返される問題です。REPEATABLE READレベル以上で防止されます。

**ファントムリード（Phantom Read）**

トランザクション内で同じ条件のクエリを実行したときに、新しい行が表示される問題です。SQLの標準ではSERIALIZABLEで防ぐものとされていますが、PostgreSQLではREPEATABLE READでも起きません。

**ロストアップデート（Lost Update）**

複数のトランザクションが同じデータを「読んでから、読んだ値をもとに更新」すると、一方の更新が失われる問題です。例えば、2人が同時に残高 1000 を読み、それぞれ 100 を引いた 900 を書き込むと、本当は 800 になるはずが 900 になります。適切なロック（FOR UPDATE句など）を使用することで防止できます。Phase3 のToDoアプリでは、`version` 列を使う「楽観ロック」という別の方法も使います。

```sql
-- FOR UPDATE句の使用例
BEGIN;
SELECT * FROM accounts WHERE id = 1 FOR UPDATE;
-- この行は他のトランザクションからロックされます
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
COMMIT;
```

### 3. データ整合性の確保

#### 制約の活用

**主キー制約**

```sql
-- 主キー制約の作成
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

-- または
ALTER TABLE employees ADD PRIMARY KEY (id);
```

**外部キー制約**

```sql
-- 外部キー制約の作成
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    description TEXT,
    employee_id INTEGER REFERENCES employees(id)
);

-- または
ALTER TABLE tasks ADD CONSTRAINT fk_employee
    FOREIGN KEY (employee_id) REFERENCES employees(id);
```

**一意制約**

```sql
-- 一意制約の作成
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    email VARCHAR(100) UNIQUE
);

-- または
ALTER TABLE employees ADD CONSTRAINT unique_email UNIQUE (email);
```

**CHECK制約**

```sql
-- CHECK制約の作成
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    price NUMERIC(10,2) CHECK (price > 0)
);

-- または
ALTER TABLE products ADD CONSTRAINT check_price CHECK (price > 0);
```

**NOT NULL制約**

```sql
-- NOT NULL制約の作成
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

-- または
ALTER TABLE employees ALTER COLUMN name SET NOT NULL;
```

#### トリガーの活用

トリガーは、特定のイベント（挿入、更新、削除）が発生したときに自動的に実行される関数です。

```sql
-- トリガー関数の作成
CREATE OR REPLACE FUNCTION update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.modified_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- トリガーの作成
CREATE TRIGGER update_employee_modtime
BEFORE UPDATE ON employees
FOR EACH ROW
EXECUTE FUNCTION update_modified_column();
```

#### ストアドプロシージャの活用

ストアドプロシージャは、複数のSQL文をまとめて、データベースの中で実行できる仕組みです。`CALL` で呼び出します。

`CALL` で呼び出したプロシージャは、1つのトランザクションの中で動きます。途中でエラー（`RAISE EXCEPTION` を含む）が起きると、プロシージャの中で行った変更は **すべて取り消されます**。そのため、送金のように「全部成功するか、全部取り消すか」にしたい処理でも、プロシージャの中に `COMMIT` や `ROLLBACK` を書く必要はありません。

> プロシージャの中に `COMMIT` を書くと、`BEGIN` で始めたトランザクションの中から `CALL` したときや、`EXCEPTION` ブロックの中では、`invalid transaction termination` などのエラーになります。初めのうちは、プロシージャの中では `COMMIT` / `ROLLBACK` を使わないようにしましょう。

```sql
-- ストアドプロシージャの作成
CREATE OR REPLACE PROCEDURE transfer_funds(
    sender_id INTEGER,
    receiver_id INTEGER,
    amount NUMERIC
)
LANGUAGE plpgsql
AS $$
BEGIN
    BEGIN
        -- 送金元の残高を減少
        UPDATE accounts SET balance = balance - amount
        WHERE id = sender_id;
        
        -- 送金先の残高を増加
        UPDATE accounts SET balance = balance + amount
        WHERE id = receiver_id;
        
        -- 送金履歴の記録
        INSERT INTO transfers (sender_id, receiver_id, amount, transfer_date)
        VALUES (sender_id, receiver_id, amount, NOW());
    END;
END;
$$;

-- ストアドプロシージャの呼び出し
CALL transfer_funds(1, 2, 100.00);
```

### 4. バックアップと復元

#### バックアップの種類

**論理バックアップ**

pg_dumpコマンドを使用して、データベースの論理的なバックアップを作成できます。

```bash
# データベース全体のバックアップ
pg_dump -h localhost -U username -d dbname -f backup.sql

# 特定のテーブルのバックアップ
pg_dump -h localhost -U username -d dbname -t tablename -f table_backup.sql

# 圧縮バックアップ
pg_dump -h localhost -U username -d dbname | gzip > backup.sql.gz
```

**物理バックアップ**

ファイルシステムレベルでデータベースクラスタをコピーすることで、物理的なバックアップを作成できます。

```bash
# PostgreSQL を止めてから、データディレクトリをコピーする
# （動いたままコピーすると、壊れたバックアップになることがある）
pg_ctl stop -D /var/lib/postgresql/data
cp -r /var/lib/postgresql/data /backup/data
pg_ctl start -D /var/lib/postgresql/data

# または、pg_basebackupコマンドを使用（PostgreSQL を動かしたまま取れる）
pg_basebackup -h localhost -U username -D /backup/data -P -X stream
```

#### 復元の方法

**論理バックアップからの復元**

```bash
# SQLファイルからの復元
psql -h localhost -U username -d dbname -f backup.sql

# 圧縮バックアップからの復元
gunzip -c backup.sql.gz | psql -h localhost -U username -d dbname
```

**物理バックアップからの復元**

1. PostgreSQLサーバーを停止
2. データディレクトリを置き換え
3. PostgreSQLサーバーを起動

```bash
# サーバーの停止
pg_ctl stop -D /var/lib/postgresql/data

# データディレクトリの置き換え
rm -rf /var/lib/postgresql/data
cp -r /backup/data /var/lib/postgresql/data

# サーバーの起動
pg_ctl start -D /var/lib/postgresql/data
```

#### ポイントインタイムリカバリ（PITR）

WAL（Write-Ahead Logging）アーカイブを使用して、特定の時点までデータベースを復元できます。

1. WALアーカイブを有効にする
2. ベースバックアップを作成
3. WALファイルをアーカイブする
4. 復元時に、特定の時点までWALを適用

```
# postgresql.conf の設定例（PostgreSQL 12 以降）
restore_command = 'cp /path/to/archive/%f %p'
recovery_target_time = '2026-01-01 12:00:00'
```

PostgreSQL 12 より前は `recovery.conf` というファイルに書いていましたが、今は `postgresql.conf` に書き、データディレクトリに空のファイル `recovery.signal` を置くことで復元を始めます。

### 5. セキュリティ対策

#### SQLインジェクション対策

SQLインジェクションは、悪意のあるSQLコードをアプリケーションに挿入する攻撃です。

**脆弱なコード例（Java）**

```java
String query = "SELECT * FROM users WHERE username = '" + username + "' AND password = '" + password + "'";
// 攻撃例: username = "admin' --"
```

**対策**

1. プリペアドステートメントの使用

```java
// 説明を簡単にするため、パスワードをそのまま比べている。
// 実際には、パスワードはハッシュ化して保存し、アプリ側で照合する（Phase3 で扱う）
String query = "SELECT * FROM users WHERE username = ? AND password = ?";
PreparedStatement stmt = connection.prepareStatement(query);
stmt.setString(1, username);
stmt.setString(2, password);
```

2. 入力値のバリデーション

```java
if (!username.matches("[a-zA-Z0-9]+")) {
    throw new IllegalArgumentException("Invalid username");
}
```

3. 最小権限の原則

```sql
-- 必要最小限の権限を持つユーザーの作成
CREATE USER app_user WITH PASSWORD 'password';
GRANT SELECT, INSERT, UPDATE, DELETE ON users TO app_user;
```

#### アクセス制御

**ユーザーとロールの管理**

```sql
-- ユーザーの作成
CREATE USER username WITH PASSWORD 'password';

-- ロールの作成
CREATE ROLE read_only;

-- ロールへの権限付与
GRANT SELECT ON ALL TABLES IN SCHEMA public TO read_only;

-- ユーザーへのロール付与
GRANT read_only TO username;
```

**オブジェクトレベルの権限**

```sql
-- テーブルへの権限付与
GRANT SELECT, INSERT ON users TO username;

-- 列レベルの権限付与
GRANT SELECT (id, name) ON users TO username;

-- 権限の取り消し
REVOKE INSERT ON users FROM username;
```

**行レベルのセキュリティ**

```sql
-- 行レベルセキュリティの有効化
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;

-- ポリシーの作成：owner_name 列が、接続しているデータベースユーザー名と同じ行だけ見える
CREATE POLICY user_docs ON documents
    USING (owner_name = current_user);
```

#### データ暗号化

**パスワードのハッシュ化（pgcrypto）**

パスワードは、元に戻せる「暗号化」ではなく、元に戻せない「ハッシュ化」をして保存します。拡張機能 pgcrypto を使うと、データベースの中でハッシュ化できます（Phase3 のToDoアプリでは、データベースではなく Spring Security の機能でハッシュ化します）。

```sql
-- pgcryptoモジュールの有効化
CREATE EXTENSION pgcrypto;

-- パスワードをハッシュ化して保存（gen_salt('bf') は bcrypt 方式）
INSERT INTO users (username, password)
VALUES ('john', crypt('secret', gen_salt('bf')));

-- パスワードの検証
SELECT * FROM users
WHERE username = 'john' AND password = crypt('secret', password);
```

**接続の暗号化**

PostgreSQLでは、SSL/TLS接続を使用してクライアントとサーバー間の通信を暗号化できます。

```
# postgresql.confの設定
ssl = on
ssl_cert_file = 'server.crt'
ssl_key_file = 'server.key'
```

## 実践課題（演習）

### 書いたSQLの保存と提出

始める前に、[Gitによる資産管理](../phase0/git.md)の「毎日の提出の流れ」の 1. のとおり、提出用のリポジトリ（`training` フォルダ）に `day10` ブランチを作ります。その一番上に `day10` フォルダを作り（例：`C:\work\training\day10`）、書いたSQL（例：`kadai1.sql`）と、答えや記録のファイル（例：`notes.md`）は、その中に保存します。終わったら、`training` フォルダで `git add day10` を実行してコミットし、`day10` をプッシュして、プルリクエストを作ります。

### 演習の準備：Day10用のデータベースを作る

Day10 の演習では、Day6〜9 の書籍管理データベースとは別のテーブル（従業員、口座など）を作ります。発展課題2では `books` や `authors` という同じ名前で形の違うテーブルを作るので、**新しいデータベース `day10` を作って、その中で演習します**。

1. 管理者ユーザーの接続（データベース `postgres` か `practice`）で、次のSQLを実行します。

   ```sql
   CREATE DATABASE day10 ENCODING 'UTF8';
   ```

2. Day6 と同じ手順で、データベース名を `day10` にした接続を登録し、つなぎ直します。
3. 課題1で使うテーブルとデータを作ります。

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

### 課題1: トラブルシューティング

以下のSQLクエリに含まれるエラーを特定し、修正してください。**実際に実行して、エラーメッセージを確かめてから** 直しましょう。エラーメッセージには、原因の場所（`at or near "salary"` など）やどの制約に違反したかが書かれています。

**クエリ1:**
```sql
SELECT employee_id, first_name last_name, salary
FROM employees
WHERE department_id = 10
ORDER salary DESC;
```

**クエリ2:**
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

**クエリ3:**
```sql
SELECT e.employee_id, e.first_name, e.last_name, d.department_name
FROM employees e
JOIN departments d ON e.department_id = d.department_id
WHERE salary > 5000
GROUP BY department_name;
```

**要件:**
1. 各クエリのエラーを特定し、エラーの種類（構文エラー、制約違反など）を説明してください。
2. 修正したクエリを作成してください。
3. エラーを防ぐためのベストプラクティスを提案してください。

### 課題2: 送金を、2つの接続で観察する

送金は、「送金元の残高を減らす」「送金先の残高を増やす」の2つの更新でできています。片方だけ更新されたり、残高が足りないのに送れたりすると困ります。それをデータベースがどう防ぐのかを、SQL を1つずつ実行して観察します。ここで見る行ロックは、Day18 で ToDo アプリに使います。

**準備**

この課題では、A5:SQL Mk-2 ではなく **`psql` を2つ** 使います。`psql` は、SQL を1つずつ打って実行する、PostgreSQL 付属のツールです（「開発環境の準備」の4節「PostgreSQLを入れる」で一度使っています）。A5:SQL Mk-2 は、トランザクションをメニューから操作する作りで、`BEGIN` や `ROLLBACK` を SQL として実行すると、途中でエラーになったあとに取り消せないことがあるためです。

1. `psql` を2つ開いて、どちらも `day10` データベースにつなぎます。この2つを A・B と呼び、別の利用者に見立てます。
   - **Windows**：スタートメニューの「SQL Shell (psql)」を開きます。`Server`・`Port`・`Username` は何も打たずに Enter を押し、`Database` だけ `day10` と打ちます。最後に `postgres` ユーザーのパスワードを打ちます（打っても画面には出ません）。これをもう一度行い、2つ目の画面を開きます。
   - **Mac**：Postgres.app の画面で `day10` をダブルクリックします。これを2回行います。

   `day10=#` と表示されれば、SQL を打てます。貼り付けるときは、`--` で始まる説明の行は貼らなくてかまいません。

2. A で、口座のテーブルを作ります。

   ```sql
   CREATE TABLE accounts (
       id SERIAL PRIMARY KEY,
       owner_name VARCHAR(100) NOT NULL,
       balance NUMERIC(15, 2) NOT NULL CHECK (balance >= 0)
   );

   INSERT INTO accounts (owner_name, balance) VALUES
   ('Alice', 10000), ('Bob', 5000), ('Charlie', 2000);
   ```

   `CHECK (balance >= 0)` は、残高をマイナスにできないようにする制約です。

3. 次の表を、記録用のファイルに写します。**各観察を動かす前に、「予想」を埋めます。** 予想が外れていてもかまいません。

   | 観察 | 確かめること | 予想 | 実際の結果 |
   |---|---|---|---|
   | 1 | ④のあと、Alice の残高はいくらか | | |
   | 2 | ②の B の結果は、いつ返ってくるか。残高はいくらと出るか | | |
   | 3 | A が取り消したとき、B の残高はいくらと出るか | | |
   | 4 | `FOR UPDATE` を付けないと、②の B の残高はいくらと出るか。B の送金はどうなるか | | |

分離レベルは変えずに、初期値の `READ COMMITTED` のまま行います。トランザクションの途中かどうかは、`psql` の行の先頭の表示で分かります。

| 表示 | 意味 |
|---|---|
| `day10=#` | トランザクションの外にいる |
| `day10=*#` | トランザクションの途中（まだ確定していない） |
| `day10=!#` | トランザクションの途中でエラーになった（`ROLLBACK;` するまで、ほかの SQL は実行できない） |

**観察1：途中で失敗したら、どうなるか**

Charlie（残高 2000）から Alice に、3000 を送ります。A だけを使い、①から順に実行してください。②と③はエラーになります。エラーメッセージも記録します（パソコンの設定によって、英語か日本語で出ます）。

```sql
-- ① 送金先に足す
BEGIN;
UPDATE accounts SET balance = balance + 3000 WHERE owner_name = 'Alice';
SELECT owner_name, balance FROM accounts ORDER BY id;

-- ② 送金元から引く
UPDATE accounts SET balance = balance - 3000 WHERE owner_name = 'Charlie';

-- ③ 今の残高を見る
SELECT owner_name, balance FROM accounts ORDER BY id;

-- ④ 取り消してから、もう一度残高を見る
ROLLBACK;
SELECT owner_name, balance FROM accounts ORDER BY id;
```

**観察2：同じ口座から、同時に送ろうとしたら、どうなるか**

Alice（残高 10000）から、A が Bob に 8000 を、B が Charlie に 5000 を、同時に送ろうとしています。どちらも、先に残高を確かめてから送ります。①から順に、A と B で交互に実行してください。

```sql
-- ① A：Alice の行をロックして、残高を確かめる
BEGIN;
SELECT balance FROM accounts WHERE owner_name = 'Alice' FOR UPDATE;

-- ② B：同じように、Alice の行をロックして、残高を確かめる
BEGIN;
SELECT balance FROM accounts WHERE owner_name = 'Alice' FOR UPDATE;

-- ③ A：Bob に 8000 を送る（まだ確定しない）
UPDATE accounts SET balance = balance - 8000 WHERE owner_name = 'Alice';
UPDATE accounts SET balance = balance + 8000 WHERE owner_name = 'Bob';

-- ④ A：確定する
COMMIT;
```

⑤ B に出た残高を見て、Charlie に 5000 を送ってよいかを判断します。送れないなら `ROLLBACK;`、送れるなら次の2つの `UPDATE` と `COMMIT;` を、B で実行します。

```sql
UPDATE accounts SET balance = balance - 5000 WHERE owner_name = 'Alice';
UPDATE accounts SET balance = balance + 5000 WHERE owner_name = 'Charlie';
```

**観察3：先の送金が取り消されたら、どうなるか**

残高を最初に戻してから（下の SQL）、観察2をもう一度行います。今度は、④で A が `COMMIT;` の代わりに `ROLLBACK;` を実行します。⑤の判断が変わるかを見てください。

```sql
TRUNCATE accounts RESTART IDENTITY;
INSERT INTO accounts (owner_name, balance) VALUES
('Alice', 10000), ('Bob', 5000), ('Charlie', 2000);
```

**観察4：ロックしなかったら、どうなるか**

もう一度、残高を最初に戻します。今度は、①と②の `SELECT` から `FOR UPDATE` を外し、④は `COMMIT;` にします。⑤では、**②で B に出た残高だけを見て** 判断し、送れると思ったら `UPDATE` を実行してください。エラーになったら `ROLLBACK;` を実行します。

**完了の条件**

- 4つの観察の、予想と実際の結果が書いてある
- 最後に、どの接続にもトランザクションが残っていない（A も B も、表示が `day10=#` に戻っている）
- 次の3つに、観察した結果を使って答えてある
  1. 観察1で、Alice の残高が増えたままにならなかったのは、なぜですか。
  2. 観察2で、B が A の送金のあとの残高を見られたのは、なぜですか。
  3. 観察4で、残高がマイナスにならなかったのは、何のおかげですか。「残高を確かめてから送る」だけでは足りないのは、なぜですか。

### 発展課題1: 送金のストアドプロシージャ（任意）

> ここから先は、時間に余裕がある人向けです。Phase3 の ToDo アプリでは、ストアドプロシージャもトリガーも使いません（業務の処理は Java で書きます）。配属先でデータベースの中に処理があるシステムを担当するときに、戻ってきて取り組んでもかまいません。

課題2の送金を、口座の持ち主の名前と金額を渡すと動くストアドプロシージャにしてください。

**始める前に**、課題2の続きの残高のままだと、解答例と結果が変わります。`psql` で残高を最初に戻してから、履歴のテーブルを作ってください。

```sql
TRUNCATE accounts RESTART IDENTITY;
INSERT INTO accounts (owner_name, balance) VALUES
('Alice', 10000), ('Bob', 5000), ('Charlie', 2000);
```

**要件:**
1. 送金の履歴のテーブル `transactions`（id, from_account, to_account, amount, transaction_date）を作ります。`from_account` と `to_account` は、`accounts.id` を参照します。
2. ストアドプロシージャは、次の条件を満たすようにします。
   - 送金元の残高が不足している場合は、エラーにする（残高と履歴は変わらない）
   - 送金できたら、履歴を1件記録する
3. 正常な送金、残高不足の送金、逆向きの同時の送金（Alice → Charlie と Charlie → Alice）を試してください。

### 発展課題2: 制約とトリガーで、データの整合性を守る（任意）

書籍管理システムのデータ整合性を確保するための制約とトリガーを実装してください。

**要件:**
1. 以下のテーブルを作成してください：
   - books: id, title, author_id, publisher_id, publication_year, price, stock
   - authors: id, name, birth_year, nationality
   - publishers: id, name, country
   - orders: id, customer_id, order_date, status
   - order_items: id, order_id, book_id, quantity, price

2. 以下の制約を実装してください：
   - 書籍のタイトルは必須
   - 書籍の価格は0より大きい
   - 書籍の在庫数は0以上
   - 注文のステータスは'pending', 'shipped', 'delivered', 'cancelled'のいずれか

3. 以下のトリガーを実装してください：
   - 注文が作成されたとき、対応する書籍の在庫を減少させる
   - 注文がキャンセルされたとき、対応する書籍の在庫を元に戻す
   - 書籍の価格が変更されたとき、変更履歴を記録する

4. データ整合性を検証するためのテストケースを作成してください。

## 解説と補足

### トラブルシューティングのアプローチ

SQLのトラブルシューティングでは、以下のアプローチが効果的です：

1. **エラーメッセージの確認**: PostgreSQLのエラーメッセージは詳細で、問題の特定に役立ちます。
2. **段階的な検証**: 複雑なクエリは、より小さな部分に分解して検証します。
3. **実行計画の分析**: パフォーマンス問題の場合、EXPLAINコマンドを使用して実行計画を分析します。
4. **テスト環境での再現**: 本番環境での問題を、テスト環境で再現して安全に検証します。
5. **ログの確認**: PostgreSQLのログファイルには、エラーや警告が記録されています。

### トランザクション設計のベストプラクティス

1. **トランザクションの範囲を最小限に**: 長時間のトランザクションはロックの競合を引き起こす可能性があります。
2. **適切な分離レベルの選択**: 要件に応じて、適切なトランザクション分離レベルを選択します。
3. **デッドロックの回避**: テーブルへのアクセス順序を一貫させることで、デッドロックを回避します。
4. **エラー処理の実装**: トランザクション内でのエラーを適切に処理し、必要に応じてロールバックします。
5. **セーブポイントの活用**: 長いトランザクション内で、部分的なロールバックが必要な場合はセーブポイントを使用します。

### データ整合性確保のための多層防御

データ整合性を確保するためには、複数の層での対策が効果的です：

1. **アプリケーション層**: 入力値のバリデーションと適切なエラー処理
2. **データベース層**: 制約、トリガー、ストアドプロシージャの活用
3. **トランザクション管理**: 適切なトランザクション境界と分離レベルの設定
4. **バックアップと復元**: 定期的なバックアップと復元手順の確立
5. **監視とアラート**: 異常の早期検出と対応

### A5M2でのトラブルシューティング機能

A5M2などのSQLクライアントツールでは、以下の機能を活用してトラブルシューティングを行えます：

1. **SQLエディタ**: 構文ハイライトとエラー表示
2. **実行計画ビューア**: クエリの実行計画を視覚的に表示
3. **テーブル構造ビューア**: テーブルの構造と制約を確認
4. **データビューア**: クエリ結果を表形式で表示
5. **ログビューア**: データベースログを表示
6. **トランザクション制御**: トランザクションの開始、コミット、ロールバックを制御

## 実務での活用シーン

### トラブルシューティングの実務シーン

1. **本番環境でのパフォーマンス低下**
   - スロークエリの特定と最適化
   - インデックスの追加や再構築
   - 統計情報の更新

2. **アプリケーションエラーの調査**
   - SQLエラーの特定と修正
   - データ整合性の問題の解決
   - 接続問題の診断

3. **ロック競合の解決**
   - ブロッキングプロセスの特定と終了
   - トランザクション設計の見直し
   - 分離レベルの調整

4. **データ移行中の問題**
   - 制約違反の解決
   - データ型の不一致の修正
   - 大量データ処理のパフォーマンス最適化

### トランザクション管理の実務シーン

1. **金融取引システム**
   - 口座間送金処理
   - 複数の更新を原子的に実行
   - 整合性を保ちながらの並行処理

2. **在庫管理システム**
   - 在庫の減少と注文処理の同期
   - 在庫不足の検出と処理
   - 複数ユーザーからの同時アクセス管理

3. **予約システム**
   - 空席状況の確認と予約の同期
   - 二重予約の防止
   - キャンセル処理と在庫の復元

4. **マスターデータ管理**
   - 関連テーブル間の整合性維持
   - 履歴管理と変更追跡
   - バッチ処理での一括更新

### データ整合性確保の実務シーン

1. **顧客情報管理システム**
   - 個人情報の整合性確保
   - 重複データの防止
   - データ品質の維持

2. **会計システム**
   - 仕訳の整合性確保（借方と貸方の一致）
   - 会計期間の締め処理
   - 監査証跡の維持

3. **製造管理システム**
   - 部品表（BOM）の整合性確保
   - 製造指示と在庫の同期
   - 品質データの追跡

4. **コンテンツ管理システム**
   - バージョン管理と変更履歴
   - 関連コンテンツ間の整合性
   - 公開状態の管理
