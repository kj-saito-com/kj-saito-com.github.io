## 書籍管理のテーブル構成

書店のデータベースには6つのテーブルがあります。書籍は books（id、title、price、publication_year、publisher_id）に1冊1行で入ります。出版社は books.publisher_id と publishers.id で結び、社名は publishers.name で分かります。カテゴリ名は categories.name です。books.id と categories.id の組を book_categories（book_id、category_id）に記録します。著者も同様に books.id と authors.id の組を book_authors（book_id、author_id）に記録します。著者名は authors.first_name と authors.last_name です。

{% include figure.html src="phase2/book-tables.svg" alt="書籍から出版社へは直接つながります。カテゴリと著者へはそれぞれ中間テーブルを通ります。" caption="書籍管理の6つの表。矢印の先は参照する表の id です。" %}

### 1冊の本からカテゴリをたどる

[books-sample.sql](books-sample.sql) の中で、Design Patterns は書籍番号が 6、価格が 59.99 の本です。中間テーブルは、本とカテゴリの組を1行ずつ持ちます。

| 表 | 使う列 | 実際の値 |
|---|---|---|
| books | id, title, price | 6, Design Patterns, 59.99 |
| book_categories | book_id, category_id | 6, 1 |
| book_categories | book_id, category_id | 6, 2 |
| categories | id, name | 1, Programming |
| categories | id, name | 2, Software Engineering |

3つの表を結び、書籍番号が 6 の行を見ると、次のようになります。

| 書籍番号 | タイトル | カテゴリ名 |
|---|---|---|
| 6 | Design Patterns | Programming |
| 6 | Design Patterns | Software Engineering |

本は1冊でも、所属するカテゴリが2つあるので、結合後は2行になります。著者も同時に結ぶと、著者の人数だけ行が増えます。何を1行として数えるかを意識しましょう。

ここでは Day 7・8 の初期データを使いました。Day 9 は同じ表に大量のデータを追加します。表の定義を見るだけなら、SQLファイルを開くだけで十分です。実行すると同名の表が作り直されます。
