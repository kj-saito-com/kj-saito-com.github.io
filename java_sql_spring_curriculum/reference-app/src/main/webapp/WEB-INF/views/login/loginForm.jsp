<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>ログイン | ToDoアプリ</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>ログイン</h1>

        <%-- ログインに失敗すると /login?error、ログアウトすると /login?logout に戻ってくる --%>
        <c:if test="${param.containsKey('error')}">
            <div class="alert alert-error"><spring:message code="e.td.login.8001" /></div>
        </c:if>
        <c:if test="${param.containsKey('logout')}">
            <div class="alert alert-success"><spring:message code="i.td.login.0001" /></div>
        </c:if>
        <%-- アカウント登録後のメッセージ（リダイレクト前に設定したもの）を表示する --%>
        <t:messagesPanel />

        <%-- action の /login には Spring Security が処理を用意している。項目名は username と password にする --%>
        <form:form action="${pageContext.request.contextPath}/login" method="post">
            <table>
                <tr>
                    <th><label for="username">ユーザー名</label></th>
                    <td><input type="text" id="username" name="username" /></td>
                </tr>
                <tr>
                    <th><label for="password">パスワード</label></th>
                    <td><input type="password" id="password" name="password" /></td>
                </tr>
            </table>
            <button type="submit">ログイン</button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/account/register">アカウントを登録する</a></p>
    </div>
</body>
</html>
