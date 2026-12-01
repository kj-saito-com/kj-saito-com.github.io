package com.example.todo.domain.repository.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索条件（Day18）。
 */
public class TodoCriteria implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 必須。自分のToDoだけを探すため。 */
    private String username;

    /** 部分一致。空なら条件にしない。 */
    private String todoTitle;

    /** null なら条件にしない。 */
    private Boolean finished;

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public Boolean getFinished() {
        return finished;
    }

    public void setFinished(Boolean finished) {
        this.finished = finished;
    }
}
