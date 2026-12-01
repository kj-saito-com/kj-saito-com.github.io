package com.example.todo.domain.repository.todo;

import java.util.List;
import java.util.Optional;

import org.apache.ibatis.annotations.Param;
import org.springframework.data.domain.Pageable;

import com.example.todo.domain.model.Todo;

/**
 * todo テーブルを操作する Repository。
 * このインタフェースがそのまま MyBatis の Mapper になる（実装クラスは作らない）。
 * SQL は src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml に書く。
 */
public interface TodoRepository {

    /** Todoチュートリアルと同じ。 */
    Optional<Todo> findById(String todoId);

    /** Day18：検索条件に合うToDoを1ページ分取得する（チュートリアルの findAll を置き換え）。 */
    List<Todo> findPageByCriteria(@Param("criteria") TodoCriteria criteria,
            @Param("pageable") Pageable pageable);

    /** Day18：検索条件に合うToDoの件数。 */
    long countByCriteria(@Param("criteria") TodoCriteria criteria);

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
