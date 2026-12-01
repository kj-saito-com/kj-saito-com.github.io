-- Day12：Todoチュートリアルと同じ todo テーブル。何度実行しても同じ状態になる
DROP TABLE IF EXISTS todo;

CREATE TABLE todo (
    todo_id    VARCHAR(36) PRIMARY KEY,
    todo_title VARCHAR(30) NOT NULL,
    finished   BOOLEAN     NOT NULL,
    created_at TIMESTAMP   NOT NULL
);
