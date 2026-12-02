<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Update Todo</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>Update Todo</h1>

        <%-- 業務エラー（ほかの画面で更新済み）のメッセージ --%>
        <t:messagesPanel />

        <form:form action="${pageContext.request.contextPath}/todo/update" method="post" modelAttribute="todoForm">
            <table>
                <tr>
                    <th><form:label path="todoTitle">タイトル</form:label></th>
                    <td>
                        <form:input path="todoTitle" size="40" />
                        <form:errors path="todoTitle" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="todoDescription">説明</form:label></th>
                    <td>
                        <form:textarea path="todoDescription" rows="5" cols="40" />
                        <form:errors path="todoDescription" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <%-- 期限日（Day20 追加課題） --%>
                <tr>
                    <th><form:label path="dueDate">期限日</form:label></th>
                    <td>
                        <form:input path="dueDate" type="date" />
                        <form:errors path="dueDate" cssClass="text-error" element="div" />
                    </td>
                </tr>
            </table>
            <%-- どのToDoを更新するかと、楽観ロック用のバージョン番号を送り返す --%>
            <form:hidden path="todoId" />
            <form:hidden path="version" />
            <form:button>Update</form:button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/list">一覧に戻る</a></p>
    </div>
</body>
</html>
