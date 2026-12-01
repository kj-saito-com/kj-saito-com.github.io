package com.example.todo.app.todo;

import org.mapstruct.Mapper;
import org.mapstruct.Mapping;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoCriteria;

/**
 * Form から ドメインのオブジェクトへの詰め替え（MapStruct が実装クラスを自動で作る）。
 */
@Mapper
public interface TodoMapper {

    /** 作成日時・完了状態・持ち主は画面から受け取らない（Service と Controller で決める）。 */
    @Mapping(target = "createdAt", ignore = true)
    @Mapping(target = "finished", ignore = true)
    @Mapping(target = "username", ignore = true)
    Todo map(TodoForm form);

    /** 検索条件の詰め替え（Day18）。持ち主は Controller でログイン中のユーザーを入れる。 */
    @Mapping(target = "username", ignore = true)
    TodoCriteria map(TodoSearchForm form);
}
