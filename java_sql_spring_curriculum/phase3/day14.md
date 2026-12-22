---
layout: default
title: "Day 14: Service層（業務ルール、例外、トランザクション、Mockitoによるテスト）"
---
# Day 14: Service層（業務ルール、例外、トランザクション、Mockitoによるテスト）

## 学習の目的と背景

Day13 で、データベースを読み書きする `TodoRepository` を作りました。今日は、その上に **業務の処理** を担当する `TodoService` を作ります。

Repository は「言われたとおりに SQL を実行する」だけで、それをしてよいかどうかは判断しません。「未完了の ToDo は5件まで」「完了済みの ToDo は完了にできない」といった **業務のルール** を守るのが Service の仕事です。

| 作るもの | 役割 |
|---|---|
| `TodoService` | 業務処理の約束（インタフェース） |
| `TodoServiceImpl` | 業務処理の中身。業務ルールを確かめ、Repository を呼ぶ |
| `TodoServiceImplTest` | 業務ルールが守られているかのテスト。Repository は **モック**（偽物）に置き換える |

**前提**

- Day13 の演習が終わっていること（`Todo`、`TodoRepository`、`TodoRepository.xml`）
- Day10 のトランザクション（`BEGIN`・`COMMIT`・`ROLLBACK`）
- Day11 の DI と AOP
- 今日の作業用のブランチ（`day14`）を作っておくこと（前の日のプルリクエストがまだマージされていないときは、[Gitによる資産管理](../phase0/git.md)の「8.2 前の日のレビューを待っているときの始め方」の手順で作ります）

---

## 1. Service の役割

### 1.1 業務ルール

1周目で守る業務ルールは、次の2つです（Todoチュートリアルと同じ。全体は[カリキュラム統一仕様](../spec.md)の「5.2 業務ルール」）。

| No | ルール | 違反したとき |
|---|---|---|
| B01 | 未完了の ToDo は **5件まで** | 作成できない（業務エラー） |
| B02 | 完了済みの ToDo は完了にできない | 完了にできない（業務エラー） |

ほかに、「指定された ID の ToDo がない」ときも、エラーにします。

### 1.2 作るメソッド

| メソッド | やること |
|---|---|
| `findAll()` | 全件を返す（Repository の `findAll` をそのまま呼ぶ） |
| `create(Todo todo)` | B01 を確かめてから、ID・作成日時・未完了を設定して登録し、登録した `Todo` を返す |
| `finish(String todoId)` | ID で ToDo を探し（なければエラー）、B02 を確かめてから完了にして更新し、更新した `Todo` を返す |
| `delete(String todoId)` | ID で ToDo を探し（なければエラー）、削除する |

**ID と作成日時は Service で決めます。** 画面から送られてくる値は、利用者が書き換えられる（ブラウザの開発者ツールでも簡単に変えられる）からです。ID は `UUID.randomUUID().toString()`（重なることがまずない、36文字のランダムな文字列）、作成日時は `LocalDateTime.now()` で決めます。

### 1.3 インタフェースと実装クラスに分ける

TERASOLUNA では、Service を **インタフェース**（`TodoService`）と **実装クラス**（`TodoServiceImpl`）に分けます。

- Controller（Day15）は `TodoService` インタフェースだけを知っていて、DI で `TodoServiceImpl` を受け取ります。
- `@Service` は実装クラスの方に付けます。

**なぜ分けるのか**

この形が広まったのには、次の理由がありました。

| 理由 | 内容 |
|---|---|
| 代理のクラス（プロキシ）を作るため | Java に最初から入っている代理を作る仕組みは、インタフェースがないと使えません。`@Transactional` のような AOP の処理を足すには、インタフェースが必要でした |
| テストで偽物に差し替えるため | 呼び出す側のテストで、本物の Service の代わりに、インタフェースを実装した偽物を渡せます |
| 約束と中身を分けるため | 「何ができるか」をインタフェースに、「どうやるか」を実装クラスに書きます。呼び出す側は約束だけを見ればよく、中身を変えても影響を受けません |

ただし、**今は、分けなくても技術的には動きます。** Spring はクラスからも代理を作れます（Day11 の `TaskService` は、インタフェースのないクラスでした）。モックも、クラスから作れます。実装クラスが1つしかない Service では、分けずに書く現場もあります。

この教材では、TERASOLUNA のガイドラインと、現場でよく見るコードがこの形なので、それに合わせています。分けてあると、コードを追うときに、インタフェースから実装クラスへ移るひと手間がかかります。その移り方が、下の「処理の追い方」です。

> Repository はインタフェースだけでした（実装は MyBatis が作る）が、Service は自分で実装クラスを書きます。

<!-- 上の囲みと、次の囲みを分ける -->

> **処理の追い方：`TodoService` から `TodoServiceImpl` へ**
>
> Controller（Day15）のコードには `TodoService` しか出てきません。中身を見たいときは、`todoService.create(todo)` の `create` にカーソルを置いて `Ctrl + T`（Mac は `Command + T`）を押し、`TodoServiceImpl` に飛びます。動きを見たいときは、そこにブレークポイントを置きます（手順は [Day11 の2.4節「処理の追い方」](day11#24-処理の追い方)）。
>
> Day15 でアプリを動かして止めると、コールスタックの `TodoServiceImpl` と `TodoController` の間に、代理のクラス（`$Proxy38` のような名前）と `TransactionInterceptor` が見えます。3節「トランザクション」で説明する処理をしているクラスです。今日のテストは Spring を使わずに `TodoServiceImpl` を直接呼ぶので、まだ出てきません。

---

## 2. 業務エラーの例外

業務ルールに違反したときは、**例外** を投げて処理を止めます（Phase1 の Day4 で学んだ例外処理です）。TERASOLUNA の共通ライブラリには、業務アプリでよく使う例外が用意されているので、自分で例外クラスを作らずにこれを使います。

| 例外 | 使う場面 | 画面での扱い（Day15） |
|---|---|---|
| `org.terasoluna.gfw.common.exception.BusinessException` | 業務ルールに違反した（B01、B02） | 同じ画面に戻して、メッセージを表示する |
| `org.terasoluna.gfw.common.exception.ResourceNotFoundException` | 指定されたデータがない | 「見つかりません」のエラー画面（404）を表示する |

どちらも、画面に表示するメッセージを **`ResultMessages`** という入れ物に入れて渡します。

次は、別のアプリの例です。Phase2 で使った部門（`departments`）と従業員（`employees`）に、「部門の下に、別の部門を置ける」ことを足したアプリを考えます。「従業員か、下の部門が残っている部門は、削除できない」というルールを確かめます。

```java
ResultMessages messages = ResultMessages.error();          // エラーのメッセージの入れ物を作る
if (employeeCount > 0) {
    messages.add(ResultMessage.fromText("[E101] The department still has employees."));  // 文言を入れる
}
if (childDepartmentCount > 0) {
    messages.add(ResultMessage.fromText("[E102] The department still has child departments."));
}
if (messages.isNotEmpty()) {                               // メッセージが1つでも入っていたら
    throw new BusinessException(messages);                 // 例外に入れて投げる
}
```

入れ物なので、この例のように、メッセージを2つ以上入れることもできます。

- `ResultMessages.error()` で「エラーの」メッセージの入れ物を作ります。ほかに `success()`（成功）、`info()` などがあります。
- `ResultMessage.fromText("…")` で、文言をそのまま入れます。1周目は Todoチュートリアルと同じく、文言を英語で直接書きます。Day17 で、メッセージをファイルに移します。
- `BusinessException` と `ResourceNotFoundException` は、どちらも `RuntimeException`（**非チェック例外**）の仲間です。メソッドに `throws` を書かなくても投げられます。

---

## 3. トランザクション

`TodoServiceImpl` のクラスに **`@Transactional`** を付けると、Service のメソッド1回が、データベースの **1つのトランザクション** になります。

- メソッドが最後まで終われば **コミット**（確定）、`RuntimeException` が投げられれば **ロールバック**（取り消し）されます。
- 例えば、「ToDo を登録したあとで、別の表も更新する」処理の途中で例外が起きても、登録まで取り消されるので、データが中途半端な状態になりません（Day10 で学んだ原子性）。
- `@Transactional(readOnly = true)` は、「このメソッドはデータを読むだけ」という印です。`findAll` のように読むだけのメソッドに付けます。

**`readOnly = true` を、データを変えるメソッドに付けてはいけません。** 読み取り専用のトランザクションになり、その中で `INSERT`・`UPDATE`・`DELETE` を実行すると、PostgreSQL がエラーにするからです。例えば `finish` に付けると、完了にできず、ログに次のエラーが出ます。

```text
org.postgresql.util.PSQLException: ERROR: cannot execute UPDATE in a read-only transaction
```

逆に、読むだけのメソッドに `readOnly = true` を付け忘れても、アプリは同じように動きます。**付け忘れても動きますが、付けてはいけない所に付けると動きません。** データベースにつながない今日のテストでは、どちらの間違いも見つかりません。

`@Transactional` は、Day11 で学んだ **AOP** で動いています。Spring が `TodoServiceImpl` の代理のクラスを作り、「トランザクションを始める → 本物のメソッドを呼ぶ → コミットかロールバック」を自動で行います。自分で `BEGIN` や `COMMIT` を書く必要はありません。

**`@Transactional` を付け忘れても、エラーにはなりません。** アプリは動き、今日のテストも全部成功します（今日のテストは Spring を使わないので、`@Transactional` も働きません）。途中で例外が起きて、取り消されるはずのデータが残ったときに、初めて分かります。そこで、付いているかどうかは、**トランザクションを始めたログ** で確かめます。ログが出るのはアプリを動かしたときなので、画面ができる Day15 の演習6「ブラウザで動かす」で確かめます。

> トランザクションの範囲は **Service のメソッド** にします。Repository の1メソッドごとではなく、業務の処理1回をまとめて確定・取り消しするためです。

---

## 4. Mockito を使った Service のテスト

### 4.1 テストは、いつも同じ3段で書く

Service のテストで確かめたいのは「業務ルールが守られているか」です。データベースの中身に左右されず、速く、何回でも同じ結果になるように、Repository を **モック**（決められたとおりに動く偽物）に置き換えます。そのためのライブラリが **Mockito** です（ブランクプロジェクトに最初から入っています）。

テストは、いつも次の3段で書きます。

| 段 | やること | 使うもの |
|---|---|---|
| 1. 場面を作る | モックに、何を返すかを決めておく | `when(…).thenReturn(…)` |
| 2. 動かす | Service のメソッドを1回呼ぶ | `departmentService.delete(10)` など |
| 3. 確かめる | 結果と、モックの呼ばれ方を見る | `assertEquals`、`assertThrows`、`verify` |

次は、2節「業務エラーの例外」の部門のアプリの例です。`DepartmentServiceImpl` の `delete` は、`employeeRepository` で従業員の人数を数え、0人なら `departmentRepository` で部門を削除します（短くするため、下の部門の確認は省いています）。

```java
@ExtendWith(MockitoExtension.class)       // Mockito を使う
class DepartmentServiceImplTest {

    @Mock                                  // DepartmentRepository の偽物を作る
    DepartmentRepository departmentRepository;

    @Mock                                  // EmployeeRepository の偽物を作る
    EmployeeRepository employeeRepository;

    @InjectMocks                           // 2つの偽物をコンストラクタに渡して DepartmentServiceImpl を作る
    DepartmentServiceImpl departmentService;

    @Test
    void delete_従業員がいなければ部門を削除できる() {
        // 1. 場面を作る：部門 10 の人数を聞かれたら 0 を返す、と偽物に教える
        when(employeeRepository.countByDepartmentId(10)).thenReturn(0L);

        // 2. 動かす
        departmentService.delete(10);

        // 3. 確かめる：部門 10 の削除が呼ばれたこと
        verify(departmentRepository).deleteById(10);
    }
}
```

**`when` と `verify` は、書く場所も役割も違います。**

- `when` は、動かす **前** に書きます。モックに何を返させるかを決めて、場面を作ります。
- `verify` は、動かした **あと** に書きます。モックのメソッドが呼ばれたか、呼ばれなかったかを確かめます。

**`when` で何も決めなければ、モックは空の値を返します。** 数なら `0`、`boolean` なら `false`、`Optional` なら空の `Optional`、`List` なら空のリスト、`String` や自分で作ったクラスなら `null` です。上の例の `when` は、消しても人数が `0` になるので、テストは成功します。それでも書いているのは、「従業員が0人の場面」だと、読む人に伝えるためです。

これは、うまくいく場合のテストです。業務エラーになる場合のテストでは、次の表の `assertThrows` と `never()` も使います。

| 書き方 | 意味 |
|---|---|
| `when(偽物.メソッド(引数)).thenReturn(値)` | そのメソッドが呼ばれたら、この値を返す |
| `verify(偽物).メソッド(引数)` | そのメソッドが（1回）呼ばれたことを確かめる |
| `verify(偽物, never()).メソッド(any())` | そのメソッドが一度も呼ばれていないことを確かめる（`any()` は「どんな引数でも」） |
| `assertThrows(例外.class, () -> 処理)` | 処理を実行すると、その例外が投げられることを確かめる。投げられた例外を戻り値で受け取れる |

`assertThrows` は、Mockito ではなく JUnit のメソッドです。例えば、`NumberFormatException e = assertThrows(NumberFormatException.class, () -> Integer.parseInt("abc"));` と書くと、`abc` を数に変えようとして例外が投げられることを確かめ、その例外を `e` で受け取れます。`e.getMessage()` のように、例外の中身も確かめられます。

DIコンテナも PostgreSQL も使わないので、テストは一瞬で終わります。Day11 の `TaskServiceTest` でテスト用の部品を渡したのと同じ考え方を、Mockito で手軽に行っています。

### 4.2 何をテストするかを決める

**業務ルール1つにつき、守られる場合と、破られる場合を1つずつ** 書きます。「何件まで」のような数の決まりは、**境目の両側** を書きます。`>=` と `>` の書き間違いは、境目の値で動かさないと見つからないからです。

部門のアプリなら、次のようになります。2つ目のルールは、説明のために足したものです。

| 業務ルール | 守られる場合 | 破られる場合 |
|---|---|---|
| 従業員がいる部門は、削除できない | 従業員が0人：削除できる | 従業員が1人：業務エラー |
| 1つの部門の下に置ける部門は、10個まで | 今9個：もう1つ追加できる | 今10個：業務エラー |

演習3のテストの名前に「4件」と「5件」があるのも、「未完了は5件まで」（B01）の境目の両側だからです。

場面が決まったら、**確かめる内容** は、次の3つの問いで決めます。全部に答えが要るわけではなく、その場面に当てはまるものだけを書きます。

| 問い | 確かめ方 | 部門のアプリの例 |
|---|---|---|
| 何が返ってきたか | `assertEquals` など | 追加した部門に、ID が付いている |
| どんなエラーになったか | `assertThrows` と、例外の中のメッセージ | 業務エラーになり、メッセージが「従業員が残っている」ことを表している |
| やってはいけないことを、やっていないか | `verify(…, never())` | 業務エラーのときに、部門の削除が呼ばれていない |

3つ目は、忘れやすい問いです。エラーを投げていても、その前に削除や登録をしていたら、正しい処理とはいえません。

**Service のテストで見ないもの** もあります。ほかの層のテストの役目です。

| 見ないもの | どこで確かめるか |
|---|---|
| SQL が正しいか | Repository のテスト（Day13） |
| URL から Service までがつながり、正しい画面を選ぶか | Controller のテスト（Day15） |

モックを使うのが Service のテストだけなのはなぜかは、3つの層のテストがそろう [Day15](day15) の8節「層ごとのテストのやり方と、選んだ理由」で説明します。

---

## 実践課題（演習）

### 演習1: Service のインタフェースを作る（難易度：基本）

#### 課題

`src/main/java` の下にパッケージ `com.example.todo.domain.service.todo` を作り、`TodoService` インタフェースを作ってください。

#### 雛形コード

```java
package com.example.todo.domain.service.todo;

import java.util.Collection;

import com.example.todo.domain.model.Todo;

/**
 * ToDoの業務処理（Todoチュートリアルと同じ）。
 */
public interface TodoService {

    // TODO: 「1.2 作るメソッド」の表にある4つのメソッドを宣言する
    //       findAll は Collection<Todo>、create と finish は Todo を返す。delete は戻り値なし
}
```

### 演習2: Service の実装クラスを作る（難易度：応用）

#### 課題

同じパッケージに `TodoServiceImpl` を作り、`// TODO:` を埋めてください。ID で ToDo を探す `findOne` は、`finish` と `delete` の両方で使うので、`private` のメソッドにしてあります（完成しています）。

#### 雛形コード

```java
package com.example.todo.domain.service.todo;

import java.time.LocalDateTime;
import java.util.Collection;
import java.util.UUID;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;
import org.terasoluna.gfw.common.message.ResultMessage;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;

// TODO: Service の Bean にするアノテーションと、メソッドをトランザクションにするアノテーションを付ける
public class TodoServiceImpl implements TodoService {

    /** 業務ルール B01：未完了のToDoの上限。 */
    private static final long MAX_UNFINISHED_COUNT = 5;

    private final TodoRepository todoRepository;

    // TODO: TodoRepository をコンストラクタで受け取る

    /** ID で ToDo を探す。なければ ResourceNotFoundException。 */
    private Todo findOne(String todoId) {
        return todoRepository.findById(todoId).orElseThrow(() -> {
            ResultMessages messages = ResultMessages.error();
            messages.add(ResultMessage.fromText(
                    "[E404] The requested Todo is not found. (id=" + todoId + ")"));
            return new ResourceNotFoundException(messages);
        });
    }

    @Override
    // TODO: 読むだけのメソッドであることを表す指定を付ける
    public Collection<Todo> findAll() {
        // TODO: Repository の findAll の結果を返す
        return null;
    }

    @Override
    public Todo create(Todo todo) {
        // TODO: B01：未完了の件数を Repository で数え、MAX_UNFINISHED_COUNT 以上なら BusinessException を投げる
        //       メッセージは "[E001] The count of un-finished Todo must not be over 5."
        //       （5 の部分は MAX_UNFINISHED_COUNT を使って組み立てる）

        // TODO: ID（UUID）、作成日時（現在の日時）、完了状態（未完了）を設定する

        // TODO: Repository で登録し、登録した todo を返す
        return null;
    }

    @Override
    public Todo finish(String todoId) {
        // TODO: findOne で ToDo を探す
        // TODO: B02：すでに完了していたら BusinessException を投げる
        //       メッセージは "[E002] The requested Todo is already finished. (id=" + todoId + ")"
        // TODO: 完了にして Repository で更新し、その todo を返す
        return null;
    }

    @Override
    public void delete(String todoId) {
        // TODO: findOne で ToDo を探し、Repository で削除する
    }
}
```

#### 実装ヒント

1. `orElseThrow(() -> { …; return 例外; })` は、「`Optional` が空なら、ラムダ式が返した例外を投げる」という書き方です。`findOne` の中で使っています。
2. `B01` の件数は、`todoRepository.countByFinished(false)`（未完了の件数）で数えます。
3. メッセージの文字列は、テストで `[E001]` などで始まるかを確かめます。先頭の番号を間違えないようにしてください。

### 演習3: Service をテストする（難易度：応用）

#### 課題

`src/test/java` の下にパッケージ `com.example.todo.domain.service.todo` を作り、`TodoServiceImplTest` を作ってください。`// TODO:` の3つのテストを完成させます。雛形のままだと、その3つは `fail("未実装…")` で **わざと失敗** します。書いたら `fail(...)` の行を消してください。

#### 雛形コード

```java
package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.fail;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Optional;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * TodoServiceImpl の単体テスト。Repository はモック（偽物）に置き換えて、業務ルールだけを確認する。
 */
@ExtendWith(MockitoExtension.class)
class TodoServiceImplTest {

    @Mock
    TodoRepository todoRepository;

    @InjectMocks
    TodoServiceImpl todoService;

    @Test
    void create_未完了が4件なら作成でき_IDと作成日時が入る() {
        when(todoRepository.countByFinished(false)).thenReturn(4L);
        Todo todo = new Todo();
        todo.setTodoTitle("新しいToDo");
        todo.setFinished(true);     // 完了済みで渡しても、未完了で作られることを確かめるため

        Todo created = todoService.create(todo);

        assertNotNull(created.getTodoId());
        assertEquals(36, created.getTodoId().length(), "UUID は36文字");
        assertNotNull(created.getCreatedAt());
        assertFalse(created.isFinished());
        verify(todoRepository).create(todo);
    }

    @Test
    void create_未完了が5件なら作成できない_B01() {
        // TODO: 未完了の件数が 5 になるようにモックを設定する
        // TODO: create で BusinessException が投げられ、メッセージが "[E001]" で始まることを確かめる
        //       （e.getResultMessages().getList().get(0).getText() でメッセージの文言が取れる）
        // TODO: Repository の create が一度も呼ばれていないことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void finish_未完了なら完了にできる() {
        Todo todo = todo("id-1", false);
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo));

        Todo finished = todoService.finish("id-1");

        assertTrue(finished.isFinished());
        verify(todoRepository).update(todo);
    }

    @Test
    void finish_完了済みなら業務エラー_B02() {
        // TODO: findById("id-1") で「完了済みの ToDo」が返るようにモックを設定する（下の todo メソッドを使う）
        // TODO: finish で BusinessException が投げられ、メッセージが "[E002]" で始まることを確かめる
        // TODO: Repository の update が一度も呼ばれていないことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void finish_存在しないToDoはResourceNotFoundException() {
        // TODO: findById("no-such-id") で空の Optional が返るようにモックを設定する
        // TODO: finish で ResourceNotFoundException が投げられることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void delete_ToDoを削除できる() {
        Todo todo = todo("id-1", false);
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo));

        todoService.delete("id-1");

        verify(todoRepository).delete(todo);
    }

    /** テスト用の Todo を作る。 */
    private Todo todo(String todoId, boolean finished) {
        Todo todo = new Todo();
        todo.setTodoId(todoId);
        todo.setTodoTitle("ToDo");
        todo.setFinished(finished);
        return todo;
    }
}
```

#### 動かし方

- `TodoServiceImplTest.java` を右クリック →「実行」→「JUnit テスト」。6つすべて緑になれば成功です。PostgreSQL は使いません。コマンドでも同じことができます。`（リポジトリ）\todo` フォルダで `mvn test -Dtest=TodoServiceImplTest` を実行すると、このクラスだけが動き、`Tests run: 6` になります（[Day13](day13) の1.5節「テストの動かし方」）。
- `（リポジトリ）\todo` フォルダで `mvn test` を実行すると、Day13 の `TodoRepositoryTest` と合わせて `Tests run: 12, Failures: 0, Errors: 0` になります（こちらは PostgreSQL が必要です）。

#### 実装ヒント

1. `when` で設定していないメソッドは、空の値を返します（4.1節「テストは、いつも同じ3段で書く」）。
2. `when` で設定したのにテストの中で一度も呼ばれなかった設定があると、`UnnecessaryStubbingException` というエラーになります（いらない設定を書いていないかの確認です）。
3. `verify(todoRepository).create(todo)` は、「`create` が、ちょうどこの `todo` オブジェクトを引数にして呼ばれた」ことを確かめます。

### 演習4: テストが全部通っても、5件を守れるか（難易度：応用）

#### 課題

演習3のテストが、全部緑になりました。「未完了が5件なら作成できない」ことも、テストで確かめてあります。これで、未完了は必ず5件までになるでしょうか。

次の場面を、実際に動かして確かめます。

> 未完了の ToDo が4件あります。同じ人が、ブラウザのタブを2つ開いていて、ほぼ同時に「作成」ボタンを押しました。

画面はまだないので、`TodoServiceImpl` の `create` がデータベースに送る SQL を、`psql` から1つずつ打ちます。`psql` を2つ使い、A・B をそれぞれのタブからのリクエストに見立てます。

| `create` の中の動き | `psql` で打つもの |
|---|---|
| `@Transactional` がトランザクションを始める | `BEGIN;` |
| `countByFinished(false)` で、未完了の件数を数える | `SELECT COUNT(*) …` |
| 5件以上なら業務エラー、4件以下なら先へ進む | 出た件数を見て、自分で判断する |
| `todoRepository.create(todo)` で登録する | `INSERT INTO todo_race …` |
| メソッドが終わり、`@Transactional` が確定する | `COMMIT;` |

**準備**

1. コマンドプロンプト（Mac はターミナル）を2つ開き、どちらでも次を実行します（パスワードは `todo`）。この2つを A・B と呼びます。

   ```
   psql -h localhost -U todo -d todo
   ```

2. A で、練習用のテーブル `todo_race` を作ります。`LIKE todo INCLUDING ALL` は、「`todo` と同じ列と制約で作る」という意味です。中身はコピーされないので、空のテーブルになります。`todo` に入っているデータには触りません。

   ```sql
   DROP TABLE IF EXISTS todo_race;
   CREATE TABLE todo_race (LIKE todo INCLUDING ALL);
   ```

3. A で、未完了の ToDo を4件入れます。

   ```sql
   INSERT INTO todo_race (todo_id, todo_title, finished, created_at) VALUES
   ('race-1', 'ToDo1', false, now()),
   ('race-2', 'ToDo2', false, now()),
   ('race-3', 'ToDo3', false, now()),
   ('race-4', 'ToDo4', false, now());
   ```

4. 次の表をメモに写し、動かす前に「予想」を書きます。

   | 見るところ | 予想 | 実際 |
   |---|---|---|
   | ① で A が数えた件数 | | |
   | ② で B が数えた件数 | | |
   | ⑤ で数えた、最後の未完了の件数 | | |

**動かす**

①から順に、A と B で交互に実行します。

**① A**：トランザクションを始めて、未完了を数える

```sql
BEGIN;
SELECT COUNT(*) FROM todo_race WHERE finished = false;
```

**② B**：同じように、トランザクションを始めて、未完了を数える

```sql
BEGIN;
SELECT COUNT(*) FROM todo_race WHERE finished = false;
```

**③ A**：4件以下だったら、登録して、確定する

```sql
INSERT INTO todo_race (todo_id, todo_title, finished, created_at) VALUES ('race-a', 'ToDo A', false, now());
COMMIT;
```

**④ B**：②で数えた件数が4件以下だったら、登録して、確定する

```sql
INSERT INTO todo_race (todo_id, todo_title, finished, created_at) VALUES ('race-b', 'ToDo B', false, now());
COMMIT;
```

**⑤ A**：最後の未完了の件数を数える

```sql
SELECT COUNT(*) FROM todo_race WHERE finished = false;
```

表の「実際」を埋めたら、A で練習用のテーブルを消し、A も B も `\q` で終わります。

```sql
DROP TABLE todo_race;
```

**説明する**

観察した結果を使って、次の3つに答えてください。

1. A も B も、件数を確かめてから登録しました。それでも最後の件数がそうなったのは、なぜですか。
2. `create_未完了が5件なら作成できない_B01` のテストは、緑のままです。このテストが確かめていることと、確かめていないことは、それぞれ何ですか。
3. Day10 の送金では、確かめたあとで残高が変わっても、`CHECK (balance >= 0)` がマイナスを止めました。「未完了は5件まで」も、`todo` テーブルの `CHECK` で止められるでしょうか。

**今日は、ここまでにします。** `TodoServiceImpl` は直しません。1周目のアプリには、この問題が残ったままになります。Day17 で行ロックを加え、用意された同時実行テストで6件目を防げることを確かめます。

---

## 解説と補足

### 今日作ったファイル

```
src/main/java/com/example/todo/domain/service/todo/TodoService.java
src/main/java/com/example/todo/domain/service/todo/TodoServiceImpl.java
src/test/java/com/example/todo/domain/service/todo/TodoServiceImplTest.java
```

### Repository のテストと Service のテストの違い

| | Repository のテスト（Day13） | Service のテスト（今日） |
|---|---|---|
| 確かめること | SQL が正しく動くか | 業務ルールが守られているか |
| データベース | 本物の PostgreSQL を使う | 使わない（Repository をモックにする） |
| DIコンテナ | 起動する（`@SpringJUnitConfig`） | 起動しない（`@ExtendWith(MockitoExtension.class)`） |
| 速さ | 数秒 | 一瞬 |

それぞれの層を、その層の役割に合った方法でテストします。Controller も加えた3つの層の比べ方は、[Day15](day15) の8節「層ごとのテストのやり方と、選んだ理由」にあります。
