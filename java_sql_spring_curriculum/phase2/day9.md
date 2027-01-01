---
layout: default
title: "Day 9: SQLパフォーマンスチューニングの実践"
---
# Day 9: SQLパフォーマンスチューニングの実践

[元の表とデータを見る（Day 7〜9 共通）](#書籍管理のテーブル構成)

## 学習の目的と背景

架空の書店のシステムを担当しているあなたに、同僚が相談に来ました。

> 書籍の一覧画面が、開くたびに待たされるんです。SQL を見たら、`WHERE b.price > 30` で絞り込んでいました。`price` にインデックスを足せば、速くなるんじゃないですか？

書籍は約20万冊あります。**インデックス** は、本の巻末の索引のように、値から行の場所をすぐ引けるようにする仕組みです。

**先に考える**：足すかどうかを答える前に、何を確かめますか。同僚に聞くことと、自分で調べることを、手元のメモに書いてください。思い付いた分だけでかまいません。

<details markdown="1">
<summary>書いたら開く（同僚の答えと、自分で調べたこと）</summary>

**同僚に聞いたこと（画面の用途と仕様）**

> お店のスタッフが、30ドルより高い書籍を探す画面です。タイトル順に、1ページに20件ずつ、書名・出版社名・著者名を出します。

**自分が利用記録で確かめたこと**

- 一覧の検索：1日1万回
- 書籍の登録・更新：1日100件

画面の仕様も回数も、この日の課題のための仮定です。どこに時間がかかっているかは、まだ分かりません。課題1で、実行計画を取って調べます。

</details>

今日は、データベースがクエリをどう実行するかを表す **実行計画** を読みます。終わったときに、「速くなりそう」ではなく、実行計画を根拠にして、直し方を選べるようになるのが目標です。

{% include book-tables.md %}

## 準備

### 書いたSQLの保存と提出

Day6 と同じように、`day09` ブランチを作り、書いたSQLと記録は、提出用のリポジトリの `day09` フォルダに保存して提出します。

### 演習の準備：データを大量に増やす

インデックスの効果は、データが少ないと確かめられません。数十行しかないテーブルでは、PostgreSQLは「インデックスを使うより全部読んだ方が速い」と判断するからです。そこで、書籍を約20万冊に増やしてから演習を行います。

1. [books-sample.sql](books-sample.sql) を `practice` データベースで実行します（Day7・Day8と同じサンプルデータに戻します）。
2. 続けて [books-bulk.sql](books-bulk.sql) を実行します。出版社100社・著者約5,000人・書籍約20万冊になります。数十秒かかることがあります。

**用語解説：EXPLAIN と EXPLAIN ANALYZE**
`EXPLAIN` はSQLを **実行せずに**、「どう実行するつもりか（実行計画）」を表示します。`EXPLAIN ANALYZE` は **実際に実行して**、計画と一緒にかかった時間や行数を表示します。`EXPLAIN ANALYZE` を `UPDATE` や `DELETE` に付けると本当にデータが変わるので注意してください。

## 学習内容の解説

> ここのSQLは、書き方の見本です。**実行しません**。とくに2節「インデックスの活用」の `CREATE INDEX` を先に実行すると、課題1で「インデックスを足す前」の実行計画を取れなくなります。インデックスを作るのは、課題1の手順2です。先に作ってしまったときは、`DROP INDEX idx_books_price;` で消してから課題1に進みます。

全部を覚えてから課題に進む必要はありません。1節と2節を先に読み、ほかの節は、課題で必要になったら戻ってきてください。

| 課題 | 主に使う節 |
|---|---|
| 課題1「実行計画の分析」 | 1節「パフォーマンスチューニングの基本」、2節「インデックスの活用」、「解説と補足」の「実行計画の読み方」（課題1を終えてから読む） |
| 課題2「クエリの最適化」 | 2節「インデックスの活用」、4節「クエリの最適化テクニック」 |
| 課題3「一覧の改善を同僚に提案する」 | 2節「インデックスの活用」の「インデックスの選択基準」（3節「テーブル設計とデータ型の最適化」は、任意の検討をするときだけ） |
| 配属先で、サーバーの設定や遅いクエリを調べるとき | 5節「データベース設定の最適化」、6節「モニタリングとトラブルシューティング」 |

### 1. パフォーマンスチューニングの基本

#### クエリの実行計画を理解する

PostgreSQLでは、EXPLAINコマンドを使用してクエリの実行計画を確認できます。

```sql
-- 基本的な実行計画の確認
EXPLAIN
SELECT * FROM books WHERE price > 50;

-- 実際の実行時間も含めた詳細な実行計画
EXPLAIN ANALYZE
SELECT * FROM books WHERE price > 50;
```

実行計画には以下の情報が含まれます：

- **スキャン方法**: シーケンシャルスキャン、インデックススキャン、ビットマップスキャンなど
- **結合方法**: ネステッドループ結合、ハッシュ結合、マージ結合など
- **コスト推定**: 起動コストと総コスト
- **行数推定**: 各ステップで処理される行数の推定値
- **実際の実行時間**: EXPLAIN ANALYZEを使用した場合のみ

#### コストモデルの理解

PostgreSQLのクエリプランナーは、各操作のコストを推定して最適な実行計画を選択します。コストは以下の要素に基づいて計算されます：

- **ディスクI/O**: ページの読み取りと書き込み
- **CPU処理**: 行の処理、比較、計算など
- **メモリ使用**: ソート、ハッシュテーブルなどの一時データ構造

コストの単位は任意ですが、一般的にはシーケンシャルページ読み取りのコストを基準としています。

### 2. インデックスの活用

#### インデックスの種類

PostgreSQLでは以下の種類のインデックスがサポートされています：

- **B-tree**: 最も一般的なインデックス。等価比較、範囲検索、ソートに適しています。
- **Hash**: 等価比較のみに適しています。
- **GiST**: 地理データや全文検索など、複雑なデータ型に適しています。
- **SP-GiST**: 非バランス型のディスク上のデータ構造を実装しています。
- **GIN**: 複合値（配列など）に適しています。
- **BRIN**: 大きなテーブルの物理的に近接した値に適しています。

#### インデックスの作成と管理

次のSQLは見本です。ここでは実行しません（`idx_books_price` は、課題1の手順2で作ります）。

```sql
-- 基本的なインデックスの作成
CREATE INDEX idx_books_price ON books(price);

-- 複合インデックスの作成
CREATE INDEX idx_books_publisher_year ON books(publisher_id, publication_year);

-- ユニークインデックスの作成（同じ値を2回入れられなくなる。
-- books.isbn には UNIQUE 制約があり、同じ働きのインデックスが自動で作られているので、ここでは別の例として書いている）
CREATE UNIQUE INDEX idx_publishers_email ON publishers(email);

-- インデックスの再構築（大量の更新・削除のあとで、インデックスが膨らんだときなど）
REINDEX INDEX idx_books_price;

-- インデックスの削除
DROP INDEX idx_books_price;
```

#### インデックスの選択基準

- **カーディナリティ**: 列の異なる値の数。カーディナリティが高い列（例：主キー）はインデックスに適しています。
- **選択性**: クエリで選択される行の割合。選択性が低い（少数の行が選択される）場合はインデックスが効果的です。
- **更新頻度**: 頻繁に更新される列はインデックスのオーバーヘッドが大きくなります。
- **クエリパターン**: WHERE句、JOIN条件、ORDER BY句で使用される列はインデックスの候補です。

### 3. テーブル設計とデータ型の最適化

#### 正規化と非正規化

- **正規化**: データの冗長性を減らし、整合性を向上させます。複雑なJOINが必要になる場合があります。
- **非正規化**: パフォーマンスのためにデータを複製します。データの整合性を維持するための追加の労力が必要です。

#### 適切なデータ型の選択

- **整数型**: 可能な限り小さい整数型（SMALLINT, INTEGER, BIGINT）を選択します。
- **文字列型**: 固定長の場合はCHAR、可変長の場合はVARCHAR、大きなテキストの場合はTEXTを使用します。
- **日付と時刻**: DATE, TIME, TIMESTAMP, INTERVALなど、適切な型を選択します。
- **特殊データ型**: JSON, JSONB, XML, 配列型など、データの性質に合わせて選択します。

#### パーティショニング

大きなテーブルをより小さな物理的な「パーティション」に分割することで、パフォーマンスを向上させることができます。

```sql
-- パーティションテーブルの作成
CREATE TABLE sales (
    id SERIAL,
    sale_date DATE,
    amount DECIMAL(10,2)
) PARTITION BY RANGE (sale_date);

-- パーティションの作成
CREATE TABLE sales_2023 PARTITION OF sales
    FOR VALUES FROM ('2023-01-01') TO ('2024-01-01');

CREATE TABLE sales_2024 PARTITION OF sales
    FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
```

### 4. クエリの最適化テクニック

#### WHERE句の最適化

- **インデックス列の使用**: WHERE句でインデックス列を使用します。
- **関数の回避**: インデックス列に関数を適用すると、インデックスが使用されなくなる場合があります。
- **LIKE演算子の注意点**: 前方一致（'abc%'）はインデックスを使用できますが、後方一致（'%abc'）や中間一致（'%abc%'）は普通のインデックスでは使用できません（中間一致には、PostgreSQL の拡張機能 `pg_trgm` を入れて作る GIN インデックスを使います）。また、データベースの照合順序が `C` 以外（日本語版 Windows でインストールした場合など）では、前方一致に使うインデックスに `text_pattern_ops` を付ける必要があります（例：`CREATE INDEX ... ON books (title text_pattern_ops);`）。

```sql
-- インデックスを使用する例
SELECT * FROM books WHERE isbn = '9781234567890';

-- インデックスを使用しない例（関数の使用）
SELECT * FROM books WHERE UPPER(title) = 'DATABASE DESIGN';

-- 代替案（関数インデックスの使用）
CREATE INDEX idx_books_upper_title ON books(UPPER(title));
SELECT * FROM books WHERE UPPER(title) = 'DATABASE DESIGN';
```

#### JOIN操作の最適化

- **結合順序**: どのテーブルから結合するかは、PostgreSQLのプランナーが統計情報をもとに自動で決めます。SQLに書いた順番で決まるわけではありません。
- **結合方法**: ネステッドループ結合（小さいテーブル）、ハッシュ結合（大きいテーブル、等価結合）、マージ結合（ソート済みデータ）の特性を理解します。
- **結合条件**: 結合条件にインデックスを作成します。

外部キーの列には、インデックスが自動では作られません。結合によく使う `books.publisher_id` には、Day6 の解答例（と `books-sample.sql`）で `idx_books_publisher_id` を作ってあります。`publishers.id` は主キーなので、インデックスが自動で作られています。どちらもあることを確かめてから、結合してみましょう。

```sql
-- 結合条件の列にインデックスがあることを確認する
SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE (tablename = 'books' AND indexdef LIKE '%(publisher_id)%')
   OR (tablename = 'publishers' AND indexname = 'publishers_pkey');

-- 効率的な結合
SELECT b.title, p.name
FROM books b
JOIN publishers p ON b.publisher_id = p.id
WHERE b.price > 50;
```

#### 集約関数と GROUP BY の最適化

- **まず行数を減らす**: GROUP BY の前に WHERE 句で行を絞るほど、集計する行が減って速くなります。
- **HAVING vs WHERE**: 可能な限りWHERE句でフィルタリングを行い、HAVING句は集約後のフィルタリングにのみ使用します。

```sql
-- 効率的な集約
SELECT publisher_id, AVG(price)
FROM books
WHERE publication_year > 2020
GROUP BY publisher_id
HAVING COUNT(*) > 5;
```

#### サブクエリとCTEの最適化

- **相関サブクエリ**: 外部クエリの各行に対して実行されるため、パフォーマンスに影響する可能性があります。
- **非相関サブクエリ**: 一度だけ実行されるため、一般的に効率的です。
- **共通テーブル式（CTE）**: 複雑なクエリを分解し、可読性を向上させます。

```sql
-- 非相関サブクエリ
SELECT *
FROM books
WHERE publisher_id IN (SELECT id FROM publishers WHERE name LIKE 'O%');

-- 共通テーブル式（CTE）
WITH o_publishers AS (
    SELECT id FROM publishers WHERE name LIKE 'O%'
)
SELECT *
FROM books
WHERE publisher_id IN (SELECT id FROM o_publishers);
```

### 5. データベース設定の最適化

#### メモリ関連のパラメータ

- **shared_buffers**: PostgreSQLがデータキャッシュに使用するメモリ量。一般的にはシステムメモリの25%程度。
- **work_mem**: ソートやハッシュ操作に使用するメモリ量。複雑なクエリでは増やすことでパフォーマンスが向上する場合があります。
- **maintenance_work_mem**: VACUUM、CREATE INDEX、ALTER TABLEなどのメンテナンス操作に使用するメモリ量。

#### ディスクI/O関連のパラメータ

- **effective_cache_size**: オペレーティングシステムのディスクキャッシュを含む、利用可能なメモリの推定値。
- **random_page_cost**: ランダムディスクページアクセスのコスト。SSDの場合は低い値（1.1〜2.0）が適切です。
- **seq_page_cost**: シーケンシャルディスクページアクセスのコスト。通常は1.0に設定されています。

#### 自動バキュームの設定

- **autovacuum**: 自動的にVACUUMとANALYZEを実行するプロセス。
- **autovacuum_vacuum_threshold**: VACUUMをトリガーする更新または削除された行数のしきい値。
- **autovacuum_analyze_threshold**: ANALYZEをトリガーする挿入、更新、または削除された行数のしきい値。

### 6. モニタリングとトラブルシューティング

#### システムカタログとビュー

PostgreSQLは、データベースの状態を監視するための多くのシステムカタログとビューを提供しています。

- **pg_stat_activity**: 現在実行中のプロセスとクエリに関する情報。
- **pg_stat_user_tables**: テーブルのアクセス統計。
- **pg_stat_user_indexes**: インデックスの使用統計。
- **pg_locks**: 現在のロック情報。

```sql
-- アクティブなクエリの確認
SELECT pid, query, query_start, state
FROM pg_stat_activity
WHERE state = 'active';

-- テーブル統計の確認
SELECT schemaname, relname, seq_scan, seq_tup_read, idx_scan, idx_tup_fetch
FROM pg_stat_user_tables;

-- インデックス統計の確認
SELECT schemaname, relname, indexrelname, idx_scan, idx_tup_read, idx_tup_fetch
FROM pg_stat_user_indexes;
```

#### スロークエリログ

スロークエリログを有効にすると、実行時間が長いクエリを記録できます。

```sql
-- スロークエリログの設定（管理者ユーザーで、1文ずつ実行する）
ALTER SYSTEM SET log_min_duration_statement = 1000; -- 1000ミリ秒以上のクエリをログに記録
SELECT pg_reload_conf();  -- 設定を読み直して反映する
```

`ALTER SYSTEM` は設定ファイル（`postgresql.auto.conf`）に書き込むだけなので、`pg_reload_conf()` で読み直すか、PostgreSQLを再起動するまで反映されません。2つの文をまとめて実行すると、`ALTER SYSTEM cannot run inside a transaction block` というエラーになることがあるので、1文ずつ実行します。

サーバー全体の設定を変えるので、**自分のパソコンに入れた練習用の PostgreSQL だけで試してください**（業務のデータベースでは実行しません）。試したあとは、次の2文も1文ずつ実行して、初期値に戻します。

```sql
ALTER SYSTEM RESET log_min_duration_statement;
SELECT pg_reload_conf();
```

#### クエリのキャンセルと終了

長時間実行されているクエリをキャンセルまたは終了させることができます。

```sql
-- クエリのキャンセル（通常の方法）。12345 には pg_stat_activity で調べた pid を入れる
SELECT pg_cancel_backend(12345);

-- クエリの強制終了（最終手段。その接続ごと切断される）
SELECT pg_terminate_backend(12345);
```

## 実践課題（演習）

### 課題1: 実行計画の分析

冒頭で同僚から相談された一覧画面の、今のクエリです。画面を開いたときと、ページを切り替えたときに、画面のプログラムがこのクエリをそのまま実行し、返ってきた結果から、そのページの20件を取り出して表示しています。

`price` のインデックスを足す前と後の実行計画を比べて、同僚の案に答えてください。

```sql
SELECT b.title, p.name AS publisher, STRING_AGG(a.first_name || ' ' || a.last_name, ', ') AS authors
FROM books b
JOIN publishers p ON b.publisher_id = p.id
LEFT JOIN book_authors ba ON b.id = ba.book_id
LEFT JOIN authors a ON ba.author_id = a.id
WHERE b.price > 30
GROUP BY b.id, b.title, p.name
ORDER BY b.title;
```

**手順:**
1. 上のクエリの先頭に `EXPLAIN ANALYZE` を付けて実行し、次の3つを記録します。
   - `books` の読み方（`Seq Scan`、`Bitmap Heap Scan` など）
   - `books` から条件に合った行数（`actual` の側の `rows`）と、捨てた行数（`Rows Removed by Filter`）
   - 全体の時間（`Execution Time`）
2. `price` のインデックスを作ります。課題2でも使うので、終わっても消さずに残します。
   ```sql
   CREATE INDEX idx_books_price ON books(price);
   ```
3. もう一度、手順1と同じクエリの実行計画を取り、同じ3つを記録します。
4. 次のクエリの実行計画も取り、`books` の読み方と行数を、手順3と比べます。
   ```sql
   SELECT id, title, price FROM books WHERE price > 99;
   ```

**完了の条件:**
- 手順1・3・4の記録がある
- `idx_books_price` が使われたかどうかを、手順3と手順4のそれぞれについて、実行計画のどの行から分かるかを示して書いてある
- 使われた・使われなかった理由を、`books` 全体の行数（約20万行）のうち、条件に合う行がどのくらいあるかを使って説明してある
- 同僚の案への返事（この一覧のために足すか、足さないか）を、理由と一緒に1〜2文で書いてある

クエリが速くなったかどうかは、完了の条件に入れません。実行計画をもとに説明できれば完了です。一覧をどう改善するかは、課題3で考えます。

### 課題2: クエリの最適化

3つのクエリを直します。**先に正しい結果を決め、結果が合っていることを確かめてから、速くします。** 結果が変わってしまうと、どんなに速くても使えないからです。

3つに共通する決まりは、次のとおりです。

- 速くする方法は、インデックスの作成、クエリの書き換え、その両方のどれでもかまいません
- 速くする前と後の実行計画を取り、どの行が変わったかを記録します

#### 1. カテゴリごとの書籍数（結果を直してから、速くする）

カテゴリごとに、2020年以降に出版された書籍の数を一覧にするクエリです。「本をまだ登録していないカテゴリが、0冊ではなく1冊と表示される」と連絡がありました。

```sql
SELECT c.name AS category, COUNT(*) AS book_count
FROM categories c
LEFT JOIN book_categories bc ON c.id = bc.category_id
LEFT JOIN books b ON bc.book_id = b.id
WHERE b.publication_year >= 2020 OR b.publication_year IS NULL
GROUP BY c.id, c.name
HAVING COUNT(*) > 0
ORDER BY book_count DESC;
```

**正しい結果の決まり:**
- 2020年以降に出版された書籍だけを数える。出版年が登録されていない（NULL の）書籍は数えない
- すべてのカテゴリを表示する。数える書籍がないカテゴリは 0 と表示する
- 書籍数の多い順に並べる（同じ冊数のカテゴリどうしの順番は、決めない）

**手順1：結果を直す**

今のデータは、どのカテゴリにも2020年以降の書籍があり、出版年のない書籍もないので、間違いが結果に表れません。確かめるために、違いが出るデータを3種類足します。

```sql
-- 本をまだ登録していないカテゴリ
INSERT INTO categories (name) VALUES ('Cloud');

-- 2020年より前の書籍しかないカテゴリ
INSERT INTO categories (name) VALUES ('COBOL');

INSERT INTO books (title, isbn, publication_year, price, publisher_id)
VALUES ('COBOL Basics', '9799999999997', 1995, 50.00, 1);

INSERT INTO book_categories (book_id, category_id)
SELECT b.id, c.id
FROM books b CROSS JOIN categories c
WHERE b.isbn = '9799999999997' AND c.name = 'COBOL';

-- 出版年が登録されていない書籍（カテゴリは Security）
INSERT INTO books (title, isbn, publication_year, price, publisher_id)
VALUES ('Year Unknown Book', '9799999999998', NULL, 50.00, 1);

INSERT INTO book_categories (book_id, category_id)
SELECT b.id, c.id
FROM books b CROSS JOIN categories c
WHERE b.isbn = '9799999999998' AND c.name = 'Security';
```

元のクエリを実行して、下の正しい結果と違うところを見つけます。違う理由を考えてから、この結果になるようにクエリを直してください。

| category | book_count |
|---|---|
| Programming | 5557 |
| Software Engineering | 5557 |
| Database | 5556 |
| DevOps | 5556 |
| Web Development | 5556 |
| Security | 5555 |
| Cloud | 0 |
| COBOL | 0 |

直せたら、足したデータを消します。

```sql
DELETE FROM book_categories
WHERE book_id IN (SELECT id FROM books WHERE isbn IN ('9799999999997', '9799999999998'));
DELETE FROM books WHERE isbn IN ('9799999999997', '9799999999998');
DELETE FROM categories WHERE name IN ('Cloud', 'COBOL');
```

**手順2：速くする**

手順1で直したクエリの実行計画を取り、速くしてください。最後に、手順1のデータをもう一度足して、正しい結果のままかを確かめます（確かめたら、また消します）。

**完了の条件:**
- 手順1で直したクエリも、手順2で速くしたクエリも、上の表と同じ結果になる
- 元のクエリの結果が違っていた理由を、カテゴリ `Cloud`・`COBOL`・`Security` のそれぞれについて説明してある
- 手順2の前と後の実行計画を比べ、結合する行数か `books` の読み方がどう変わったかを書いてある

#### 2. 姓が S で始まる著者の一覧（結果を変えずに、速くする）

姓が S で始まる著者（大文字・小文字は区別しない）ごとに、書籍数・平均価格・書籍のタイトルを出すクエリです。書籍がまだない著者も、0冊として表示します。結果は今のままで正しいので、変えずに速くしてください。

ただし、次の2つの順番は決めません。今のクエリでも決まっていないからです。

- 書籍数が同じ著者どうしの順番
- `book_titles` の中の、出版年が同じ書籍どうしの順番

```sql
SELECT a.first_name || ' ' || a.last_name AS author_name,
       COUNT(DISTINCT b.id) AS book_count,
       AVG(b.price) AS avg_price,
       STRING_AGG(b.title, ', ' ORDER BY b.publication_year) AS book_titles
FROM authors a
LEFT JOIN book_authors ba ON a.id = ba.author_id
LEFT JOIN books b ON ba.book_id = b.id
WHERE UPPER(a.last_name) LIKE 'S%'
GROUP BY a.id, a.first_name, a.last_name
ORDER BY book_count DESC;
```

**完了の条件:**
- 速くする前も後も252行が返り、どの列の値も同じである（確かめ方は、下の「結果が同じことの確かめ方」）
- 速くする前の実行計画から、少しの行しか使わないのにテーブルを全部読んでいるところを、2つ見つけてある
- その2つが、速くした後の実行計画でどう変わったかを書いてある

**結果が同じことの確かめ方:**

1. 速くする前に、元のクエリの結果をテーブルに保存します。`CREATE TABLE テーブル名 AS` の後ろにクエリを書くと、その結果が入ったテーブルができます。保存するときだけ、`STRING_AGG` の並び順に `b.id` を足します。出版年が同じ書籍の順番が毎回同じになり、`book_titles` をそのまま比べられるからです。
   ```sql
   CREATE TABLE q2_before AS
   SELECT a.first_name || ' ' || a.last_name AS author_name,
          COUNT(DISTINCT b.id) AS book_count,
          AVG(b.price) AS avg_price,
          STRING_AGG(b.title, ', ' ORDER BY b.publication_year, b.id) AS book_titles
   FROM authors a
   LEFT JOIN book_authors ba ON a.id = ba.author_id
   LEFT JOIN books b ON ba.book_id = b.id
   WHERE UPPER(a.last_name) LIKE 'S%'
   GROUP BY a.id, a.first_name, a.last_name;
   ```
2. 速くした後に、同じように、自分のクエリの結果を `q2_after` に保存します（`STRING_AGG` の並び順には、こちらも `b.id` を足します）。
3. 2つを比べます。**0行が返れば、同じ結果です。** `EXCEPT ALL` は「左にあって右にない行」を返すので、両方の向きで調べます。
   ```sql
   (SELECT 'only_in_before' AS diff, * FROM q2_before
    EXCEPT ALL
    SELECT 'only_in_before', * FROM q2_after)
   UNION ALL
   (SELECT 'only_in_after', * FROM q2_after
    EXCEPT ALL
    SELECT 'only_in_after', * FROM q2_before);
   ```
4. 確かめたら、保存したテーブルを消します。
   ```sql
   DROP TABLE q2_before, q2_after;
   ```

#### 3. 価格の高い書籍と、出版社の平均・最高価格（結果を変えずに、速くする）

全体の平均価格の1.5倍より高い書籍を、同じ出版社の平均価格・最高価格と並べて出すクエリです。出版社が登録されていない（`publisher_id` が NULL の）書籍も、条件に合えば表示し、出版社の平均・最高は NULL にします。結果は今のままで正しいので、変えずに速くしてください。

```sql
SELECT b1.title, b1.price,
       (SELECT AVG(b2.price) FROM books b2 WHERE b2.publisher_id = b1.publisher_id) AS publisher_avg_price,
       (SELECT MAX(b3.price) FROM books b3 WHERE b3.publisher_id = b1.publisher_id) AS publisher_max_price
FROM books b1
WHERE b1.price > (SELECT AVG(price) * 1.5 FROM books)
ORDER BY b1.price DESC;
```

> **注意**：このクエリは、終わるまでに数十秒〜数分かかります。途中で止めたいときは、A5M2 の「中断」ボタン（pgAdmin では「Cancel」）を押します。`EXPLAIN`（`ANALYZE` なし）なら、実行せずに計画だけを見られます。

**完了の条件:**
- 速くする前も後も38,922行が返り、どの列の値も同じである
- 出版社が登録されていない書籍を足しても、その書籍が結果に残り、出版社の平均・最高がどちらも NULL になる
- 元のクエリが遅い理由を、実行計画の `loops` の数を使って説明してある

**結果が同じことの確かめ方:**

1. 今のデータには、出版社が登録されていない書籍がないので、1冊足します（結果は38,923行になります）。
   ```sql
   INSERT INTO books (title, isbn, publication_year, price, publisher_id)
   VALUES ('Publisher Unknown Book', '9799999999999', 2024, 99.90, NULL);
   ```
2. 「2. 姓が S で始まる著者の一覧」と同じように、元のクエリの結果を `q3_before`、自分のクエリの結果を `q3_after` に保存します。元のクエリの保存には、数十秒〜数分かかります。
3. 2つを比べます。**0行が返れば、同じ結果です。**
   ```sql
   (SELECT 'only_in_before' AS diff, * FROM q3_before
    EXCEPT ALL
    SELECT 'only_in_before', * FROM q3_after)
   UNION ALL
   (SELECT 'only_in_after', * FROM q3_after
    EXCEPT ALL
    SELECT 'only_in_after', * FROM q3_before);
   ```
4. 確かめたら、足した書籍と、保存したテーブルを消します。
   ```sql
   DELETE FROM books WHERE isbn = '9799999999999';
   DROP TABLE q3_before, q3_after;
   ```

### 課題3: 一覧の改善を同僚に提案する

課題1の返事を読んだ同僚から、続けて聞かれました。

> では、あの一覧は、何から直せばいいですか？

課題1の実行計画と、冒頭で確かめた画面の仕様・利用記録をもとに、同僚への短い提案を書いてください。課題2の記録も、使えるところがあれば使います。新しく実行計画を取る必要はありません。

**提案に書くこと:**
1. 実行計画から分かった事実と、そこから何が問題だと考えたか
2. 最初に試す改善と、その理由・負担（書き換えの手間、登録・更新のたびに増える処理など）
3. 今は見送る案と、その理由
4. 改善したあと、結果が正しいことと、速くなったことを、どう確かめるか

<details markdown="1">
<summary>手が止まったら開く（考えるヒント）</summary>

- 課題1の実行計画に出てくる行数と、画面の1ページに出す件数を、並べて書いてみます。
- 1ページを表示するために、実行計画のどの処理が、何行分必要かを考えます。
- 課題2の「1. カテゴリごとの書籍数」では、どの段階で行数を減らしたかを見直します。
- 結果の確かめ方は、課題2の「結果が同じことの確かめ方」が参考になります。今のクエリの結果の、どの部分と比べればよいかを考えます。

</details>

**完了の条件:**
- 上の4つが、同僚に読んでもらう文章で書いてある
- 課題1の実行計画から、行数か読み方を1つ以上引用し、画面の仕様と結び付けて、問題を説明してある
- 最初に試す改善の負担と、案を見送る理由を、検索や更新の回数、または実行計画と結び付けて書いてある
- 実際に測った値と、まだ測っていない見込み（「速くなるはず」など）を、区別して書いてある

改善を実際に作ることや、何倍速くなるかを示すことは、完了の条件に入れません。

**余裕があれば（提出は不要です）:**
- 提案を書き終えたら、最初に試す改善を実際に書いて実行計画を取り、見込みと比べてください。確かめるのは、1ページ目だけでかまいません。
- テーブル設計（正規化、データ型）やパーティショニングも見直すかどうかを、同じ条件で考えてみてください。

## 解説と補足

### 実行計画の読み方

実行計画は下から上に読みます。各ノードは以下の情報を含みます：

1. **操作タイプ**: Seq Scan（シーケンシャルスキャン）、Index Scan（インデックススキャン）、Hash Join（ハッシュ結合）など
2. **コスト**: `cost=0.00..10.00`の形式で表示され、最初の数字は起動コスト、2番目の数字は総コスト
3. **行数**: `rows=1000`の形式で表示され、返される行数の推定値
4. **幅**: `width=32`の形式で表示され、各行の平均バイト数
5. **実際の時間**: EXPLAIN ANALYZEを使用した場合、`actual time=0.016..0.020`の形式で表示され、最初の数字は最初の行を返すまでの時間、2番目の数字は全ての行を返すまでの時間（ミリ秒単位）
6. **実際の行数**: EXPLAIN ANALYZEを使用した場合、`rows=10`の形式で表示され、実際に返された行数
7. **ループ数**: EXPLAIN ANALYZEを使用した場合、`loops=1`の形式で表示され、操作が実行された回数

例えば、書籍20万冊のデータで `SELECT id, title, price FROM books WHERE price > 99;` の実行計画を取ると、次のようになります（数値は環境によって変わります）。

```
 Bitmap Heap Scan on books  (cost=40.90..2554.19 rows=2127 width=21) (actual time=0.316..1.179 rows=2198.00 loops=1)
   Recheck Cond: (price > '99'::numeric)
   Heap Blocks: exact=836
   ->  Bitmap Index Scan on idx_books_price  (cost=0.00..40.37 rows=2127 width=0) (actual time=0.219..0.219 rows=2198.00 loops=1)
         Index Cond: (price > '99'::numeric)
 Planning Time: 0.176 ms
 Execution Time: 1.269 ms
```

下の行（字下げが深い方）から読みます。まず `Bitmap Index Scan` でインデックスを使って条件に合う行の場所を集め、次に `Bitmap Heap Scan` でその行だけをテーブルから読んでいます。`rows=` が2つありますが、左（`cost=` の側）は実行前の見積もり、右（`actual` の側）は実際の行数です。この2つが大きくずれているときは、統計情報が古い（`ANALYZE` が必要）ことがあります。

### インデックス選択のガイドライン

1. **主キーと外部キー**: 主キーには自動的にインデックスが作成されますが、外部キーには明示的にインデックスを作成する必要があります。
2. **WHERE句で頻繁に使用される列**: 検索条件で頻繁に使用される列にはインデックスを作成します。
3. **JOIN条件で使用される列**: 結合条件で使用される列にはインデックスを作成します。
4. **ORDER BY句で使用される列**: ソート操作を高速化するために、ORDER BY句で使用される列にはインデックスを作成します。
5. **複合インデックス**: 複数の列が一緒に使用される場合は、複合インデックスを検討します。列の順序が重要で、`=` で比べる列を先に、範囲（`>` や `BETWEEN`）で比べる列を後に置くのが基本です。また、`(a, b)` のインデックスは `a` だけの検索には使えますが、`b` だけの検索には基本的に使えません。
6. **カバリングインデックス**: クエリで必要な全ての列をインデックスに含めることで、テーブルへのアクセスを回避できます。
7. **インデックスのオーバーヘッド**: インデックスはデータ更新時のオーバーヘッドを増加させるため、更新が頻繁な列には注意が必要です。

### クエリ最適化のチェックリスト

1. **インデックスの確認**: 適切なインデックスが存在するか確認します。
2. **WHERE句の最適化**: インデックスを活用できるようにWHERE句を調整します。
3. **結合する行数の確認**: 結合の前に絞り込める条件はないか、不要な結合をしていないかを確認します（結合の順番自体はプランナーが決めます）。
4. **サブクエリの最適化**: 相関サブクエリを非相関サブクエリやJOINに変換できないか検討します。
5. **集約関数の最適化**: GROUP BY句の前にWHERE句でフィルタリングを行います。
6. **LIMIT句の活用**: 全ての結果が必要ない場合はLIMIT句を使用します。
7. **不要な列の排除**: SELECT *の代わりに必要な列のみを指定します。
8. **一時テーブルやCTEの活用**: 複雑なクエリを分解して可読性と効率を向上させます。

### A5M2・pgAdminでのパフォーマンス分析

A5M2やpgAdminには実行計画を図で表示する機能がありますが、メニューの場所はツールやバージョンで変わります。どのツールでも確実なのは、**SQLの前に `EXPLAIN ANALYZE` を付けて実行し、結果の文字をそのまま読む** 方法です。この教材の解答例もこの方法で取っています。

テーブルやインデックスの情報は、次のSQLでも確かめられます。

```sql
-- テーブルの行数（統計情報上の見積もり）と、全件読み・インデックス読みの回数
SELECT relname, n_live_tup, seq_scan, idx_scan
FROM pg_stat_user_tables
ORDER BY relname;

-- テーブルごとのインデックスの一覧
SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;
```

## 今日のまとめ

冒頭の「`price` にインデックスを足せば速くなるのでは」という相談には、インデックスがあるかどうかだけでは答えられませんでした。**条件に合う行が、全体のどのくらいか** を、実行計画で確かめる必要がありました。

| 課題 | 先に確かめたこと | 分かったこと |
|---|---|---|
| 課題1 | インデックスを足す前と後の、読み方と行数 | 同じインデックスでも、条件によって、使われるときと使われないときがある |
| 課題2 | 直す前と後の、結果が同じか（または、正しいか） | 速くする前に、正しい結果を決めておく |
| 課題3 | 画面の仕様と、検索・更新の回数 | 実行計画の事実と画面の使われ方を合わせると、最初に試す改善と見送る案を、理由を付けて提案できる |

配属先で「遅い」と相談されたときも、順番は同じです。画面でどう使われているかを確かめ、実行計画を取り、どこで、何行を読んでいるかを見てから、直し方を決めます。直したあとは、結果が変わっていないことと、実行計画のどの行が変わったかを確かめます。
