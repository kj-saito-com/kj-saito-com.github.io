<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Home</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div class="container">
        <div id="wrapper">
            <%-- ログイン中のアカウントを account という変数に入れる --%>
            <sec:authentication property="principal.account" var="account" />
            <h1 id="title">Hello ${f:h(account.firstName)} ${f:h(account.lastName)}!</h1>
            <p>The time on the server is ${f:h(serverTime)}.</p>
            <ul>
                <li><a href="${pageContext.request.contextPath}/todo/list">ToDo一覧</a></li>
                <li><a href="${pageContext.request.contextPath}/account">アカウント情報</a></li>
            </ul>
            <%-- ログアウトは POST で送る。form:form を使うと CSRF トークンが自動で付く --%>
            <form:form action="${pageContext.request.contextPath}/logout" method="post">
                <button type="submit">Logout</button>
            </form:form>
        </div>
        <jsp:include page="../layout/footer.jsp" />
    </div>
</body>
</html>
