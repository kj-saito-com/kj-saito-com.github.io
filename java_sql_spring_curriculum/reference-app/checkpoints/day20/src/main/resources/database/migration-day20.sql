-- Day20 追加課題：todo テーブルに期限日の列を足す。今までのToDoは消さずに残す。
-- 期限日は空でもよい列なので、既存の行は NULL（期限なし）になり、そのまま足せる。
ALTER TABLE todo ADD COLUMN due_date DATE;
