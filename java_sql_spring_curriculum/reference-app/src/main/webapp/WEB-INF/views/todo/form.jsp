<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<%-- todoId があれば更新、なければ作成。1つの JSP を作成と更新で使い回す --%>
<c:set var="isUpdate" value="${not empty todoId}" />
<title>${isUpdate ? 'ToDo更新' : 'ToDo作成'} | ToDoアプリ</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <%@ include file="/WEB-INF/views/layout/header.jsp" %>
        <h1>${isUpdate ? 'ToDo更新' : 'ToDo作成'}</h1>

        <%-- 業務エラー（未完了5件まで、ほかの画面で更新済み）のメッセージ --%>
        <t:messagesPanel />

        <c:choose>
            <c:when test="${isUpdate}">
                <c:set var="actionUrl" value="${pageContext.request.contextPath}/todo/${todoId}/update" />
            </c:when>
            <c:otherwise>
                <c:set var="actionUrl" value="${pageContext.request.contextPath}/todo/create" />
            </c:otherwise>
        </c:choose>

        <form:form action="${actionUrl}" method="post" modelAttribute="todoForm">
            <table>
                <tr>
                    <th><form:label path="title">タイトル</form:label></th>
                    <td>
                        <form:input path="title" size="50" />
                        <form:errors path="title" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="description">説明</form:label></th>
                    <td>
                        <form:textarea path="description" rows="5" cols="50" />
                        <form:errors path="description" cssClass="text-error" element="div" />
                    </td>
                </tr>
            </table>
            <c:if test="${isUpdate}">
                <%-- 楽観ロック用。画面を開いたときのバージョン番号を送り返す --%>
                <form:hidden path="version" />
            </c:if>
            <button type="submit">${isUpdate ? '更新する' : '作成する'}</button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/list">一覧に戻る</a></p>
    </div>
</body>
</html>
