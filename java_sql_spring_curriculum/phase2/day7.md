---
layout: default
title: "Day 7: 複雑なJOINとサブクエリの活用"
---
# Day 7: 複雑なJOINとサブクエリの活用

## 学習の目的と背景

技術書の専門書店で、仕入れ担当から、こう頼まれました。

> 出版社との打ち合わせの前に、うちの店がその出版社の本をどのくらい扱っているかを見ておきたいです。取引を始めたばかりで、まだ本がない出版社も、抜けないようにしてください。

出版社の名前は `publishers` テーブルに、本は `books` テーブルにあります。2つのテーブルをつなげば答えられそうですが、つなぎ方によっては、頼まれた行が **エラーも出ずに抜けます**。

今日は、いくつものテーブルをつなぐ **JOIN** と、クエリの中に別のクエリを入れる **サブクエリ** を使って、書店の人たちの依頼に答えます。終わったときに、依頼の言葉から「どの行を残すか」を決めて、クエリを書けるようになるのが目標です。

## 準備

### 書いたSQLの保存と提出

Day6 と同じように、`day07` ブランチを作り、書いたSQLと記録は、提出用のリポジトリの `day07` フォルダに保存して提出します。

### 演習の準備：サンプルデータを入れる

演習は、Day6で作った書籍管理データベース（`practice` データベース）を使います。結果を確かめやすいように、Day6の解答例と同じテーブルにデータを増やしたSQLを用意しました。

1. [books-sample.sql](books-sample.sql) を開き、中身を全部コピーします。
2. `practice` データベースにつないだSQLエディタに貼り付けて、全部実行します。

同じ名前のテーブルは消してから作り直すので、Day6で自分が入れたデータは消えます（残したい場合は、先に [Day6 の「今日のデータベースを残しておく」](day6#今日のデータベースを残しておく) の手順で、コピーしておきます）。データを壊してしまったときも、もう一度実行すれば元に戻せます。

## 最初の依頼を試す

仕入れ担当の依頼を、まず次のクエリで試します。出版社と本をつないで、出版社ごとに本を数えるクエリです。

```sql
SELECT p.name AS publisher, COUNT(b.id) AS book_count
FROM publishers p
JOIN books b ON b.publisher_id = p.id
GROUP BY p.id, p.name
ORDER BY book_count DESC, p.name;
```

1. `SELECT id, name FROM publishers ORDER BY id;` を実行し、登録されている出版社を見ます。
2. 上のクエリの結果が何行になるかを予想し、今日の記録のファイル（`notes.md`）に書きます。
3. 上のクエリを実行し、1 の一覧と見比べます。この結果を、仕入れ担当に渡してよいでしょうか。

<details markdown="1">
<summary>実行して、見比べたら開く</summary>

結果は4行です。出版社は6社あるので、2社（Manning Publications と No Starch Press）が抜けています。どちらも、まだ本がない出版社です。

ただの `JOIN` は、**両方のテーブルに相手がある行だけ** を残します。本がない出版社には、つなぐ相手がないので、行ごと消えました。仕入れ担当が「抜けないように」と頼んだのは、この2社のことです。

相手がない行を残すつなぎ方は、次の1節「JOINの基本と種類」にあります。課題1の「1. 出版社ごとの取り扱い状況」で、抜けないように直します。

</details>

## 学習内容の解説

> ここのSQLは、書き方の見本です。**実行しません**（Day6 で作ったテーブルとは列が違うので、実行するとエラーになります）。次に実行するのは「実践課題（演習）」からです。

全部を覚えてから課題に進む必要はありません。1〜4節で、どんな書き方があるかを一度見ておき、課題で必要になったら戻ってきてください。

| 課題 | 主に使う節 |
|---|---|
| 課題1「JOINで一覧を作る」 | 1節「JOINの基本と種類」、2節「複雑なJOIN操作」 |
| 課題2「サブクエリで絞り込む」 | 3節「サブクエリの基本と種類」、4節「サブクエリの活用パターン」 |
| 書いたクエリを見直すとき | 5節「JOINとサブクエリの使い分け」、6節「パフォーマンスの考慮事項」 |

### 1. JOINの基本と種類

JOINは、複数のテーブルを結合してデータを取得するための操作です。PostgreSQLでは以下の種類のJOINがサポートされています：

#### INNER JOIN（内部結合）

両方のテーブルで一致する行のみを返します。

```sql
SELECT a.column_name, b.column_name
FROM table_a a
INNER JOIN table_b b ON a.common_field = b.common_field;
```

#### LEFT JOIN（左外部結合）

左側のテーブル（FROM句で指定したテーブル）の全ての行と、右側のテーブルの一致する行を返します。右側のテーブルに一致する行がない場合は、NULL値が返されます。

```sql
SELECT a.column_name, b.column_name
FROM table_a a
LEFT JOIN table_b b ON a.common_field = b.common_field;
```

#### RIGHT JOIN（右外部結合）

右側のテーブルの全ての行と、左側のテーブルの一致する行を返します。左側のテーブルに一致する行がない場合は、NULL値が返されます。

```sql
SELECT a.column_name, b.column_name
FROM table_a a
RIGHT JOIN table_b b ON a.common_field = b.common_field;
```

#### FULL JOIN（完全外部結合）

両方のテーブルの全ての行を返します。一致する行がない場合は、対応する側にNULL値が返されます。

```sql
SELECT a.column_name, b.column_name
FROM table_a a
FULL JOIN table_b b ON a.common_field = b.common_field;
```

#### CROSS JOIN（交差結合）

左側のテーブルの各行と右側のテーブルの各行を組み合わせた全ての可能な組み合わせを返します（直積）。

```sql
SELECT a.column_name, b.column_name
FROM table_a a
CROSS JOIN table_b b;
```

#### SELF JOIN（自己結合）

同じテーブルを自分自身と結合します。階層関係や関連レコードを取得する場合に使用します。

```sql
SELECT a.column_name, b.column_name
FROM table_a a
JOIN table_a b ON a.id = b.parent_id;
```

### 2. 複雑なJOIN操作

#### 複数テーブルの結合

3つ以上のテーブルを結合する場合は、複数のJOIN句を連続して使用します。

```sql
SELECT a.column1, b.column2, c.column3
FROM table_a a
JOIN table_b b ON a.id = b.a_id
JOIN table_c c ON b.id = c.b_id;
```

#### 異なる結合条件の組み合わせ

複数の条件を使用して結合することも可能です。

```sql
SELECT a.column1, b.column2
FROM table_a a
JOIN table_b b ON a.id = b.a_id AND a.status = 'active';
```

#### USING句の活用

結合キーの名前が両方のテーブルで同じ場合は、USING句を使用して簡潔に記述できます。

```sql
SELECT a.column1, b.column2
FROM table_a a
JOIN table_b b USING (common_column);
```

### 3. サブクエリの基本と種類

サブクエリは、別のSQLクエリ内に埋め込まれたSELECTステートメントです。以下の種類があります：

#### スカラーサブクエリ

単一の値を返すサブクエリです。

```sql
SELECT column_name, 
       (SELECT AVG(salary) FROM employees) AS avg_salary
FROM employees;
```

#### 行サブクエリ

単一の行（複数の列）を返すサブクエリです。

```sql
SELECT *
FROM employees
WHERE (department_id, salary) = (SELECT department_id, MAX(salary)
                                FROM employees
                                WHERE department_id = 10
                                GROUP BY department_id);
```

#### テーブルサブクエリ

複数の行と列を返すサブクエリです。FROM句で使用されることが多いです。

```sql
SELECT a.column1, b.column2
FROM table_a a
JOIN (SELECT id, column2 FROM table_b WHERE condition) b ON a.id = b.id;
```

#### 相関サブクエリ

外部クエリの値を参照するサブクエリです。

```sql
SELECT e.employee_id, e.salary
FROM employees e
WHERE e.salary > (SELECT AVG(salary)
                 FROM employees
                 WHERE department_id = e.department_id);
```

### 4. サブクエリの活用パターン

#### WHERE句でのサブクエリ

条件式の一部としてサブクエリを使用します。

```sql
-- IN演算子との組み合わせ
SELECT *
FROM employees
WHERE department_id IN (SELECT department_id
                       FROM departments
                       WHERE location_id = 1700);

-- EXISTS演算子との組み合わせ
SELECT *
FROM departments d
WHERE EXISTS (SELECT 1
             FROM employees e
             WHERE e.department_id = d.department_id
             AND e.salary > 10000);
```

#### FROM句でのサブクエリ（派生テーブル）

サブクエリの結果をテーブルとして扱います。

```sql
SELECT d.department_name, e.avg_salary
FROM departments d
JOIN (SELECT department_id, AVG(salary) AS avg_salary
     FROM employees
     GROUP BY department_id) e ON d.department_id = e.department_id;
```

#### SELECT句でのサブクエリ

各行に対して計算された値を取得します。

```sql
SELECT e.employee_id, e.first_name,
       (SELECT COUNT(*)
        FROM employees
        WHERE manager_id = e.employee_id) AS direct_reports
FROM employees e;
```

#### HAVING句でのサブクエリ

グループ化された結果に対する条件としてサブクエリを使用します。

```sql
SELECT department_id, AVG(salary)
FROM employees
GROUP BY department_id
HAVING AVG(salary) > (SELECT AVG(salary) FROM employees);
```

### 5. JOINとサブクエリの使い分け

同じ結果を得るためにJOINとサブクエリの両方を使用できる場合がありますが、以下のような使い分けの指針があります：

#### JOINを使用する場合

- 複数のテーブルから列を取得する必要がある場合
- 結合条件が明確で、結果セットが比較的小さい場合
- 外部結合（LEFT JOIN、RIGHT JOIN、FULL JOIN）が必要な場合

#### サブクエリを使用する場合

- 集計結果と元のデータを比較する場合
- 条件に基づいて行をフィルタリングする場合
- 複雑な条件や階層的なデータ構造を扱う場合
- 一時的な結果セットを作成する場合

### 6. パフォーマンスの考慮事項

#### 実行計画の確認

EXPLAIN ANALYZEを使用して、クエリの実行計画とパフォーマンスを確認できます。

```sql
EXPLAIN ANALYZE
SELECT e.employee_id, e.first_name, d.department_name
FROM employees e
JOIN departments d ON e.department_id = d.department_id
WHERE e.salary > 10000;
```

#### インデックスの活用

結合キーや頻繁に検索される列にインデックスを作成することで、パフォーマンスを向上させることができます。

```sql
CREATE INDEX idx_employees_department_id ON employees(department_id);
CREATE INDEX idx_departments_department_id ON departments(department_id);
```

#### クエリの最適化

- 不要な列や行を取得しないようにする
- 適切な結合順序を考慮する
- 可能な限り条件を早く適用する
- 大きなテーブルに対するCROSS JOINを避ける

## 実践課題（演習）

### 課題の舞台

課題では、冒頭の書店で、社内システムを担当しているつもりで、店の人から頼まれた一覧を作ります。頼む人は次の3人です。

| 頼む人 | 仕事 |
|---|---|
| 仕入れ担当 | 出版社と話して、店に置く本を決める |
| 売り場担当 | カテゴリごとの棚に本を並べ、フェア（特集の棚）を作る |
| 通販サイト担当 | 通販サイトに載せる情報を決める |

**どの課題も、次の順に進めます。**

1. 「依頼」と「決まり」を読み、結果が何行になるか、どんな列がいるかを先に考えます。
2. クエリを書いて実行します。
3. 「確かめ方」と比べます。行数が合っていても、書いてある行の値まで確かめます。

**完了の条件**（課題1・課題2の全部）

- 「決まり」のとおりの結果になり、「確かめ方」と合っている
- 使った JOIN やサブクエリ・関数を選んだ理由を、クエリの上にコメントで1行書いてある

課題3は、使う機会の少ない書き方を短く試す **確認問題** です。時間が足りなければ、あとに回してかまいません。

### 課題1: JOINで一覧を作る

> 複数の行の値を `, ` でつないで1つの列に出すには、`STRING_AGG(列, ', ' ORDER BY 列)` を使います。同じ値を1回だけにするときは、`STRING_AGG(DISTINCT 列, ', ')` と書きます。詳しくは Day8 の2節の「文字列集約」で学びます。課題2でも使います。

#### 1. 出版社ごとの取り扱い状況

**依頼（仕入れ担当）**：出版社との打ち合わせの前に、うちの店がその出版社の本をどのくらい扱っているかを見ておきたいです。取引を始めたばかりで、まだ本がない出版社も、抜けないようにしてください。

**決まり**
- 出版社ごとに、書籍の数、著者の数、カテゴリの数を出す
- 同じ著者・同じカテゴリは、何冊あっても1と数える
- 本がない出版社は、3つとも 0 と表示する
- 書籍の多い順に並べる。同じ冊数なら、出版社の名前順

**確かめ方**：6行。Addison-Wesley は 書籍12・著者14・カテゴリ3、Manning Publications と No Starch Press は 0・0・0。

#### 2. 著者フェアのための、著者と共著者の一覧

**依頼（売り場担当）**：著者を1人選んで特集する棚を作ります。著者ごとに、書いた本と、一緒に書いた人を見て、誰を選ぶか決めたいです。

**決まり**
- 著者ごとに1行にし、本のタイトルと共著者の名前を、それぞれ `, ` でつないで1つの列に出す
- 共著者に、本人は入れない。何冊も一緒に書いた人も、1回だけ出す
- 本がまだない著者も表示する。本がない・共著者がいないところは、空（NULL）でよい
- 著者の名前（名・姓の順につないだもの）順に並べる

**確かめ方**：25行。Jez Humble の共著者は David Farley と Gene Kim の2人。Bruce Schneier は、本も共著者も空。

#### 3. 商品ページの「同じ出版社の本」

**依頼（通販サイト担当）**：本の商品ページの下に、同じ出版社のほかの本を並べたいです。

**決まり**
- 書籍ごとに1行にし、同じ出版社のほかの本のタイトルを `, ` でつないで出す。その本自身は入れない
- ほかの本は、出版年の古い順に並べる。同じ年なら、タイトル順
- 同じ出版社のほかの本がない書籍や、出版社が登録されていない書籍も、商品ページはあるので表示する。ほかの本のところは空（NULL）でよい
- 出版社の名前順、同じ出版社の中はタイトル順に並べる

**確かめ方**：21行（全部の書籍）。Clean Code のほかの本は11冊で、Design Patterns（1994年）、Refactoring（1999年）、Patterns of Enterprise Application Architecture（2002年）、Test-Driven Development（2002年）の順に始まる。Clean Architecture のほかの本は The Clean Coder だけ。The DevOps Handbook 2nd Edition のほかの本は空。

**ヒント**：同じテーブルを、別の名前で2回使います（自己結合）。

### 課題2: サブクエリで絞り込む

#### 1. カバーを付ける本の一覧

**依頼（売り場担当）**：高い本には、汚れないようにカバーを付けます。売り場を回りながら付けるので、カテゴリごとに、どの本に付けるかが分かる一覧がほしいです。

**決まり**
- 全部の書籍の平均価格より高い本を対象にする（平均と同じ価格の本は入れない）
- 2つのカテゴリに入っている本は、両方の棚に置いてあるので、両方に出す
- カテゴリの名前順、その中は価格の高い順に並べる。同じ価格の本の順番は決めない

**確かめ方**：12行（Database 1行、Programming 4行、Software Engineering 6行、Web Development 1行）。

#### 2. 著者フェアの候補と、目立たせる本

**依頼（売り場担当）**：著者フェアは、棚が寂しくならないように、3冊以上ある著者から選びます。いちばん目立つところに置く最新の本も知りたいです。

**決まり**
- 3冊以上の本を書いている著者だけを出す（共著の本も1冊と数える）
- 著者ごとに1行にし、冊数と、出版年がいちばん新しい本のタイトル・出版年を出す
- いちばん新しい年の本が2冊以上あるときは、タイトル順で最初の1冊にする
- 冊数の多い順に並べる。同じ冊数なら、著者の名前順

**確かめ方**：2行。Robert Martin は4冊で Clean Craftsmanship（2021年）、Martin Fowler は3冊で Refactoring 2nd Edition（2018年）。

#### 3. 棚の案内に書く価格の範囲

**依頼（売り場担当）**：棚の案内に「Programming：39.99〜59.99ドル」のように書きたいです。いちばん安い本と高い本は、棚の端に表紙を見せて置くので、タイトルも教えてください。

**決まり**
- カテゴリごとに **1行** にし、最安値とその本、最高値とその本を出す
- 最安値・最高値の本が2冊以上あるときは、全部のタイトルを、タイトル順に `, ` でつないで出す
- 本がないカテゴリは、棚もないので出さない
- カテゴリの名前順に並べる

**確かめ方**：5行。Programming は、最安値 39.99 が Head First Java と Test-Driven Development の2冊、最高値 59.99 が Design Patterns と Head First Design Patterns 2nd Edition の2冊。

#### 4. 連絡する出版社

**依頼（仕入れ担当）**：取引の契約をしたのに、まだ1冊も登録していない出版社に連絡します。電話番号とメールアドレスを付けて出してください。

**決まり**
- 書籍が1冊もない出版社だけを、`NOT EXISTS` を使って出す
- 名前・電話番号・メールアドレスを出す。電話番号がない出版社は、空（NULL）のままでよい
- 出版社の名前順に並べる

**確かめ方**：2行。Manning Publications と No Starch Press（電話番号は空）。

### 課題3: 構文の確認（余裕があれば）

業務の依頼ではなく、書き方を確かめるための問題です。

1. **FULL JOIN**：書籍・著者・出版社・カテゴリを `FULL JOIN` で全部つなぎ、相手のない著者・出版社・カテゴリも残ることを確かめてください。51行になり、書籍のタイトルが空の行は4行（著者1・出版社2・カテゴリ1）です。
2. **SELECT句のサブクエリ**：本がある出版社ごとに、平均価格と、全部の書籍の平均価格との差を、小数第2位まで出してください。4行で、O'Reilly Media は平均 53.32・差 3.19 です。
3. **HAVING句のサブクエリ**：平均価格が、全部の書籍の平均価格より高い出版社だけを出してください。2行（O'Reilly Media と Addison-Wesley）です。

## 解説と補足

### JOINの選択に関するポイント

1. **INNER JOINとOUTER JOINの使い分け**
   - データの完全性が重要な場合はINNER JOINを使用
   - 欠損データも含めて全体像を把握したい場合はOUTER JOIN（LEFT/RIGHT/FULL）を使用

2. **複数テーブルの結合順序**
   - 最も制限の厳しいテーブル（行数が少ないテーブル）から結合を始めると効率的
   - 結合条件で使用される列にインデックスがあるかを確認

3. **USING句とON句の使い分け**
   - 結合キーの名前が同じ場合はUSING句を使用すると簡潔
   - 複雑な結合条件や異なる列名での結合にはON句を使用

4. **NATURAL JOINの注意点**
   - NATURAL JOINは同名の列を自動的に結合するため、予期しない結果になる可能性がある
   - 明示的なON句やUSING句を使用する方が安全

### サブクエリの最適化ポイント

1. **非相関サブクエリと相関サブクエリの選択**
   - 非相関サブクエリ（外部クエリに依存しないサブクエリ）は一度だけ実行されるため、一般的に効率的
   - 相関サブクエリ（外部クエリの各行に対して実行されるサブクエリ）は、行数が少ない場合や、EXISTS演算子と組み合わせる場合に有効

2. **INとEXISTSの使い分け**
   - サブクエリの結果が少ない場合はIN演算子が効率的
   - サブクエリの結果が多い場合や、存在確認のみが必要な場合はEXISTS演算子が効率的

3. **サブクエリとJOINの変換**
   - 多くの場合、サブクエリはJOINに変換できる
   - どちらが効率的かはデータ量やインデックスの有無によって異なるため、EXPLAIN ANALYZEで検証することが重要

4. **共通テーブル式（CTE）の活用**
   - 複雑なサブクエリは、WITH句（CTE）を使用して可読性を向上させることができる
   - 再帰的CTEを使用して階層データを効率的に処理できる

### A5M2でのクエリ実行と分析

1. **複数のクエリの実行**
   - A5M2では、セミコロンで区切られた複数のSQLステートメントを一度に実行できます
   - 各ステートメントの結果は別々のタブに表示されます

2. **実行計画の分析**
   - 「SQL実行」タブでEXPLAIN ANALYZEを実行すると、クエリの実行計画が表示されます
   - 実行計画では、スキャン方法（シーケンシャルスキャン、インデックススキャン）、結合方法（ネステッドループ、ハッシュ結合、マージ結合）、コストなどを確認できます

3. **クエリ結果の操作**
   - 結果セットはCSVやExcelにエクスポートできます
   - 結果セットの列をクリックすると、その列でソートできます
   - フィルタ機能を使用して、結果セットを絞り込むことができます

4. **クエリの保存と再利用**
   - よく使用するクエリはSQLファイルとして保存できます
   - クエリライブラリ機能を使用して、クエリを整理・管理できます

## 今日のまとめ

冒頭の依頼では、「抜けないようにしてください」という一言で、使うつなぎ方が決まりました。今日の依頼には、ほかにも、残す行を決める言葉が入っていました。

| 依頼の言葉 | 考えたこと | 使ったもの |
|---|---|---|
| まだ本がない出版社も、抜けないように | つなぐ相手がない行も残す | `LEFT JOIN` |
| 同じ出版社のほかの本 | 同じテーブルの、別の行どうしをつなぐ | 自己結合 |
| 平均価格より高い本 | 先に、比べる値を1つ求める | サブクエリ |
| まだ1冊も登録していない出版社 | 相手がないことを、条件にする | `NOT EXISTS` |

行が抜けても、SQL はエラーになりません。クエリを書く前に「何行になるはずか」を考え、実行したあとに比べると、抜けに自分で気づけます。
