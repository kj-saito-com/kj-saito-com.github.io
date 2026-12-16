<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Todo List</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
<style type="text/css">
.strike {
    text-decoration: line-through;
}
.inline {
    display: inline-block;
}
</style>
</head>
<body>
    <h1>Todo List</h1>
    <div id="todoForm">
        <%-- 処理結果のメッセージ（成功・業務エラー）を表示する --%>
        <t:messagesPanel />

        <%-- 作成フォーム --%>
        <form:form action="${pageContext.request.contextPath}/todo/create" method="post" modelAttribute="todoForm">
            <form:input path="todoTitle" />
            <form:errors path="todoTitle" cssClass="text-error" />
            <form:button>Create Todo</form:button>
        </form:form>
    </div>
    <hr />
    <div id="todoList">
        <ul>
            <c:forEach items="${todos}" var="todo">
                <li>
                    <c:choose>
                        <c:when test="${todo.finished}">
                            <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                            <span class="strike">${f:h(todo.todoTitle)}</span>
                        </c:when>
                        <c:otherwise>
                            ${f:h(todo.todoTitle)}
                            <form:form action="${pageContext.request.contextPath}/todo/finish" method="post"
                                modelAttribute="todoForm" cssClass="inline">
                                <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                <form:button>Finish</form:button>
                            </form:form>
                        </c:otherwise>
                    </c:choose>
                    <form:form action="${pageContext.request.contextPath}/todo/delete" method="post"
                        modelAttribute="todoForm" cssClass="inline" onsubmit="return confirm('Delete this Todo?');">
                        <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                        <form:button>Delete</form:button>
                    </form:form>
                </li>
            </c:forEach>
        </ul>
    </div>
    <p><a href="${pageContext.request.contextPath}/">Home</a></p>
</body>
</html>
