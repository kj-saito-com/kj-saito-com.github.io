package com.example.todo.domain.repository.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索条件。
 */
public class TodoCriteria implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 必須。自分のToDoだけを探すため。 */
    private Long accountId;

    /** 部分一致。空なら条件にしない。 */
    private String title;

    /** null なら条件にしない。 */
    private Boolean completed;

    public Long getAccountId() {
        return accountId;
    }

    public void setAccountId(Long accountId) {
        this.accountId = accountId;
    }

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
