<%-- 画面上部の共通部分。ログイン中のユーザー名とログアウトボタンを表示する --%>
<div class="header">
    <span class="app-name">ToDoアプリ</span>
    <sec:authorize access="isAuthenticated()">
        <span class="login-user">
            <sec:authentication property="principal.username" />さん
        </span>
        <form:form action="${pageContext.request.contextPath}/logout" method="post" cssClass="inline">
            <button type="submit">ログアウト</button>
        </form:form>
    </sec:authorize>
</div>
