package com.example.todo.app.todo;

import java.io.Serializable;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/**
 * ToDoの入力値。作成・完了・削除（Todoチュートリアル）と、更新・未完了に戻す（教材で追加）で同じ Form を使い、
 * 入力チェックはグループで切り替える。
 */
public class TodoForm implements Serializable {

    /** 作成のときだけチェックするグループ。 */
    public static interface TodoCreate {
    }

    /** 完了のときだけチェックするグループ。 */
    public static interface TodoFinish {
    }

    /** 削除のときだけチェックするグループ。 */
    public static interface TodoDelete {
    }

    /** 更新のときだけチェックするグループ（Day17）。 */
    public static interface TodoUpdate {
    }

    /** 未完了に戻すときだけチェックするグループ（Day18）。 */
    public static interface TodoUnfinish {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class, TodoUnfinish.class })
    private String todoId;

    @NotNull(groups = { TodoCreate.class, TodoUpdate.class })
    @Size(min = 1, max = 30, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoTitle;

    /** 説明（Day17）。 */
    @Size(max = 1000, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoDescription;

    /** 更新画面を開いたときのバージョン番号。hidden で持ち回る（Day17、楽観ロック用）。 */
    @NotNull(groups = { TodoUpdate.class })
    private Integer version;

    public String getTodoId() {
        return todoId;
    }

    public void setTodoId(String todoId) {
        this.todoId = todoId;
    }

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
    }

    public Integer getVersion() {
        return version;
    }

    public void setVersion(Integer version) {
        this.version = version;
    }
}
