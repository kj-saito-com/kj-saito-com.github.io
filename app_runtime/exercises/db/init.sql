-- DB のコンテナを初めて起動したときに、1回だけ実行される

CREATE TABLE requests (
    request_no   integer PRIMARY KEY,
    item_name    text NOT NULL,
    applicant    text NOT NULL,
    status       text NOT NULL,
    requested_on date NOT NULL
);

-- アプリに付いている bihin/requests.json と同じデータ
INSERT INTO requests (request_no, item_name, applicant, status, requested_on) VALUES
    (1041, '外付けキーボード', '佐藤', '承認待ち', '2026-11-24'),
    (1042, 'モニター（27インチ）', '鈴木', '承認済み', '2026-11-25'),
    (1043, 'ノートPC用スタンド', '高橋', '承認待ち', '2026-11-25'),
    (1044, 'USB-C ハブ', '佐藤', '差し戻し', '2026-11-26'),
    (1045, 'ヘッドセット', '田中', '承認待ち', '2026-11-27'),
    (1046, 'ホワイトボード用マーカー', '鈴木', '承認済み', '2026-11-27'),
    (1047, '延長コード（3m）', '田中', '承認待ち', '2026-11-30'),
    (1048, 'Webカメラ', '高橋', '承認待ち', '2026-12-01');

-- ログイン状態（Day 5 で、セッションの保存先を postgres にしたときに使う）
CREATE TABLE sessions (
    session_id text PRIMARY KEY,
    user_id    text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
