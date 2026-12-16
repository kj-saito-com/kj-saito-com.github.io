<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Create Account</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>Create Account</h1>

        <%-- 業務エラー（ユーザー名の重複）のメッセージ --%>
        <t:messagesPanel />

        <form:form action="${pageContext.request.contextPath}/account/create" method="post"
            modelAttribute="accountCreateForm">
            <table>
                <tr>
                    <th><form:label path="username">ユーザー名</form:label></th>
                    <td>
                        <form:input path="username" />
                        <div class="note">4〜128文字。半角英数字と「_」が使えます</div>
                        <form:errors path="username" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="password">パスワード</form:label></th>
                    <td>
                        <%-- form:password は、エラーで画面に戻ったとき入力値を表示しない（安全のため） --%>
                        <form:password path="password" />
                        <div class="note">8〜128文字</div>
                        <form:errors path="password" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="confirmPassword">確認用パスワード</form:label></th>
                    <td>
                        <form:password path="confirmPassword" />
                        <form:errors path="confirmPassword" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="lastName">姓</form:label></th>
                    <td>
                        <form:input path="lastName" />
                        <form:errors path="lastName" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="firstName">名</form:label></th>
                    <td>
                        <form:input path="firstName" />
                        <form:errors path="firstName" cssClass="text-error" element="div" />
                    </td>
                </tr>
            </table>
            <form:button>Create</form:button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/login/loginForm">ログイン画面に戻る</a></p>
    </div>
</body>
</html>
