---
layout: default
title: "Day 13: ドメイン層とRepository（MyBatis）"
---
# Day 13: ドメイン層とRepository（MyBatis）

## 学習の目的と背景

Day12で、PostgreSQLにつながる設定と `todo` テーブルを用意しました。今日は、**Javaのプログラムから `todo` テーブルを読み書きする部分** を作ります。

今日の終わりには、次のテストが動くようになります。「牛乳を買う」という ToDo を1件登録し、同じ ID で読み戻して、登録したとおりかを確かめるテストです。今は、細かいところまで読めなくてかまいません。

```java
@Test
void createしたToDoをfindByIdで取得できる() {
    Todo todo = newTodo("牛乳を買う", false, LocalDateTime.of(2026, 4, 1, 9, 0));
    todoRepository.create(todo);                                        // 登録する

    Optional<Todo> found = todoRepository.findById(todo.getTodoId());   // 読み戻す

    assertTrue(found.isPresent());
    assertEquals("牛乳を買う", found.get().getTodoTitle());
    assertFalse(found.get().isFinished());
    assertEquals(LocalDateTime.of(2026, 4, 1, 9, 0), found.get().getCreatedAt());
}
```

動かすと、コンソールに次のようなログが出ます（日時などは省いています。`INSERT` の中身は、演習3で自分で書くので `…` にしています。ID は毎回変わります）。

```
==>  Preparing: INSERT INTO todo ( … ) VALUES ( … )
==> Parameters: e81c5525-6b59-4eca-a81c-74e45949a439(String), 牛乳を買う(String), false(Boolean), 2026-04-01T09:00(LocalDateTime)
<==    Updates: 1
==>  Preparing: SELECT todo_id, todo_title, finished, created_at FROM todo WHERE todo_id = ?
==> Parameters: e81c5525-6b59-4eca-a81c-74e45949a439(String)
<==      Total: 1
```

テストのコードには、SQL が1つも書いてありません。それでも、`create` を呼ぶと `INSERT` が、`findById` を呼ぶと `SELECT` が、PostgreSQL で実行されています。**この間をつなぐものを、今日作ります。**

| 作るもの | 層 | 役割 |
|---|---|---|
| `Todo` | ドメイン層（Model） | ToDo 1件分のデータを入れるクラス。`todo` テーブルの1行に当たる |
| `TodoRepository` | ドメイン層（Repository） | 「ToDoをIDで探す」「ToDoを登録する」など、データの出し入れの **約束**（インタフェース） |
| `TodoRepository.xml` | インフラストラクチャ層（MyBatis） | 約束の中身。実際に実行するSQL |
| `TodoRepositoryTest` | テスト | 本物の PostgreSQL につないで、SQL が正しく動くか確かめる |

演習1〜3で上の3つを順に作り、演習4で、冒頭のテストを動かします。

今日はまだ画面を作りません。作った部品が正しく動くかは、**テスト** で確かめます。画面を作ってからまとめて動かすより、下の層から1つずつ確かめる方が、どこが悪いのかすぐ分かります。

**前提**

- Day12 の演習が終わっていること（PostgreSQL につなぐ設定、`todo` テーブル）
- Phase2 の SQL（`SELECT`、`INSERT`、`UPDATE`、`DELETE`、`COUNT`）
- 今日の作業用のブランチ（`day13`）を作っておくこと（前の日のプルリクエストがまだマージされていないときは、[Gitによる資産管理](../phase0/git.md)の「8.2 前の日のレビューを待っているときの始め方」の手順で作ります）

---

## 1. ドメイン層の Model と Repository

### 1.1 Model（`Todo`）

`Todo` は、ToDo 1件分のデータを入れるだけのクラスです。`todo` テーブルの列ごとに、フィールドを1つ持ちます。

| `todo` テーブルの列 | `Todo` のフィールド | 型 |
|---|---|---|
| `todo_id` | `todoId` | `String` |
| `todo_title` | `todoTitle` | `String` |
| `finished` | `finished` | `boolean` |
| `created_at` | `createdAt` | `LocalDateTime` |

- データベースの列名は `todo_id` のように単語を `_` でつなぎ（スネークケース）、Javaのフィールド名は `todoId` のように2つ目からの単語の先頭を大文字にします（キャメルケース）。
- `created_at` は日付と時刻を持つ `TIMESTAMP` 型なので、Javaでは `java.time.LocalDateTime` を使います。

> 公式チュートリアルの `createdAt` は `LocalDate`（日付だけ）ですが、このカリキュラムでは一覧を作成日時の新しい順に並べるため、`LocalDateTime` にしています。

### 1.2 Repository（`TodoRepository`）

Repository は、「データをどこからどう取り出すか」を、Service（Day14）から隠すための部品です。Service は「IDで ToDo を探して」と頼むだけで、それが PostgreSQL なのか、ほかの仕組みなのか、どんな SQL なのかを知りません。

TERASOLUNA（MyBatis）では、Repository は **インタフェースだけ** を作ります。実装クラスは作りません。

```java
public interface TodoRepository {
    Optional<Todo> findById(String todoId);
    // ...
}
```

「実装クラスがないのに、どうやって動くのか」と思うかもしれません。MyBatis が、インタフェースと次の XML ファイルを読んで、**実装クラスを実行時に自動で作り**、DIコンテナに Bean として登録します（Day11 の DI と、AOP の「代理のクラス」と同じ考え方です）。ブランクプロジェクトの `TodoInfraConfig` にある `@MapperScan("com.example.todo.domain.repository")` が、「このパッケージの下のインタフェースを MyBatis の Mapper として扱う」という設定です。

> **処理の追い方：Repository の中は、デバッガで追わない**
>
> `TodoRepository` には、自分で書いた実装クラスがありません。動いているのは MyBatis が作った代理のクラス（中身は `MapperProxy` というクラス）なので、ステップインしても MyBatis の中に入るだけです。代わりに、**実行される SQL** を見ます。
>
> - **SQL を探す**：SQL は、次の1.3節「MyBatis の XML」で説明する XML に書きます。`namespace` がインタフェースの完全な名前、`id` がメソッド名です。`Ctrl + H`（Mac は `Control + H`）で検索の画面を開き、「ファイル検索」の「含まれるテキスト」に `id="findById"` のように入れ、「ファイル名のパターン」を `*.xml` にして探します。同じ `id` がいくつも見つかったら、`namespace` で見分けます（画面は、この囲みの下にあります）。
> - **実行された SQL を見る**：コンソールのログに出ます。見方は、演習4「Repository をテストする」の実装ヒント2にあります。
>
> Repository を呼ぶ側（Service など）の追い方は、[Day11 の2.4節「処理の追い方」](day11#24-処理の追い方) を見てください。

{% include screenshot.html src="phase3/day13-file-search.png" width="726" alt="検索の画面の「ファイル検索」タブ。含まれるテキストに id=&quot;findById&quot;、ファイル名のパターンに *.xml を入れてあり、タブ・2つの欄・検索ボタンに枠が付いている" caption="<code>Ctrl + H</code> の「ファイル検索」で、SQL を探す" %}

**今日作るメソッド**（Todoチュートリアルと同じ）

| メソッド | 戻り値 | 内容 | SQL |
|---|---|---|---|
| `findById(String todoId)` | `Optional<Todo>` | IDで1件探す。見つからなければ空の `Optional` | `SELECT … WHERE todo_id = ?` |
| `findAll()` | `Collection<Todo>` | 全件を作成日時の新しい順に返す | `SELECT … ORDER BY created_at DESC` |
| `create(Todo todo)` | なし | 1件登録する | `INSERT` |
| `update(Todo todo)` | `boolean` | 1件更新する。更新できたら `true` | `UPDATE … WHERE todo_id = ?` |
| `delete(Todo todo)` | なし | 1件削除する | `DELETE … WHERE todo_id = ?` |
| `countByFinished(boolean finished)` | `long` | 完了状態ごとの件数を数える | `SELECT COUNT(*) … WHERE finished = ?` |

> **用語解説：Optional**
> 「値があるかもしれないし、ないかもしれない」ことを表す型です（Phase1 の Day5 で使いました）。`findById` は、IDに合う ToDo がないこともあるので、`null` を返す代わりに `Optional` を返します。呼び出す側は `isPresent()` で有無を確かめたり、`orElseThrow()` で「なければ例外」にしたりできます。

### 1.3 MyBatis の XML

SQL は、`src/main/resources` の下の、**Repository と同じパッケージ構成** の場所に置く XML ファイルに書きます。

```
src/main/java/com/example/todo/domain/repository/todo/TodoRepository.java       ← インタフェース
src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml   ← SQL
```

XML の書き方の例です。

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<!-- namespace はインタフェースの完全修飾名（パッケージ名＋クラス名） -->
<mapper namespace="com.example.todo.domain.repository.todo.TodoRepository">

    <!-- id はインタフェースのメソッド名と同じにする -->
    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT todo_id, todo_title, finished, created_at
        FROM todo
        WHERE todo_id = #{todoId}
    </select>

</mapper>
```

| 書くところ | 意味 |
|---|---|
| `namespace` | どのインタフェースの SQL か。パッケージ名まで含めて正確に書く |
| `<select>`・`<insert>`・`<update>`・`<delete>` | SQL の種類。`id` はインタフェースのメソッド名と同じにする |
| `parameterType` | メソッドの引数の型。`Todo` と書けるのは、ブランクプロジェクトの `MybatisConfig` で `com.example.todo.domain.model` のクラスに短い名前（別名）を付けているから |
| `resultMap`・`resultType` | 結果をどの型に入れるか。`resultMap` は「列とフィールドの対応表」を使う指定 |
| `#{todoId}` | 引数の値を入れる場所 |

**`#{…}` は、値を安全に SQL に入れる書き方です**

`#{todoId}` と書くと、MyBatis は SQL の中を `?` にして、値を別に渡します（JDBC の `PreparedStatement`）。値の中に `'` や SQL の文字が入っていても、ただの「値」として扱われるので、**SQLインジェクション**（入力欄に SQL を混ぜてデータベースを不正に操作する攻撃）を防げます。

MyBatis には `${…}` という書き方もありますが、こちらは値を **SQL の文字としてそのままつなげる** ので危険です。画面から入ってきた値には、絶対に `${…}` を使いません。

**`resultMap`（列とフィールドの対応表）**

```xml
<resultMap id="todoResultMap" type="Todo">
    <id property="todoId" column="todo_id" />
    <result property="todoTitle" column="todo_title" />
    <result property="finished" column="finished" />
    <result property="createdAt" column="created_at" />
</resultMap>
```

`column`（列名）の値を、`property`（フィールド名）に入れる、という対応表です。`<id>` は主キーの列に使います。

> ブランクプロジェクトの `MybatisConfig` には `setMapUnderscoreToCamelCase(true)`（`todo_id` を自動で `todoId` に対応させる設定）も入っているので、`resultMap` を書かなくても動きます。ここでは Todoチュートリアルに合わせて、対応がはっきり見える `resultMap` を書きます。

### 1.4 Repository のテスト

Repository は SQL を実行する部品なので、**本物のデータベースにつないで** テストします。

```java
@SpringJUnitConfig(ApplicationContextConfig.class)   // DIコンテナを起動する（アプリと同じ設定）
@Transactional                                       // テストが終わったら、データベースの変更を取り消す
class TodoRepositoryTest {

    @Autowired                                       // テストクラスでは、フィールドで Bean を受け取る
    TodoRepository todoRepository;

    @Test
    void createしたToDoをfindByIdで取得できる() { ... }
}
```

- `@SpringJUnitConfig(ApplicationContextConfig.class)`：ブランクプロジェクトの設定（データベースの接続先、MyBatis）を読んで DIコンテナを起動し、`TodoRepository` の Bean を使えるようにします。
- `@Transactional`：テストのメソッドごとにトランザクションを始め、終わったら **ロールバック**（取り消し）します。テストで登録したデータが残らないので、何回テストしても同じ結果になります。
- テストメソッドの名前は、日本語で「何を確かめるか」を書いています（Java では日本語のメソッド名も使えます）。

Repository のテストには、ほかのやり方もあります。この教材がこのやり方を選んだ理由は、3つの層のテストがそろう [Day15](day15) の8節「層ごとのテストのやり方と、選んだ理由」にまとめています。

### 1.5 テストの動かし方

テストは、Eclipse からでも、コマンドプロンプト（Macはターミナル）からでも動かせます。**同じコードなら、どちらで動かしても結果は同じです。** Eclipse で動かすときも、コマンドで動かすときも、先にファイルを保存しておきます。

#### Eclipse から動かす

| 動かすもの | 操作 |
|---|---|
| 1つのクラスだけ | パッケージ・エクスプローラーで、テストのファイル（`TodoRepositoryTest.java` など）を右クリック →「実行」→「JUnit テスト」 |
| 全部 | パッケージ・エクスプローラーで、プロジェクト `todo` を右クリック →「実行」→「JUnit テスト」 |

「JUnit」ビューに結果が出ます。横の帯が緑なら全部成功、赤なら成功しなかったテストがあります。

#### コマンドプロンプトから動かす

`（リポジトリ）\todo` フォルダ（`pom.xml` があるフォルダ）に移動してから、次のどれかを実行します。

| 動かすもの | コマンド |
|---|---|
| 全部 | `mvn test` |
| 1つのクラスだけ | `mvn test -Dtest=TodoRepositoryTest` |
| 2つ以上のクラス | `mvn test -Dtest=TodoRepositoryTest,TodoServiceImplTest` |

- `-Dtest=` は、「このクラスのテストだけを動かす」という指定です。`=` のあとに、テストのクラス名を書きます。パッケージ名と `.java` は要りません。
- 2つ以上のときは、クラス名をカンマ（`,`）で区切ります。カンマの前後に空白は入れません（`TodoServiceImplTest` は、Day14 で作るクラスです）。
- 指定した名前に合うテストが1つもないと、`No tests matching pattern "…" were executed!` と出て、`BUILD FAILURE` になります。クラス名の書き間違いを見直します。
- 2つ以上のクラスを指定したときは、**1つの名前を間違えても、残りのクラスだけが動いて `BUILD SUCCESS` になります。** 件数が、指定したクラスの合計になっているかも確かめます。

**`-Dtest=` を付けても、コンパイルは全部のファイルに対して行われます。** 動かすのが1つのクラスだけでも、ほかのファイルにコンパイルエラーがあると、`COMPILATION ERROR` と出て、テストは1件も動きません。そのときは、表示されたファイルを先に直します。

#### 結果の読み方

コマンドでは、ログの終わりのほうに、次のように出ます。

```
[INFO] Results:
[INFO]
[INFO] Tests run: 6, Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] ------------------------------------------------------------------------
[INFO] BUILD SUCCESS
```

| コマンドの表示 | Eclipse の表示 | 意味 |
|---|---|---|
| `Tests run` | 実行 | 動かしたテストの件数。`@Test` を付けたメソッド1つを、1件と数える |
| `Failures` | 失敗 | 確かめた結果が、期待と違ったテストの件数。`assertEquals` などの確認が合わなかったときや、`fail(…)` を通ったとき |
| `Errors` | エラー | 途中で思わぬ例外が起きて、最後まで進めなかったテストの件数。PostgreSQL を止めていて接続できないときなど |
| `Skipped` | （0件なら出ない） | 動かさずに飛ばしたテストの件数。この教材では、いつも0 |

- `Failures` と `Errors` が両方とも0なら、全部成功です。
- `Failures` なら、期待した値と実際の値（`expected: <…> but was: <…>`）を見比べます。`Errors` なら、起きた例外の名前とメッセージを読みます。
- `Tests run` の行は、クラスごとにも出ます（行の終わりに `-- in クラス名` が付きます）。**全体の件数は、`Results:` のあとの行です。**

この教材の「動かし方」に書いてある件数は、`Tests run` の数です。**クラスを指定して動かすと、件数は、そのクラスにあるテストの分だけになります。** 全部を動かしたときより少なくて、正しい状態です。

---

## 実践課題（演習）

### 演習1: Model を作る（難易度：基本）

#### 課題

`src/main/java` の下のパッケージ `com.example.todo.domain.model` に、`Todo` クラスを作ってください。ブランクプロジェクトには、このパッケージの空のフォルダ（`.gitkeep` だけが入っている）があります。

#### 雛形コード

```java
package com.example.todo.domain.model;

import java.io.Serializable;
import java.time.LocalDateTime;

/**
 * ToDo（todo テーブルの1行）。Todoチュートリアルと同じ項目。
 */
public class Todo implements Serializable {

    private static final long serialVersionUID = 1L;

    // TODO: 「1.1 Model」の表のとおりに、4つのフィールドを private で宣言する

    // TODO: 4つのフィールドのゲッターとセッターを作る
}
```

#### 実装ヒント

1. ゲッターとセッターは、Eclipse で自動で作れます。クラスの中で右クリック →「ソース」→「getter および setter の生成」を選び、すべてのフィールドにチェックを入れて「生成」を押します。
2. `boolean` のフィールドのゲッターは、`getFinished()` ではなく `isFinished()` という名前になります（Java の決まり）。
3. `Serializable` は、オブジェクトを保存・転送できる形にするための印です。セッションに入れるクラスなどに付けます。

### 演習2: Repository のインタフェースを作る（難易度：基本）

#### 課題

パッケージ `com.example.todo.domain.repository.todo` を作り、`TodoRepository` インタフェースを作ってください。

#### 雛形コード

```java
package com.example.todo.domain.repository.todo;

import java.util.Collection;
import java.util.Optional;

import com.example.todo.domain.model.Todo;

/**
 * todo テーブルを操作する Repository（Todoチュートリアルと同じ）。
 * このインタフェースがそのまま MyBatis の Mapper になる（実装クラスは作らない）。
 * SQL は src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml に書く。
 */
public interface TodoRepository {

    // TODO: 「1.2 Repository」の表にある6つのメソッドを宣言する
    //       （メソッド名・引数・戻り値の型を、表と同じにする）
}
```

#### 実装ヒント

1. インタフェースのメソッドには、処理の中身（`{ … }`）を書きません。`Optional<Todo> findById(String todoId);` のように、`;` で終わります。
2. メソッド名は、XML の `id` と1文字でも違うと動きません。

### 演習3: SQL を XML に書く（難易度：基本）

#### 課題

`src/main/resources` の下に `com/example/todo/domain/repository/todo` フォルダを作り、`TodoRepository.xml` を作ってください。

- `src/main/resources` を右クリック →「新規」→「フォルダー」で、フォルダ名に `com/example/todo/domain/repository/todo` と入力すると、まとめて作れます。
- ファイルは「新規」→「ファイル」で、ファイル名を `TodoRepository.xml` にします。

#### 雛形コード

`resultMap` と `findById` は完成しています。これを見本に、残りの5つの SQL を書いてください。

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<!-- namespace は Repository インタフェースの完全修飾名と同じにする -->
<mapper namespace="com.example.todo.domain.repository.todo.TodoRepository">

    <!-- 列（todo_id）と Todo のフィールド（todoId）の対応 -->
    <resultMap id="todoResultMap" type="Todo">
        <id property="todoId" column="todo_id" />
        <result property="todoTitle" column="todo_title" />
        <result property="finished" column="finished" />
        <result property="createdAt" column="created_at" />
    </resultMap>

    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT
            todo_id,
            todo_title,
            finished,
            created_at
        FROM
            todo
        WHERE
            todo_id = #{todoId}
    </select>

    <!-- TODO: findAll：すべての ToDo を、作成日時の新しい順に取り出す。
         作成日時が同じものがあっても並び順が毎回変わらないよう、2番目の並べ替えの条件に todo_id を使う。
         結果は findById と同じ resultMap で Todo に入れる -->

    <!-- TODO: create：Todo の4つのフィールドの値を、todo テーブルに INSERT する。
         parameterType は Todo。値は #{todoId} のように、Todo のフィールド名で書く -->

    <!-- TODO: update：todo_id が一致する行の todo_title と finished を、Todo の値で UPDATE する。
         created_at（作成日時）は変えない -->

    <!-- TODO: delete：todo_id が一致する行を DELETE する。parameterType は Todo -->

    <!-- TODO: countByFinished：finished が引数と同じ行の件数を数える。
         引数は boolean、戻り値は long なので、parameterType="_boolean"、resultType="_long" と書く -->
</mapper>
```

#### 実装ヒント

1. `parameterType="Todo"` のとき、`#{todoTitle}` と書くと、MyBatis が `todo.getTodoTitle()` を呼んで値を取り出します。
2. `update` の戻り値は `boolean` です。MyBatis は「更新した行数」を返すので、1行以上更新できれば `true`、0行なら `false` になります。
3. `_boolean`・`_long` の `_` は、「`boolean`・`long` という基本型（プリミティブ型）」を表す MyBatis の書き方です。`_` を付けない `boolean` は、MyBatis では `Boolean`（ラッパークラス）のことになります。
4. XML の中で `<` を使うときは `&lt;` と書きます（XML のタグと区別するため）。今日の SQL では使いません。

### 演習4: Repository をテストする（難易度：応用）

#### 課題

Day12 で生成したプロジェクトには、テストを置く `src/test/java` フォルダがありません。先に作ります。

1. コマンドプロンプトで、アプリのフォルダにフォルダを作ります（Macは `cd ~/work/training/todo` と `mkdir -p src/test/java`）。

   ```
   cd /d C:\work\training\todo
   mkdir src\test\java
   ```

2. Eclipse でプロジェクト `todo` を右クリックし、「Maven」→「プロジェクトの更新」を選んで「OK」を押します。プロジェクトに `src/test/java` が表示されます。

次に、`src/test/java` の下にパッケージ `com.example.todo.domain.repository.todo` を作り、`TodoRepositoryTest` を作ってください。`// TODO:` の3つのテストを完成させます。

雛形のままだと、`// TODO:` の3つのテストは `fail("未実装…")` で **わざと失敗** します。テストを書いたら、その `fail(...)` の行を消してください。テストを書き忘れたまま「全部成功」にならないようにするためです。

#### 雛形コード

```java
package com.example.todo.domain.repository.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.fail;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;

/**
 * TodoRepository のテスト。実際の PostgreSQL（todo データベース）に接続して SQL を確認する。
 * テストごとにトランザクションをロールバックするので、データベースの中身は変わらない。
 */
@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class TodoRepositoryTest {

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    JdbcTemplate jdbcTemplate;

    @BeforeEach
    void setUp() {
        // ほかの人が作ったデータに影響されないよう、テストの中では todo を空にしてから始める（最後にロールバックされる）
        jdbcTemplate.update("DELETE FROM todo");
    }

    @Test
    void createしたToDoをfindByIdで取得できる() {
        Todo todo = newTodo("牛乳を買う", false, LocalDateTime.of(2026, 4, 1, 9, 0));
        todoRepository.create(todo);

        Optional<Todo> found = todoRepository.findById(todo.getTodoId());

        assertTrue(found.isPresent());
        assertEquals("牛乳を買う", found.get().getTodoTitle());
        assertFalse(found.get().isFinished());
        assertEquals(LocalDateTime.of(2026, 4, 1, 9, 0), found.get().getCreatedAt());
    }

    @Test
    void 存在しないIDならfindByIdは空を返す() {
        assertFalse(todoRepository.findById("no-such-id").isPresent());
    }

    @Test
    void findAllは作成日時の新しい順に返す() {
        // TODO: 作成日時が 2026-04-01 9:00 の「古い」と、2026-04-02 9:00 の「新しい」を、この順に create する
        // TODO: findAll の結果を List に入れ（new ArrayList<>(…)）、件数が2件で、1件目が「新しい」であることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 完了状態ごとに件数を数えられる() {
        // TODO: 未完了を2件、完了を1件 create する
        // TODO: countByFinished(false) が 2、countByFinished(true) が 1 であることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 更新できる() {
        Todo todo = newTodo("ToDo", false, LocalDateTime.now());
        Todo other = newTodo("ほかのToDo", false, LocalDateTime.now());
        todoRepository.create(todo);
        todoRepository.create(other);

        todo.setTodoTitle("変更後");
        todo.setFinished(true);
        assertTrue(todoRepository.update(todo));

        Todo updated = todoRepository.findById(todo.getTodoId()).orElseThrow();
        assertEquals("変更後", updated.getTodoTitle());
        assertTrue(updated.isFinished());

        // 更新していない ToDo は、変わらずに残っていること
        Todo notUpdated = todoRepository.findById(other.getTodoId()).orElseThrow();
        assertEquals("ほかのToDo", notUpdated.getTodoTitle());
        assertFalse(notUpdated.isFinished());
    }

    @Test
    void 削除できる() {
        // TODO: 2件 create してから、そのうちの1件だけを delete する
        // TODO: 消した方は findById で見つからなくなり、もう1件は残っていることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    /** テスト用の Todo を作る。ID は毎回違う UUID にする */
    private Todo newTodo(String title, boolean finished, LocalDateTime createdAt) {
        Todo todo = new Todo();
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setTodoTitle(title);
        todo.setFinished(finished);
        todo.setCreatedAt(createdAt);
        return todo;
    }
}
```

#### 動かし方

- Eclipse：`TodoRepositoryTest.java` を右クリック →「実行」→「JUnit テスト」。6つすべて緑になれば成功です（`fail("未実装…")` が残っていると、そのテストは赤になります）。
- コマンド：`（リポジトリ）\todo` フォルダで `mvn test` を実行し、`Tests run: 6, Failures: 0, Errors: 0` と表示されれば成功です。

どちらか一方で確かめれば十分です。今はテストのクラスが1つだけなので、全部を動かす `mvn test` でも6件です。コマンドの使い方と結果の読み方は、1.5節「テストの動かし方」にあります。

**テストの前に、PostgreSQL が動いていて、Day12 の `todo` テーブルがあることを確認してください。**
今日からは、`mvn package`（Day12 の war ファイルを作る手順）や Eclipse の「Maven install」でも、途中でこのテストが動きます。PostgreSQL を止めているとテストが失敗し、war ファイルも作られないので注意してください。

#### 実装ヒント

1. テストが失敗したら、まずコンソールの **いちばん下の `Caused by:`** を読みます。よくある原因と対処は、解答ページの「よくあるエラー」にまとめています。
2. コンソールには、MyBatis が実行した SQL が表示されます（ブランクプロジェクトの `logback.xml` で、`com.example.todo.domain.repository` のログを出す設定になっているため）。

   ```
   ==>  Preparing: SELECT todo_id, todo_title, finished, created_at FROM todo WHERE todo_id = ?
   ==> Parameters: no-such-id(String)
   ```

   `#{todoId}` の部分が `?` になり、値が別に渡されていることが分かります。SQL が思ったとおりに組み立てられているかを確かめるのに使ってください。
3. 「更新できる」「削除できる」のテストでは、対象の ToDo のほかに、もう1件作っています。`UPDATE` や `DELETE` に `WHERE` を書き忘れると、**全部の行** が変わったり消えたりします。ToDo が1件しかないと、それに気付けません。

### 演習5: `#{…}` と `${…}` の違いを考える（難易度：応用）

#### 課題

次の2つの `findById` の書き方について、質問に答えてください。

```xml
<!-- A -->
WHERE todo_id = #{todoId}

<!-- B（使ってはいけない書き方） -->
WHERE todo_id = '${todoId}'
```

1. 引数 `todoId` に `abc` が渡されたとき、A と B で、データベースに送られる SQL はそれぞれどうなりますか。
2. 引数 `todoId` に `' OR '1'='1` が渡されたとき、B の SQL はどうなり、何が起きますか。A ではどうなりますか。
3. Phase2 の Day10 で学んだ「SQLインジェクション対策」のどれに当たりますか。

---

## 解説と補足

### 今日作ったファイル

```
src/main/java/com/example/todo/domain/model/Todo.java
src/main/java/com/example/todo/domain/repository/todo/TodoRepository.java
src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml
src/test/java/com/example/todo/domain/repository/todo/TodoRepositoryTest.java
```

### 冒頭のテストを読み直す

冒頭のテストとログを、もう一度見てください。`todoRepository.create(todo)` から `INSERT` までの間に、今日作ったものが、次の順に使われています。

1. `todo`：登録する1件分のデータ（演習1の `Todo`）
2. `create`：呼び出す約束（演習2の `TodoRepository`）
3. `INSERT INTO todo …`：`id="create"` に書いた SQL（演習3の `TodoRepository.xml`）

読み戻す `findById` も同じです。メソッドの名前から XML の `id` を探せば、どの SQL が動くかが分かります。

### なぜ下の層からテストするのか

明日（Day14）作る Service は、今日作った Repository を使います。Repository の SQL が間違っていると、Service のテストも、画面の動作もおかしくなり、どこが原因なのか探すのが大変になります。下の層から1つずつテストで確かめておけば、上の層で問題が起きたときに「Repository は大丈夫」と分かっているので、原因を絞り込めます。
