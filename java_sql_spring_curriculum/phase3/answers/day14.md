---
layout: default
title: "Day 14: Service層（業務ルール、例外、トランザクション、Mockitoによるテスト） - 解答例"
---
# Day 14: Service層（業務ルール、例外、トランザクション、Mockitoによるテスト） - 解答例

このページのコードは、1周目の完成版 [`reference-app/round1`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/round1) から取っています。GitHub Actions で、Day14 の時点の状態（完成版から Day15 以降のファイルを除いたもの）でもビルドとテストが通ることを毎回確かめています。

## 演習1: Service のインタフェースを作る

### `src/main/java/com/example/todo/domain/service/todo/TodoService.java`

```java
package com.example.todo.domain.service.todo;

import java.util.Collection;

import com.example.todo.domain.model.Todo;

/**
 * ToDoの業務処理（Todoチュートリアルと同じ）。
 */
public interface TodoService {

    Collection<Todo> findAll();

    Todo create(Todo todo);

    Todo finish(String todoId);

    void delete(String todoId);
}
```

## 演習2: Service の実装クラスを作る

### `src/main/java/com/example/todo/domain/service/todo/TodoServiceImpl.java`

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

@Service
@Transactional
public class TodoServiceImpl implements TodoService {

    /** 業務ルール B01：未完了のToDoの上限。 */
    private static final long MAX_UNFINISHED_COUNT = 5;

    private final TodoRepository todoRepository;

    public TodoServiceImpl(TodoRepository todoRepository) {
        this.todoRepository = todoRepository;
    }

    private Todo findOne(String todoId) {
        return todoRepository.findById(todoId).orElseThrow(() -> {
            ResultMessages messages = ResultMessages.error();
            messages.add(ResultMessage.fromText(
                    "[E404] The requested Todo is not found. (id=" + todoId + ")"));
            return new ResourceNotFoundException(messages);
        });
    }

    @Override
    @Transactional(readOnly = true)
    public Collection<Todo> findAll() {
        return todoRepository.findAll();
    }

    @Override
    public Todo create(Todo todo) {
        // B01：未完了のToDoは5件まで
        long unfinishedCount = todoRepository.countByFinished(false);
        if (unfinishedCount >= MAX_UNFINISHED_COUNT) {
            ResultMessages messages = ResultMessages.error();
            messages.add(ResultMessage.fromText(
                    "[E001] The count of un-finished Todo must not be over " + MAX_UNFINISHED_COUNT + "."));
            throw new BusinessException(messages);
        }

        // IDと作成日時は、画面から受け取らずにここで決める
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setCreatedAt(LocalDateTime.now());
        todo.setFinished(false);

        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo finish(String todoId) {
        Todo todo = findOne(todoId);
        // B02：完了済みのToDoは完了にできない
        if (todo.isFinished()) {
            ResultMessages messages = ResultMessages.error();
            messages.add(ResultMessage.fromText(
                    "[E002] The requested Todo is already finished. (id=" + todoId + ")"));
            throw new BusinessException(messages);
        }
        todo.setFinished(true);
        todoRepository.update(todo);
        return todo;
    }

    @Override
    public void delete(String todoId) {
        Todo todo = findOne(todoId);
        todoRepository.delete(todo);
    }
}
```

### 解説

1. **`@Service` と `@Transactional`**：`@Service` で Bean になり、Controller（Day15）にコンストラクタで渡せるようになります。クラスに付けた `@Transactional` は、すべての public メソッドに効きます。`findAll` には `@Transactional(readOnly = true)` を付けて、読むだけのメソッドであることを示しています（メソッドに付けた指定が、クラスの指定より優先されます）。
2. **B01 の判定は `>=`**：上限が5件なので、「今の未完了が5件以上なら、6件目は作れない」という判定になります。`>` と書くと、5件あるときに6件目が作れてしまいます。境目の値（4件と5件）をテストで確かめるのはこのためです。
3. **ID・作成日時・完了状態を Service で設定する**：画面から送られた `Todo` に何が入っていても、ここで上書きします。`finished` も `false` にしておくと、「作ったときから完了済み」という ToDo は作れません。演習3のテストで、`setFinished(true)` にした `Todo` を渡しているのは、この行の書き忘れに気付くためです（`boolean` の初期値は `false` なので、何も入れずに渡すと、書き忘れていてもテストが成功します）。
4. **`finish` と `delete` で `findOne` を使う**：ID の ToDo がなければ `ResourceNotFoundException` を投げる処理を、1か所にまとめています。

## 演習3: Service をテストする

### `src/test/java/com/example/todo/domain/service/todo/TodoServiceImplTest.java`

```java
package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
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
        when(todoRepository.countByFinished(false)).thenReturn(5L);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.create(new Todo()));

        assertTrue(e.getResultMessages().getList().get(0).getText().startsWith("[E001]"));
        verify(todoRepository, never()).create(any());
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
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", true)));

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.finish("id-1"));

        assertTrue(e.getResultMessages().getList().get(0).getText().startsWith("[E002]"));
        verify(todoRepository, never()).update(any());
    }

    @Test
    void finish_存在しないToDoはResourceNotFoundException() {
        when(todoRepository.findById("no-such-id")).thenReturn(Optional.empty());

        assertThrows(ResourceNotFoundException.class, () -> todoService.finish("no-such-id"));
    }

    @Test
    void delete_ToDoを削除できる() {
        Todo todo = todo("id-1", false);
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo));

        todoService.delete("id-1");

        verify(todoRepository).delete(todo);
    }

    private Todo todo(String todoId, boolean finished) {
        Todo todo = new Todo();
        todo.setTodoId(todoId);
        todo.setTodoTitle("ToDo");
        todo.setFinished(finished);
        return todo;
    }
}
```

### 実行結果

```
[INFO] Tests run: 6, Failures: 0, Errors: 0, Skipped: 0 -- in com.example.todo.domain.service.todo.TodoServiceImplTest
```

### 解説

1. **業務エラーのテストでは、「エラーになった」ことと「データを変えていない」ことの両方を確かめます。** `assertThrows` だけだと、例外を投げる前に `create` を呼んでしまうバグ（登録してから例外を投げる）を見逃します。`verify(todoRepository, never()).create(any())` で、登録していないことも確かめます。
2. **メッセージの先頭を確かめる理由**：`BusinessException` は B01 でも B02 でも投げられます。`[E001]`・`[E002]` で始まることを確かめると、「別のルールのエラーになっていた」という間違いに気付けます。
3. **存在しない ID のテスト**：`thenReturn(Optional.empty())` と書かなくても、Mockito は設定していない `Optional` を返すメソッドに空の `Optional` を返します。ただ、テストを読む人に「ここでは見つからない場合を試している」と伝わるよう、はっきり書いています。

## 演習4: テストが全部通っても、5件を守れるか

| 見るところ | 実際 |
|---|---|
| ① で A が数えた件数 | 4 |
| ② で B が数えた件数 | 4 |
| ⑤ で数えた、最後の未完了の件数 | **6** |

{% include figure.html src="phase3/count-race.svg" alt="未完了が4件ある。Aが数えて4件、Bも数えて4件。Aが登録して確定し、5件になる。Bは4件と数えたまま登録して確定し、6件になる。" caption="2人とも「4件」と数えてから登録すると、6件になる" %}

1. **6件になった理由**：B が数えたとき、A はまだ登録していないので、B にも「4件」と見えます。そのあとで A が登録しても、B は数え直しません。**数えてから登録するまでの間に、ほかの処理が件数を変えた** ので、B の「4件だから作成してよい」という判断が、古くなっていました。
   - ②より前に A が `INSERT` だけを済ませていても、`COMMIT` の前なら、結果は同じです。PostgreSQL の初期設定の分離レベル（READ COMMITTED）では、ほかのトランザクションが確定していない変更は見えないからです。
   - A にも B にも `BEGIN` と `COMMIT` があります。`@Transactional` を付けても、6件になるということです。トランザクションは「途中で失敗したら全部取り消す」ことは守りますが、「同時に動く処理を1つずつ順番にする」ことまでは、初期設定では守りません。
2. **テストが確かめていること**：「件数が5だと **分かった** ときに、業務エラーにして、登録しない」ことです。モックは `countByFinished(false)` に、いつも決めた数を返します。**確かめていないこと**：数えてから登録するまでの間に、本物のデータベースの件数が変わったときの動きです。テストが間違っているのではなく、1つの処理だけを動かすテストなので、2つが重なったときのことは分かりません。
3. **`CHECK` では止められません。** `CHECK` が見るのは、登録・更新する1行だけです。残高は、その行を見ればマイナスかどうか分かります。「未完了が何件あるか」は、ほかの行も数えないと分かりません。

ではどうすれば止められるのか。Day17 で、用意された同時実行テストを使って確かめます。それまでは、「数えてから登録する」だけでは足りない、ということを覚えておいてください。
