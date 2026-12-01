-- 動作確認用の初期データ
-- ユーザー名 demo / パスワード demo1234
-- パスワードは「{bcrypt}」＋BCryptのハッシュ値で保存する（{bcrypt} はハッシュの方式を表す）
INSERT INTO account (username, password)
VALUES ('demo', '{bcrypt}$2a$10$H8uCE9I9z.pMzvieMP6o7eMalBOPVQFGwanCMQiB6jbtKxsHG0Wp2');
