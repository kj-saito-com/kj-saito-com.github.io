package com.example.todo.app.todo;

import org.mapstruct.Mapper;
import org.mapstruct.Mapping;

import com.example.todo.domain.model.Todo;

/**
 * TodoForm から Todo への詰め替え（MapStruct が実装クラスを自動で作る）。
 */
@Mapper
public interface TodoMapper {

    /** 作成日時・完了状態・持ち主は画面から受け取らない（Service と Controller で決める）。 */
    @Mapping(target = "createdAt", ignore = true)
    @Mapping(target = "finished", ignore = true)
    @Mapping(target = "username", ignore = true)
    Todo map(TodoForm form);
}
