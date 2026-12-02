#!/bin/sh
# CI 用：Day17 の移行手順（migration-day17.sql）を確認する。
# 1周目のテーブルにToDoが入った状態から移行し、データが引き継がれること、
# 移行後のテーブルが final の schema.sql で作ったものと同じになることを確かめる。
# 接続先は環境変数 PGHOST / PGUSER / PGPASSWORD / PGDATABASE で指定する。
set -eu
R="${1:?reference-app のディレクトリを指定してください}"
P="psql -v ON_ERROR_STOP=1 -q"

describe() {
    psql -At -c "SELECT column_name, data_type, character_maximum_length, is_nullable, column_default
                 FROM information_schema.columns WHERE table_name = 'todo' ORDER BY column_name"
    psql -At -c "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint
                 WHERE conrelid = 'todo'::regclass ORDER BY conname"
    psql -At -c "SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'todo' ORDER BY indexname"
}

# 1周目の状態を作り、ToDoを2件入れる
$P -f "$R/round1/src/main/resources/database/schema.sql" -f "$R/round1/src/main/resources/database/data.sql"
$P -c "INSERT INTO todo VALUES
         ('11111111-1111-1111-1111-111111111111', '1周目のToDo', false, now()),
         ('22222222-2222-2222-2222-222222222222', '完了済み', true, now())"

# 移行する
$P -f "$R/final/src/main/resources/database/migration-day17.sql"

# データが引き継がれ、demo のものになっていること
rows=$(psql -At -c "SELECT count(*) FROM todo WHERE username = 'demo' AND version = 1")
[ "$rows" = "2" ] || { echo "NG: 引き継いだToDoが2件ではありません（$rows 件）"; exit 1; }
echo "OK  1周目のToDo 2件が demo のものとして引き継がれた"

# テーブルの形が final の schema.sql と同じこと
describe > /tmp/migrated.txt
$P -f "$R/final/src/main/resources/database/schema.sql"
describe > /tmp/final.txt
diff -u /tmp/final.txt /tmp/migrated.txt
echo "OK  移行後のテーブルは final の schema.sql と同じ"
