INSERT INTO account (username, password, first_name, last_name)
SELECT 'hanako', password, 'Hanako', 'Sato' FROM account WHERE username = 'demo'
ON CONFLICT (username) DO NOTHING;

INSERT INTO todo (todo_id, username, todo_title, finished, created_at)
SELECT 'search-day19-' || n, CASE WHEN n = 13 THEN 'hanako' ELSE 'demo' END,
       '買い物19_% ' || n, true, TIMESTAMP '2026-04-01 23:59:59' + (n - 1) * INTERVAL '1 day'
FROM generate_series(1, 13) AS sample(n)
ON CONFLICT (todo_id) DO NOTHING;
