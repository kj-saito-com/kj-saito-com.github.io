-- 動作確認用の初期データ（セキュリティチュートリアルと同じ）
-- ユーザー名 demo / パスワード demo
-- パスワードは「{pbkdf2}」＋PBKDF2のハッシュ値で保存する（{pbkdf2} はハッシュの方式を表す）
INSERT INTO account (username, password, first_name, last_name)
VALUES ('demo', '{pbkdf2}6d9b8764c4873286f2334f50814c2aa8e396b46d85afaeb12d4120dfae7c2837943c0fdc1e0d83d307ac28f9f5a4d8df', 'Taro', 'Yamada');
