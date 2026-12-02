package com.example.todo.domain.repository.todo;

import java.util.List;
import java.util.Optional;

import org.apache.ibatis.annotations.Param;

import com.example.todo.domain.model.Todo;

/**
 * todo テーブルを操作する Repository。
 * このインタフェースがそのまま MyBatis の Mapper になる（実装クラスは作らない）。
 * SQL は src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml に書く。
 */
public interface TodoRepository {

    /** Todoチュートリアルと同じ。 */
    Optional<Todo> findById(String todoId);

    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え。Day18 でページ単位の検索に置き換える）。 */
    List<Todo> findAllByUsername(String username);

    /** Todoチュートリアルと同じ。version は 1 で登録する。 */
    void create(Todo todo);

    /** Todoチュートリアルと同じ。Day17 から、version が一致したときだけ更新する。更新できたら true。 */
    boolean update(Todo todo);

    /** Todoチュートリアルと同じ。 */
    void delete(Todo todo);

    /** Day17：ユーザーごとに数える（チュートリアルの countByFinished を置き換え）。 */
    long countByUsernameAndFinished(@Param("username") String username,
            @Param("finished") boolean finished);
}
