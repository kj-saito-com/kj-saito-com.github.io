#!/bin/sh
# CI 用：Day20 の追加課題の移行手順（migration-day20.sql）を確認する。
# final（Day19）のテーブルにToDoが入った状態から移行し、データが残ること、
# 移行後のテーブルが Day20 の schema.sql で作ったものと同じになることを確かめる。
# 使い方: check_migration_day20.sh <Day20 のアプリ> <final のアプリ>
# 接続先は環境変数 PGHOST / PGUSER / PGPASSWORD / PGDATABASE で指定する。最後に Day20 の schema.sql と data.sql で作り直す。
set -eu
APP="${1:?Day20 のアプリのディレクトリを指定してください}"
FINAL="${2:?final のディレクトリを指定してください}"
P="psql -v ON_ERROR_STOP=1 -q"

describe() {
    psql -At -c "SELECT column_name, data_type, character_maximum_length, is_nullable, column_default
                 FROM information_schema.columns WHERE table_name = 'todo' ORDER BY column_name"
    psql -At -c "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint
                 WHERE conrelid = 'todo'::regclass ORDER BY conname"
    psql -At -c "SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'todo' ORDER BY indexname"
}

$P -f "$FINAL/src/main/resources/database/schema.sql" -f "$FINAL/src/main/resources/database/data.sql"
$P -c "INSERT INTO todo (todo_id, username, todo_title, finished, created_at)
       VALUES ('11111111-1111-1111-1111-111111111111', 'demo', 'Day19のToDo', false, now())"

$P -f "$APP/src/main/resources/database/migration-day20.sql"

rows=$(psql -At -c "SELECT count(*) FROM todo WHERE todo_title = 'Day19のToDo' AND due_date IS NULL")
[ "$rows" = "1" ] || { echo "NG: Day19 のToDoが期限日なしで残っていません（$rows 件）"; exit 1; }
echo "OK  Day19 のToDoが期限日なし（NULL）で残った"

describe > /tmp/migrated20.txt
$P -f "$APP/src/main/resources/database/schema.sql"
describe > /tmp/day20.txt
diff -u /tmp/day20.txt /tmp/migrated20.txt
echo "OK  移行後のテーブルは Day20 の schema.sql と同じ"

$P -f "$APP/src/main/resources/database/schema.sql" -f "$APP/src/main/resources/database/data.sql"
