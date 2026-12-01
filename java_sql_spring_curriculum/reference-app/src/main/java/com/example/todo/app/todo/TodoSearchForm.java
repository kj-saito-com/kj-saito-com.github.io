package com.example.todo.app.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索条件の入力値。
 */
public class TodoSearchForm implements Serializable {

    private static final long serialVersionUID = 1L;

    /** タイトル（部分一致）。 */
    private String title;

    /** 完了状態。未選択なら null。 */
    private Boolean completed;

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public Boolean getCompleted() {
        return completed;
    }

    public void setCompleted(Boolean completed) {
        this.completed = completed;
    }
}
