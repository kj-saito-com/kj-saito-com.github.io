-- 完成形（Day19まで）に、Day20 の追加課題（期限日）を足したテーブル。何度実行しても同じ状態になる。
DROP TABLE IF EXISTS todo;
DROP TABLE IF EXISTS account;

CREATE TABLE account (
    username    VARCHAR(128) PRIMARY KEY,
    password    VARCHAR(124) NOT NULL,
    first_name  VARCHAR(128) NOT NULL,
    last_name   VARCHAR(128) NOT NULL
);

CREATE TABLE todo (
    todo_id          VARCHAR(36)   PRIMARY KEY,
    username         VARCHAR(128)  NOT NULL REFERENCES account (username),
    todo_title       VARCHAR(30)   NOT NULL,
    todo_description VARCHAR(1000),
    finished         BOOLEAN       NOT NULL,
    created_at       TIMESTAMP     NOT NULL,
    version          INTEGER       NOT NULL DEFAULT 1,
    due_date         DATE
);

CREATE INDEX idx_todo_username_finished ON todo (username, finished);
