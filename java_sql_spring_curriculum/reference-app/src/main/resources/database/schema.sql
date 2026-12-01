-- ToDoアプリのテーブルを作る（何度実行しても同じ状態になる）
DROP TABLE IF EXISTS todo;
DROP TABLE IF EXISTS account;

CREATE TABLE account (
    account_id  BIGSERIAL    PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    enabled     BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE todo (
    todo_id      BIGSERIAL     PRIMARY KEY,
    account_id   BIGINT        NOT NULL REFERENCES account (account_id),
    title        VARCHAR(100)  NOT NULL,
    description  VARCHAR(1000),
    completed    BOOLEAN       NOT NULL DEFAULT FALSE,
    completed_at TIMESTAMP,
    created_at   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    version      INTEGER       NOT NULL DEFAULT 1
);

CREATE INDEX idx_todo_account_id_completed ON todo (account_id, completed);
