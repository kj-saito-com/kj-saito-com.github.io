---
layout: default
title: "Day 16: ログイン（Spring Security） - 解答例"
---
# Day 16: ログイン（Spring Security） - 解答例

このページのコードは、1周目の完成版 [`reference-app/round1`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/round1) から取っています。GitHub Actions で、ビルド・テストと、Tomcat で起動して画面からログイン・ToDo の操作・ログアウトができることを毎回確かめています。

## 演習1: `account` テーブルと初期データ

### `src/main/resources/database/schema.sql`

```sql
-- 1周目（Day12〜16）のテーブル。何度実行しても同じ状態になる。
DROP TABLE IF EXISTS todo;
DROP TABLE IF EXISTS account;

-- Day12：Todoチュートリアルと同じ todo テーブル（NOT NULL 制約は教材で追加）
CREATE TABLE todo (
    todo_id    VARCHAR(36) PRIMARY KEY,
    todo_title VARCHAR(30) NOT NULL,
    finished   BOOLEAN     NOT NULL,
    created_at TIMESTAMP   NOT NULL
);

-- Day16：セキュリティチュートリアルと同じ account テーブル
CREATE TABLE account (
    username   VARCHAR(128) PRIMARY KEY,
    password   VARCHAR(124) NOT NULL,
    first_name VARCHAR(128) NOT NULL,
    last_name  VARCHAR(128) NOT NULL
);
```

### `src/main/resources/database/data.sql`（問題ページと同じ）

```sql
-- 動作確認用の初期データ（セキュリティチュートリアルと同じ）
-- ユーザー名 demo / パスワード demo
-- パスワードは「{pbkdf2}」＋PBKDF2のハッシュ値で保存する（{pbkdf2} はハッシュの方式を表す）
INSERT INTO account (username, password, first_name, last_name)
VALUES ('demo', '{pbkdf2}6d9b8764c4873286f2334f50814c2aa8e396b46d85afaeb12d4120dfae7c2837943c0fdc1e0d83d307ac28f9f5a4d8df', 'Taro', 'Yamada');
```

`DROP TABLE` は、ほかの表から参照されている表が先に消せないことがあるため、作るときと逆の順番（あとで作る表から）にするのが基本です。今の2つの表はお互いを参照していないので、どちらからでも消せます。

## 演習2: Account と Repository

### `src/main/java/com/example/todo/domain/model/Account.java`

```java
package com.example.todo.domain.model;

import java.io.Serializable;

/**
 * アカウント（account テーブルの1行）。セキュリティチュートリアルと同じ項目。
 */
public class Account implements Serializable {

    private static final long serialVersionUID = 1L;

    private String username;

    private String password;

    private String firstName;

    private String lastName;

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getPassword() {
        return password;
    }

    public void setPassword(String password) {
        this.password = password;
    }

    public String getFirstName() {
        return firstName;
    }

    public void setFirstName(String firstName) {
        this.firstName = firstName;
    }

    public String getLastName() {
        return lastName;
    }

    public void setLastName(String lastName) {
        this.lastName = lastName;
    }
}
```

### `src/main/java/com/example/todo/domain/repository/account/AccountRepository.java`

```java
package com.example.todo.domain.repository.account;

import java.util.Optional;

import com.example.todo.domain.model.Account;

/**
 * account テーブルを操作する Repository（セキュリティチュートリアルと同じ）。
 */
public interface AccountRepository {

    Optional<Account> findById(String username);
}
```

### `src/main/resources/com/example/todo/domain/repository/account/AccountRepository.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.example.todo.domain.repository.account.AccountRepository">

    <resultMap id="accountResultMap" type="Account">
        <id property="username" column="username" />
        <result property="password" column="password" />
        <result property="firstName" column="first_name" />
        <result property="lastName" column="last_name" />
    </resultMap>

    <select id="findById" parameterType="String" resultMap="accountResultMap">
        SELECT
            username,
            password,
            first_name,
            last_name
        FROM
            account
        WHERE
            username = #{username}
    </select>
</mapper>
```

## 演習3: アカウントを探す Service と、Spring Security に渡す部品

### `src/main/java/com/example/todo/domain/service/account/AccountSharedServiceImpl.java`

```java
package com.example.todo.domain.service.account;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;

@Service
public class AccountSharedServiceImpl implements AccountSharedService {

    private final AccountRepository accountRepository;

    public AccountSharedServiceImpl(AccountRepository accountRepository) {
        this.accountRepository = accountRepository;
    }

    @Override
    @Transactional(readOnly = true)
    public Account findOne(String username) {
        return accountRepository.findById(username).orElseThrow(
                () -> new ResourceNotFoundException("The given account is not found! username=" + username));
    }
}
```

### `src/main/java/com/example/todo/domain/service/userdetails/AccountUserDetails.java`

```java
package com.example.todo.domain.service.userdetails;

import java.util.List;

import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.User;

import com.example.todo.domain.model.Account;

/**
 * ログイン中のユーザーの情報。Spring Security の User を継承し、Account を持たせる。
 * Controller では @AuthenticationPrincipal AccountUserDetails userDetails で受け取る。
 * JSP では &lt;sec:authentication property="principal.account" /&gt; で参照できる。
 */
public class AccountUserDetails extends User {

    private static final long serialVersionUID = 1L;

    private final Account account;

    public AccountUserDetails(Account account) {
        super(account.getUsername(), account.getPassword(),
                List.of(new SimpleGrantedAuthority("ROLE_USER")));
        this.account = account;
    }

    public Account getAccount() {
        return account;
    }
}
```

### `src/main/java/com/example/todo/domain/service/userdetails/AccountUserDetailsService.java`

```java
package com.example.todo.domain.service.userdetails;

import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.service.account.AccountSharedService;

/**
 * ログインのときに Spring Security から呼ばれ、ユーザー名からアカウントを探す。
 */
@Service
public class AccountUserDetailsService implements UserDetailsService {

    private final AccountSharedService accountSharedService;

    public AccountUserDetailsService(AccountSharedService accountSharedService) {
        this.accountSharedService = accountSharedService;
    }

    @Override
    @Transactional(readOnly = true)
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        try {
            Account account = accountSharedService.findOne(username);
            return new AccountUserDetails(account);
        } catch (ResourceNotFoundException e) {
            // Spring Security が「ユーザーが見つからない」と分かる例外に変換する
            throw new UsernameNotFoundException("user not found.", e);
        }
    }
}
```

## 演習4: ログインの設定とログイン画面

### `src/main/java/com/example/todo/config/web/SpringSecurityConfig.java`（全体）

```java
package com.example.todo.config.web;

import java.util.LinkedHashMap;

import jakarta.servlet.DispatcherType;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authentication.AuthenticationProvider;
import org.springframework.security.authentication.dao.DaoAuthenticationProvider;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configuration.WebSecurityCustomizer;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.access.AccessDeniedHandler;
import org.springframework.security.web.access.AccessDeniedHandlerImpl;
import org.springframework.security.web.access.DelegatingAccessDeniedHandler;
import org.springframework.security.web.authentication.AnonymousAuthenticationFilter;
import org.springframework.security.web.csrf.InvalidCsrfTokenException;
import org.springframework.security.web.csrf.MissingCsrfTokenException;
import org.terasoluna.gfw.security.web.logging.UserIdMDCPutFilter;

/**
 * Bean definition to configure SpringSecurity.
 */
@Configuration
@EnableWebSecurity
public class SpringSecurityConfig {

    /**
     * Configure ignore security pattern.
     * @return Bean of configured {@link WebSecurityCustomizer}
     */
    @Bean
    public WebSecurityCustomizer webSecurityCustomizer() {
        return web -> web.ignoring().requestMatchers("/resources/**");
    }

    /**
     * Configure {@link SecurityFilterChain} bean.
     * @param http Builder class for setting up authentication and authorization
     * @return Bean of configured {@link SecurityFilterChain}
     * @throws Exception Exception that occurs when setting HttpSecurity
     */
    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        // ログイン画面は /login/loginForm、ログイン処理は /login（セキュリティチュートリアルと同じ）
        http.formLogin(login -> login
                .loginPage("/login/loginForm")
                .loginProcessingUrl("/login")
                .failureUrl("/login/loginForm?error=true"));
        // ログアウトしたら / に戻り、セッションIDのCookieを削除する
        http.logout(logout -> logout
                .logoutSuccessUrl("/")
                .deleteCookies("JSESSIONID"));
        http.exceptionHandling(ex -> ex.accessDeniedHandler(accessDeniedHandler()));
        http.addFilterAfter(userIdMDCPutFilter(), AnonymousAuthenticationFilter.class);
        http.sessionManagement(Customizer.withDefaults());
        http.authorizeHttpRequests(authz -> authz
                // Controller が JSP を表示するときの内部的な転送（FORWARD）と、エラー画面への転送（ERROR）は許可する。
                // 許可しないと、ログイン前にログイン画面を表示しようとしてもログイン画面へのリダイレクトが繰り返される
                .dispatcherTypeMatchers(DispatcherType.FORWARD, DispatcherType.ERROR).permitAll()
                // ログイン画面は、ログインしなくても見られるようにする
                .requestMatchers("/login/**").permitAll()
                // それ以外はログインが必要
                .requestMatchers("/**").authenticated());

        return http.build();
    }

    /**
     * Configure {@link AccessDeniedHandler} bean.
     * @return Bean of configured {@link AccessDeniedHandler}
     */
    @Bean("accessDeniedHandler")
    public AccessDeniedHandler accessDeniedHandler() {
        LinkedHashMap<Class<? extends AccessDeniedException>, AccessDeniedHandler> errorHandlers =
                new LinkedHashMap<>();

        // Invalid CSRF authenticator error handler
        AccessDeniedHandlerImpl invalidCsrfTokenErrorHandler = new AccessDeniedHandlerImpl();
        invalidCsrfTokenErrorHandler
                .setErrorPage("/WEB-INF/views/common/error/invalidCsrfTokenError.jsp");
        errorHandlers.put(InvalidCsrfTokenException.class, invalidCsrfTokenErrorHandler);

        // Missing CSRF authenticator error handler
        AccessDeniedHandlerImpl missingCsrfTokenErrorHandler = new AccessDeniedHandlerImpl();
        missingCsrfTokenErrorHandler
                .setErrorPage("/WEB-INF/views/common/error/missingCsrfTokenError.jsp");
        errorHandlers.put(MissingCsrfTokenException.class, missingCsrfTokenErrorHandler);

        // Default error handler
        AccessDeniedHandlerImpl defaultErrorHandler = new AccessDeniedHandlerImpl();
        defaultErrorHandler.setErrorPage("/WEB-INF/views/common/error/accessDeniedError.jsp");

        return new DelegatingAccessDeniedHandler(errorHandlers, defaultErrorHandler);
    }

    /**
     * Configure {@link UserIdMDCPutFilter} bean.
     * @return Bean of configured {@link UserIdMDCPutFilter}
     */
    @Bean("userIdMDCPutFilter")
    public UserIdMDCPutFilter userIdMDCPutFilter() {
        return new UserIdMDCPutFilter();
    }

    /**
     * ログインの照合方法を設定する（セキュリティチュートリアルと同じ）。
     * <p>
     * ApplicationContextConfig には PasswordEncoder が3つ（passwordEncoder、pbkdf2PasswordEncoder、
     * bCryptPasswordEncoder）あるため、どれを使うかを Spring Security が自動では決められない。
     * ここで passwordEncoder を使うよう、はっきり指定する。指定しないと正しいパスワードでもログインできない。
     * </p>
     * @param userDetailsService ユーザー名からアカウントを探す処理（AccountUserDetailsService）
     * @param passwordEncoder パスワードの照合に使う passwordEncoder
     * @return 認証プロバイダ
     */
    @Bean
    public AuthenticationProvider authenticationProvider(UserDetailsService userDetailsService,
            @Qualifier("passwordEncoder") PasswordEncoder passwordEncoder) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider(userDetailsService);
        provider.setPasswordEncoder(passwordEncoder);
        return provider;
    }
}
```

### `src/main/webapp/WEB-INF/views/common/include.jsp`

```jsp
<!-- prettier-ignore -->
<%-- ログイン失敗時のメッセージ（セッションに入る）を表示するため session="true" にする（セキュリティチュートリアルと同じ） --%>
<%@ page session="true"%>
<%@ taglib uri="http://java.sun.com/jsp/jstl/core" prefix="c"%>
<%@ taglib uri="http://java.sun.com/jsp/jstl/fmt" prefix="fmt"%>
<%@ taglib uri="http://www.springframework.org/tags" prefix="spring"%>
<%@ taglib uri="http://www.springframework.org/tags/form" prefix="form"%>
<%@ taglib uri="http://www.springframework.org/security/tags" prefix="sec"%>
<%@ taglib uri="http://terasoluna.org/tags" prefix="t"%>
<%@ taglib uri="http://terasoluna.org/functions" prefix="f"%>
```

### `src/main/java/com/example/todo/app/login/LoginController.java`

```java
package com.example.todo.app.login;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

/**
 * ログイン画面を表示する。ログイン処理そのもの（POST /login）は Spring Security が行う。
 */
@Controller
@RequestMapping("/login")
public class LoginController {

    @GetMapping("/loginForm")
    public String loginForm() {
        return "login/loginForm";
    }
}
```

### `src/main/webapp/WEB-INF/views/login/loginForm.jsp`

```jsp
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
    </div>
</body>
</html>
```

## 演習5: アカウント情報の画面とウェルカム画面

### `src/main/java/com/example/todo/app/account/AccountController.java`

```java
package com.example.todo.app.account;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

/**
 * ログイン中のアカウントの情報を表示する（セキュリティチュートリアルと同じ）。
 */
@Controller
@RequestMapping("account")
public class AccountController {

    @GetMapping
    public String view(@AuthenticationPrincipal AccountUserDetails userDetails, Model model) {
        Account account = userDetails.getAccount();
        model.addAttribute(account);
        return "account/view";
    }
}
```

### `src/main/webapp/WEB-INF/views/account/view.jsp`

```jsp
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Account Information</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>Account Information</h1>
        <table>
            <tr>
                <th>Username</th>
                <td>${f:h(account.username)}</td>
            </tr>
            <tr>
                <th>First name</th>
                <td>${f:h(account.firstName)}</td>
            </tr>
            <tr>
                <th>Last name</th>
                <td>${f:h(account.lastName)}</td>
            </tr>
        </table>
        <p><a href="${pageContext.request.contextPath}/">Home</a></p>
    </div>
</body>
</html>
```

### `src/main/webapp/WEB-INF/views/welcome/home.jsp`

```jsp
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
```

## 演習6: テスト

### `src/test/java/com/example/todo/app/todo/TodoControllerTest.java`（ログインした状態で動くように変えたもの）

```java
package com.example.todo.app.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.flash;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;
import com.example.todo.domain.service.account.AccountSharedService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

class TodoControllerTest extends WebTestSupport {

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    AccountSharedService accountSharedService;

    @Autowired
    JdbcTemplate jdbcTemplate;

    @BeforeEach
    void setUp() {
        jdbcTemplate.update("DELETE FROM todo");
    }

    /** demo ユーザーでログインしている状態にする。 */
    RequestPostProcessor demo() {
        return user(new AccountUserDetails(accountSharedService.findOne("demo")));
    }

    @Test
    void 作成すると一覧に表示される() throws Exception {
        mockMvc.perform(post("/todo/create").with(demo()).with(csrf()).param("todoTitle", "牛乳を買う"))
                .andExpect(redirectedUrl("/todo/list"))
                .andExpect(flash().attributeExists("resultMessages"));

        List<Todo> todos = todosOnList();
        assertEquals(1, todos.size());
        assertEquals("牛乳を買う", todos.get(0).getTodoTitle());
    }

    @Test
    void タイトルが31文字だと作成できない() throws Exception {
        mockMvc.perform(post("/todo/create").with(demo()).with(csrf()).param("todoTitle", "a".repeat(31)))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "todoTitle", "Size"));
    }

    @Test
    void 未完了が5件あると作成できない_B01() throws Exception {
        for (int i = 0; i < 5; i++) {
            mockMvc.perform(post("/todo/create").with(demo()).with(csrf()).param("todoTitle", "ToDo" + i));
        }
        mockMvc.perform(post("/todo/create").with(demo()).with(csrf()).param("todoTitle", "6件目"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
        assertEquals(5, todosOnList().size());
    }

    @Test
    void 完了にできる_完了済みは完了にできない_B02() throws Exception {
        mockMvc.perform(post("/todo/create").with(demo()).with(csrf()).param("todoTitle", "ToDo"));
        String todoId = todosOnList().get(0).getTodoId();

        mockMvc.perform(post("/todo/finish").with(demo()).with(csrf()).param("todoId", todoId))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todoId).orElseThrow().isFinished());

        mockMvc.perform(post("/todo/finish").with(demo()).with(csrf()).param("todoId", todoId))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 削除できる() throws Exception {
        mockMvc.perform(post("/todo/create").with(demo()).with(csrf()).param("todoTitle", "ToDo"));
        String todoId = todosOnList().get(0).getTodoId();

        mockMvc.perform(post("/todo/delete").with(demo()).with(csrf()).param("todoId", todoId))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todoId).isPresent());
    }

    @Test
    void 存在しないToDoを削除しようとすると404() throws Exception {
        mockMvc.perform(post("/todo/delete").with(demo()).with(csrf()).param("todoId", "no-such-id"))
                .andExpect(status().isNotFound());
    }

    @Test
    void CSRFトークンがないPOSTは受け付けない() throws Exception {
        mockMvc.perform(post("/todo/create").with(demo()).param("todoTitle", "ToDo"))
                .andExpect(status().isForbidden());
    }

    @SuppressWarnings("unchecked")
    private List<Todo> todosOnList() throws Exception {
        MvcResult result = mockMvc.perform(get("/todo/list").with(demo()))
                .andExpect(status().isOk())
                .andReturn();
        return new ArrayList<>((Collection<Todo>) result.getModelAndView().getModel().get("todos"));
    }
}
```

### `src/test/java/com/example/todo/app/login/LoginTest.java`

```java
package com.example.todo.app.login;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.logout;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.forwardedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;

import com.example.todo.app.WebTestSupport;

class LoginTest extends WebTestSupport {

    @Test
    void ログイン画面はログインしなくても表示できる() throws Exception {
        mockMvc.perform(get("/login/loginForm"))
                .andExpect(status().isOk())
                .andExpect(forwardedUrl("/WEB-INF/views/login/loginForm.jsp"));
    }

    @Test
    void ログインしていないとログイン画面に移動する() throws Exception {
        mockMvc.perform(get("/todo/list"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrl("/login/loginForm"));
    }

    @Test
    void 初期データのdemoユーザーでログインできる() throws Exception {
        mockMvc.perform(formLogin("/login").user("demo").password("demo"))
                .andExpect(redirectedUrl("/"));
    }

    @Test
    void パスワードが違うとログインできない() throws Exception {
        mockMvc.perform(formLogin("/login").user("demo").password("wrong-password"))
                .andExpect(redirectedUrl("/login/loginForm?error=true"));
    }

    @Test
    void ログアウトするとトップに戻る() throws Exception {
        mockMvc.perform(logout("/logout"))
                .andExpect(redirectedUrl("/"));
    }
}
```

### `src/test/java/com/example/todo/app/account/AccountControllerTest.java`（問題ページと同じ）

```java
package com.example.todo.app.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.web.servlet.MvcResult;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Account;
import com.example.todo.domain.service.account.AccountSharedService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

class AccountControllerTest extends WebTestSupport {

    @Autowired
    AccountSharedService accountSharedService;

    @Test
    void ログイン中のアカウント情報を表示できる() throws Exception {
        AccountUserDetails demo = new AccountUserDetails(accountSharedService.findOne("demo"));

        MvcResult result = mockMvc.perform(get("/account").with(user(demo)))
                .andExpect(view().name("account/view"))
                .andReturn();

        Account account = (Account) result.getModelAndView().getModel().get("account");
        assertEquals("Taro", account.getFirstName());
        assertEquals("Yamada", account.getLastName());
    }
}
```

### 実行結果

```
[INFO] Tests run: 25, Failures: 0, Errors: 0, Skipped: 0
```

### よくあるエラー

| 起きたこと | 原因と対処 |
|---|---|
| ログイン画面やウェルカム画面が 500 エラーになり、ログに `Neither BindingResult nor plain target object for bean name 'command' available as request attribute` と出る | `modelAttribute` のない `<form:form>` の中で、`<form:button>` や `<form:input>` を使っている。`form:` の付かない `<button type="submit">`・`<input>` にする（問題ページの6節「ログイン画面と CSRF」）。`mvn test` では見つからない |
| ブラウザに「リダイレクトが多すぎます」と出る | `dispatcherTypeMatchers(DispatcherType.FORWARD, DispatcherType.ERROR).permitAll()` が抜けている |
| `demo` / `demo` でログインできない（`Bad credentials`） | ① `data.sql` を実行していない、② `authenticationProvider` の Bean がない（PasswordEncoder が3つあって照合できない）、③ `account.password` の列が短くてハッシュ値が切れている（`VARCHAR(124)` にする） |
| ログイン画面にエラーメッセージが出ない | `include.jsp` が `session="false"` のまま |
| テストで `NoSuchBeanDefinitionException: ... UserDetailsService` | `AccountUserDetailsService` に `@Service` がない、またはパッケージが `com.example.todo.domain` の外にある |
| ログアウトボタンで 403 | ログアウトのフォームが普通の `<form>` になっていて CSRF トークンがない。`<form:form>` にする |

> **完成版の `ApplicationContextConfig.java` について**：完成版 round1 では、メッセージファイルを UTF-8 で読む設定（`bean.setDefaultEncoding("UTF-8")`）も入れています。メッセージファイルに日本語を書くのは Day17 なので、Day16 の時点では入れなくても動きます。

## 演習7: ブラウザで動かす

1. ログインしていない状態で `http://localhost:8080/todo/todo/list` を開くと、`http://localhost:8080/todo/login/loginForm` に移動します。
2. `demo` / `demo` でログインすると、ToDo 一覧に移ります。アドレス欄は `http://localhost:8080/todo/todo/list?continue` になります。`?continue` は、Spring Security が「ログイン前に開こうとしていた画面に戻した」ことを示すために付けている印で、気にしなくて構いません。
3. 違うパスワードでは、`http://localhost:8080/todo/login/loginForm?error=true` に戻り、`Bad credentials` と表示されます。ユーザー名が存在しないときも同じメッセージです（どちらが違ったのかを教えないため）。`AccountUserDetailsService` が `ResourceNotFoundException` をそのまま投げると、`The given account is not found! username=…` と表示され、「そのユーザー名は登録されていない」ことが分かってしまいます。
4. ウェルカム画面に `Hello Taro Yamada!`、アカウント情報の画面に `demo`・`Taro`・`Yamada` が表示されます。
5. 「Logout」を押すと `/` に移りますが、ログアウトしているので、さらにログイン画面に移動します。
6. `JSESSIONID` の値は、**ログインの前と後で変わります**。Spring Security が、ログインに成功したときにセッションIDを新しくしているからです（セッション固定攻撃の対策）。ログイン前のセッションIDを攻撃者が知っていた（例えば、攻撃者が用意したセッションIDを使わされていた）としても、ログインした後のセッションIDは別のものになるので、なりすましできません。
7. Cookie に入っているのは、`A3264B51…` のような長い文字列（セッションID）だけです。ユーザー名や氏名は、サーバの中のセッションに保存された `AccountUserDetails` にあります。
8. Cookie を消して開き直すと、`http://localhost:8080/todo/login/loginForm` に移動します。
   - **ログイン画面に移った理由**：番号（セッションID）が送られてこないので、サーバは、`AccountUserDetails` の入ったセッションを探せません。そのため、ログインしていない人として扱います。
   - **新しい `JSESSIONID`**：ログイン画面に移すときに、サーバが新しく作ったセッションの番号です。このセッションには、まだ `AccountUserDetails` が入っていません。ログインし直すと、番号がもう一度変わり、アカウント情報の画面に戻ります（アドレス欄は `http://localhost:8080/todo/account?continue` になります）。
   - **ログアウトとの違い**：消したのは、ブラウザが持っていた番号だけです。前のセッションは、時間切れ（このアプリでは、最後に使ってから30分）になるまで、サーバの中に残ります。「Logout」を押したときは、サーバの中のセッションも消えます。
