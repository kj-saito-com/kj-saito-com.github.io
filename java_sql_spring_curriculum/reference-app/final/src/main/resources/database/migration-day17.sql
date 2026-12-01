-- Day17：1周目（round1）の todo テーブルを、2周目の形に変える。
-- 1周目で作ったToDoは消さずに引き継ぐ。持ち主が決まっていないので、初期アカウント demo のものにする。
-- 1つのトランザクションにまとめ、途中で失敗したら何も変わらないようにする。
BEGIN;

-- ① 持ち主の列を足す。この時点では NOT NULL を付けない（既存の行は値が空なので、付けると失敗する）
ALTER TABLE todo ADD COLUMN username VARCHAR(128);

-- ② 既存の行の持ち主を demo にする
UPDATE todo SET username = 'demo' WHERE username IS NULL;

-- ③ 全部の行に値が入ったので、NOT NULL と外部キーを付ける
ALTER TABLE todo ALTER COLUMN username SET NOT NULL;
ALTER TABLE todo ADD CONSTRAINT todo_username_fkey FOREIGN KEY (username) REFERENCES account (username);

-- ④ 説明の列を足す（空でもよい列なので、そのまま足せる）
ALTER TABLE todo ADD COLUMN todo_description VARCHAR(1000);

-- ⑤ 楽観ロック用のバージョン番号の列を足す。DEFAULT 1 があるので、既存の行には 1 が入る
ALTER TABLE todo ADD COLUMN version INTEGER NOT NULL DEFAULT 1;

-- ⑥ 「自分の未完了のToDoを数える」検索を速くするインデックス
CREATE INDEX idx_todo_username_finished ON todo (username, finished);

COMMIT;
