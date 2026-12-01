-- 動作確認用の初期データ
-- ユーザー名 demo / パスワード demo1234
-- パスワードは「{pbkdf2}」＋PBKDF2のハッシュ値で保存する（{pbkdf2} はハッシュの方式を表す）
INSERT INTO account (username, password)
VALUES ('demo', '{pbkdf2}7c283d5b087222cabd10e371c90d8d7de338b1a6fb6de96a442f616a1105d3047e9e0f338942da1c0387be4812a435d9');
