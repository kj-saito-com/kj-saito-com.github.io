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

    Optional<Todo> findById(Long todoId);

    List<Todo> findPageByCriteria(@Param("criteria") TodoCriteria criteria,
            @Param("pageable") Pageable pageable);

    long countByCriteria(@Param("criteria") TodoCriteria criteria);

    long countByAccountIdAndCompleted(@Param("accountId") Long accountId,
            @Param("completed") boolean completed);

    /** version は 1 で登録する。採番した todoId を todo に設定する。 */
    void create(Todo todo);

    /** version が一致したときだけ更新する。更新できたら true。 */
    boolean update(Todo todo);

    void delete(Long todoId);
}
