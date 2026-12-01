-- 1周目（Day12〜16）のテーブル。何度実行しても同じ状態になる。
DROP TABLE IF EXISTS todo;
DROP TABLE IF EXISTS account;

-- Day12：Todoチュートリアルと同じ todo テーブル（NOT NULL 制約は教材で追加）
CREATE TABLE todo (
    todo_id    VARCHAR(36) PRIMARY KEY,
    todo_title VARCHAR(30) NOT NULL,
    finished   BOOLEAN     NOT NULL,
    created_at TIMESTAMP   NOT NULL
);

-- Day16：セキュリティチュートリアルと同じ account テーブル
CREATE TABLE account (
    username   VARCHAR(128) PRIMARY KEY,
    password   VARCHAR(124) NOT NULL,
    first_name VARCHAR(128) NOT NULL,
    last_name  VARCHAR(128) NOT NULL
);
