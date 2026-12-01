<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>ToDo一覧 | ToDoアプリ</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <%@ include file="/WEB-INF/views/layout/header.jsp" %>
        <h1>ToDo一覧</h1>

        <%-- 処理結果のメッセージ（「ToDoを作成しました。」など） --%>
        <t:messagesPanel />

        <%-- 検索フォーム。検索条件を URL に残すため GET で送る --%>
        <form:form action="${pageContext.request.contextPath}/todo/list" method="get"
            modelAttribute="todoSearchForm" cssClass="search">
            <form:label path="title">タイトル</form:label>
            <form:input path="title" />
            <form:label path="completed">状態</form:label>
            <form:select path="completed">
                <form:option value="">すべて</form:option>
                <form:option value="false">未完了</form:option>
                <form:option value="true">完了</form:option>
            </form:select>
            <button type="submit">検索</button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/create">ToDoを作成する</a></p>

        <c:choose>
            <c:when test="${page.totalElements == 0}">
                <p>ToDoはありません。</p>
            </c:when>
            <c:otherwise>
                <p>${f:h(page.totalElements)}件中 ${f:h(page.number * page.size + 1)}〜${f:h(page.number * page.size + page.numberOfElements)}件</p>
                <table class="todo-list">
                    <tr>
                        <th>タイトル</th>
                        <th>状態</th>
                        <th>作成日時</th>
                        <th>操作</th>
                    </tr>
                    <c:forEach var="todo" items="${page.content}">
                        <tr class="${todo.completed ? 'completed' : ''}">
                            <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                            <td>${f:h(todo.title)}</td>
                            <td>${todo.completed ? '完了' : '未完了'}</td>
                            <%-- spring:eval は Todo の @DateTimeFormat に従って日時を整形し、HTMLエスケープもする --%>
                            <td><spring:eval expression="todo.createdAt" /></td>
                            <td class="actions">
                                <a href="${pageContext.request.contextPath}/todo/${todo.todoId}/update">編集</a>
                                <c:choose>
                                    <c:when test="${todo.completed}">
                                        <form:form action="${pageContext.request.contextPath}/todo/${todo.todoId}/reopen"
                                            method="post" cssClass="inline">
                                            <button type="submit">未完了に戻す</button>
                                        </form:form>
                                    </c:when>
                                    <c:otherwise>
                                        <form:form action="${pageContext.request.contextPath}/todo/${todo.todoId}/complete"
                                            method="post" cssClass="inline">
                                            <button type="submit">完了</button>
                                        </form:form>
                                    </c:otherwise>
                                </c:choose>
                                <form:form action="${pageContext.request.contextPath}/todo/${todo.todoId}/delete"
                                    method="post" cssClass="inline" onsubmit="return confirm('このToDoを削除しますか？');">
                                    <button type="submit">削除</button>
                                </form:form>
                            </td>
                        </tr>
                    </c:forEach>
                </table>

                <%-- ページ切り替えのリンク。criteriaQuery で検索条件もリンクに付ける --%>
                <t:pagination page="${page}" outerElementClass="pagination"
                    criteriaQuery="${f:query(todoSearchForm)}" />
            </c:otherwise>
        </c:choose>
    </div>
</body>
</html>
