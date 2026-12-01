<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>アカウント登録 | ToDoアプリ</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>アカウント登録</h1>

        <%-- 業務エラー（ユーザー名の重複など）のメッセージ --%>
        <t:messagesPanel />

        <form:form action="${pageContext.request.contextPath}/account/register" method="post"
            modelAttribute="accountForm">
            <table>
                <tr>
                    <th><form:label path="username">ユーザー名</form:label></th>
                    <td>
                        <form:input path="username" />
                        <div class="note">4〜50文字。半角英数字と「_」が使えます</div>
                        <form:errors path="username" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="password">パスワード</form:label></th>
                    <td>
                        <%-- form:password は、エラーで画面に戻ったとき入力値を表示しない（安全のため） --%>
                        <form:password path="password" />
                        <div class="note">8文字以上</div>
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
            </table>
            <button type="submit">登録する</button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/login">ログイン画面に戻る</a></p>
    </div>
</body>
</html>
