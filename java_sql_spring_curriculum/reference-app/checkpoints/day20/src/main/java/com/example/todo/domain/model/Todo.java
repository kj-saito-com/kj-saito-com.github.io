package com.example.todo.domain.model;

import java.io.Serializable;
import java.time.LocalDate;
import java.time.LocalDateTime;

import org.springframework.format.annotation.DateTimeFormat;

/**
 * ToDo（todo テーブルの1行）。
 * todoId〜createdAt は Todoチュートリアルと同じ。username・todoDescription・version は Day17、dueDate は Day20（追加課題）で追加。
 */
public class Todo implements Serializable {

    private static final long serialVersionUID = 1L;

    private String todoId;

    private String todoTitle;

    private boolean finished;

    /** 画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd HH:mm")
    private LocalDateTime createdAt;

    /** 持ち主のユーザー名（Day17）。 */
    private String username;

    /** 説明（Day17）。 */
    private String todoDescription;

    /** 期限日（Day20 追加課題）。なくてもよい。画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd")
    private LocalDate dueDate;

    /** 楽観ロック用のバージョン番号（Day17）。 */
    private int version;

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

    public boolean isFinished() {
        return finished;
    }

    public void setFinished(boolean finished) {
        this.finished = finished;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
    }

    public LocalDate getDueDate() {
        return dueDate;
    }

    public void setDueDate(LocalDate dueDate) {
        this.dueDate = dueDate;
    }

    public int getVersion() {
        return version;
    }

    public void setVersion(int version) {
        this.version = version;
    }

    /**
     * 指定したユーザーの持ち物かどうかを返す（業務ルール B03 用）。
     * @param username ユーザー名
     * @return 持ち主が同じなら true
     */
    public boolean isOwnedBy(String username) {
        return this.username != null && this.username.equals(username);
    }

    /**
     * 期限切れかどうかを返す（Day20 追加課題）。未完了で、期限日が today より前なら期限切れ。
     * 今日の日付を引数で受け取るのは、テストで日付を決めて確かめられるようにするため。
     * @param today 今日の日付
     * @return 期限切れなら true
     */
    public boolean isOverdue(LocalDate today) {
        return !finished && dueDate != null && dueDate.isBefore(today);
    }
}
