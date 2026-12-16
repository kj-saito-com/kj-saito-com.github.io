<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Login Page</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h3>Login with Username and Password</h3>

        <%-- ログインに失敗すると ?error=true が付いて戻ってくる。失敗の理由はセッションの
             SPRING_SECURITY_LAST_EXCEPTION に入っているので、それを表示する --%>
        <c:if test="${param.containsKey('error')}">
            <t:messagesPanel messagesType="error"
                messagesAttributeName="SPRING_SECURITY_LAST_EXCEPTION" />
        </c:if>

        <%-- アカウント登録後のメッセージ（リダイレクト前に設定したもの）を表示する（Day19） --%>
        <t:messagesPanel />

        <%-- action の /login には Spring Security が処理を用意している。項目名は username と password にする --%>
        <form:form action="${pageContext.request.contextPath}/login" method="post">
            <table>
                <tr>
                    <td><label for="username">User:</label></td>
                    <td><input type="text" id="username" name="username" value="demo" /> (demo)</td>
                </tr>
                <tr>
                    <td><label for="password">Password:</label></td>
                    <td><input type="password" id="password" name="password" value="demo" /> (demo)</td>
                </tr>
                <tr>
                    <td>&nbsp;</td>
                    <td><input name="submit" type="submit" value="Login" /></td>
                </tr>
            </table>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/account/createForm">アカウントを登録する</a></p>
    </div>
</body>
</html>
