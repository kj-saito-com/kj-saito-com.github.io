---
layout: default
title: "発展A：アカウント登録とパスワードのハッシュ化 - 解答例"
---
# 発展A：アカウント登録とパスワードのハッシュ化 - 解答例

[問題に戻る](../account) ・ [Day20](../day20)

本編の43件に、Service 3件と Controller 6件が加わって52件になります。`reference-app/final` に `checkpoints/account` の差分を反映した状態です。

## 演習1: メッセージを足す

### `src/main/resources/i18n/application-messages.properties`

```properties
e.xx.fw.5001 = Resource not found.

e.xx.fw.7001 = Illegal screen flow detected!
e.xx.fw.7002 = CSRF attack detected!
e.xx.fw.7003 = Access Denied detected!
e.xx.fw.7004 = Missing CSRF detected!

e.xx.fw.8001 = Business error occurred!

e.xx.fw.9001 = System error occurred!
e.xx.fw.9002 = Data Access error!

# typemismatch
typeMismatch="{0}" is invalid.
typeMismatch.int="{0}" must be an integer.
typeMismatch.double="{0}" must be a double.
typeMismatch.float="{0}" must be a float.
typeMismatch.long="{0}" must be a long.
typeMismatch.short="{0}" must be a short.
typeMismatch.boolean="{0}" must be a boolean.
typeMismatch.java.lang.Integer="{0}" must be an integer.
typeMismatch.java.lang.Double="{0}" must be a double.
typeMismatch.java.lang.Float="{0}" must be a float.
typeMismatch.java.lang.Long="{0}" must be a long.
typeMismatch.java.lang.Short="{0}" must be a short.
typeMismatch.java.lang.Boolean="{0}" is not a boolean.
typeMismatch.java.time.LocalDateTime="{0}" is not a date.
typeMismatch.java.lang.Enum="{0}" is not a valid value.
# ---------------------------------------------------------------------------
# ToDoアプリのメッセージ（Day17。アカウントのものは発展A。コードの付け方は統一仕様の 5.6 を参照）
# ---------------------------------------------------------------------------
i.td.todo.0001 = ToDoを作成しました。
i.td.todo.0002 = ToDoを完了にしました。
i.td.todo.0003 = ToDoを削除しました。
i.td.todo.0004 = ToDoを更新しました。
i.td.todo.0005 = ToDoを未完了に戻しました。
e.td.todo.5001 = ToDoが見つかりません。（ID：{0}）
e.td.todo.8001 = 未完了のToDoは{0}件までです。どれかを完了にしてから操作してください。
e.td.todo.8002 = このToDoはすでに完了しています。
e.td.todo.8003 = このToDoはまだ完了していません。
e.td.todo.8004 = ほかの画面で先に更新されました。一覧からやり直してください。
i.td.account.0001 = アカウントを登録しました。ログインしてください。
e.td.account.8001 = このユーザー名はすでに使われています。
e.td.account.8002 = パスワードと確認用パスワードが一致しません。

# ---------------------------------------------------------------------------
# 入力チェックのメッセージ
# {0} には項目名が入る（下の「項目名」で定義）。{1}以降にはアノテーションの属性値が
# 属性名のアルファベット順に入る（@Size なら {1}=max、{2}=min）。
# ---------------------------------------------------------------------------
NotNull = {0}を入力してください。
NotEmpty = {0}を入力してください。
NotBlank = {0}を入力してください。
Size.todoForm.todoTitle = {0}は{2}〜{1}文字で入力してください。
Size.todoForm.todoDescription = {0}は{1}文字以内で入力してください。
Size.accountCreateForm.username = {0}は{2}文字以上{1}文字以内で入力してください。
Size.accountCreateForm.password = {0}は{2}文字以上{1}文字以内で入力してください。
Size.accountCreateForm.firstName = {0}は{1}文字以内で入力してください。
Size.accountCreateForm.lastName = {0}は{1}文字以内で入力してください。
Pattern.accountCreateForm.username = {0}は半角英数字と「_」だけで入力してください。

# 項目名（エラーメッセージの {0} に入る）
todoTitle = タイトル
todoDescription = 説明
username = ユーザー名
password = パスワード
confirmPassword = 確認用パスワード
firstName = 名
lastName = 姓

e.td.todo.8005 = 終了日は開始日以降の日付を入力してください。
typeMismatch.todoSearchForm.createdFrom = 開始日を正しい日付で入力してください。
typeMismatch.todoSearchForm.createdTo = 終了日を正しい日付で入力してください。
```

## 演習2: Service

### `src/main/java/com/example/todo/domain/service/account/AccountService.java`

```java
package com.example.todo.domain.service.account;

import com.example.todo.domain.model.Account;

/**
 * アカウントの登録（発展A）。
 */
public interface AccountService {

    /** B06：ユーザー名が使われていれば BusinessException。B07：パスワードはハッシュ化して保存する。 */
    Account create(Account account, String rawPassword);
}
```

### `src/main/java/com/example/todo/domain/service/account/AccountServiceImpl.java`

```java
package com.example.todo.domain.service.account;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;

@Service
@Transactional
public class AccountServiceImpl implements AccountService {

    private final AccountRepository accountRepository;

    private final PasswordEncoder passwordEncoder;

    // PasswordEncoder は3つあるので、ログイン時（SpringSecurityConfig）と同じ passwordEncoder を名前で指定する
    public AccountServiceImpl(AccountRepository accountRepository,
            @Qualifier("passwordEncoder") PasswordEncoder passwordEncoder) {
        this.accountRepository = accountRepository;
        this.passwordEncoder = passwordEncoder;
    }

    @Override
    public Account create(Account account, String rawPassword) {
        // B06：ユーザー名は重複できない
        if (accountRepository.findById(account.getUsername()).isPresent()) {
            throw new BusinessException(ResultMessages.error().add("e.td.account.8001"));
        }
        // B07：パスワードはハッシュ化して保存する
        account.setPassword(passwordEncoder.encode(rawPassword));
        try {
            accountRepository.create(account);
        } catch (DuplicateKeyException e) {
            // 存在チェックのあとに、別の人が同じユーザー名で登録した場合（主キー制約で検出）
            throw new BusinessException(ResultMessages.error().add("e.td.account.8001"), e);
        }
        return account;
    }
}
```

### `src/test/java/com/example/todo/domain/service/account/AccountServiceImplTest.java`

```java
package com.example.todo.domain.service.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Optional;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.terasoluna.gfw.common.exception.BusinessException;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;

@ExtendWith(MockitoExtension.class)
class AccountServiceImplTest {

    @Mock
    AccountRepository accountRepository;

    @Mock
    PasswordEncoder passwordEncoder;

    @InjectMocks
    AccountServiceImpl accountService;

    @Test
    void 登録するとパスワードはハッシュ化して保存される_B07() {
        when(accountRepository.findById("taro")).thenReturn(Optional.empty());
        when(passwordEncoder.encode("password123")).thenReturn("{pbkdf2}hashed");
        Account account = new Account();
        account.setUsername("taro");

        Account created = accountService.create(account, "password123");

        assertEquals("{pbkdf2}hashed", created.getPassword());
        verify(accountRepository).create(account);
    }

    @Test
    void ユーザー名が使われていたら登録できない_B06() {
        when(accountRepository.findById("demo")).thenReturn(Optional.of(new Account()));
        Account account = new Account();
        account.setUsername("demo");

        BusinessException e = assertThrows(BusinessException.class,
                () -> accountService.create(account, "password123"));

        assertEquals("e.td.account.8001", e.getResultMessages().getList().get(0).getCode());
        verify(accountRepository, never()).create(any());
    }

    @Test
    void 同時に同じユーザー名が登録されたら登録できない_B06() {
        // 先の確認では見つからないのに、INSERT で主キー制約のエラーになる＝その間に別の人が登録した
        when(accountRepository.findById("taro")).thenReturn(Optional.empty());
        doThrow(new DuplicateKeyException("account_pkey")).when(accountRepository).create(any());
        Account account = new Account();
        account.setUsername("taro");

        BusinessException e = assertThrows(BusinessException.class,
                () -> accountService.create(account, "password123"));

        assertEquals("e.td.account.8001", e.getResultMessages().getList().get(0).getCode());
    }
}
```

- 「同時に同じユーザー名が登録されたら登録できない_B06」では、2人を本当に同時に動かす代わりに、そのとき Service から見えること（`findById` では見つからないのに、`create` が `DuplicateKeyException` になる）を、モックで作っています。`create` を `try` 〜 `catch` で囲んでいないと、`DuplicateKeyException` がそのまま投げられて、このテストが失敗します。

## 演習3: 入力チェック

`AccountController.java`・`SpringSecurityConfig.java`・`AccountControllerTest.java` は、演習4の終わりの形を、演習4の解答に載せています。演習3で書くのは、`AccountController.java` の `initBinder` と、`create` の中の入力エラーの部分、`SpringSecurityConfig.java` の `permitAll()`、`AccountControllerTest.java` の「パスワードが短すぎたり長すぎたりするとエラーになる」です。

### `src/main/java/com/example/todo/app/account/AccountCreateForm.java`

```java
package com.example.todo.app.account;

import java.io.Serializable;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/**
 * アカウント登録画面の入力値（発展A）。
 * 入力チェックは、ハッシュ化する前の平文のパスワードに対して行う。
 */
public class AccountCreateForm implements Serializable {

    private static final long serialVersionUID = 1L;

    @NotBlank
    @Size(min = 4, max = 128)
    @Pattern(regexp = "^[a-zA-Z0-9_]*$")
    private String username;

    /** 上限の128文字は、極端に長い入力でハッシュ化に時間がかかるのを防ぐため。 */
    @NotBlank
    @Size(min = 8, max = 128)
    private String password;

    @NotBlank
    private String confirmPassword;

    @NotBlank
    @Size(max = 128)
    private String firstName;

    @NotBlank
    @Size(max = 128)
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

    public String getConfirmPassword() {
        return confirmPassword;
    }

    public void setConfirmPassword(String confirmPassword) {
        this.confirmPassword = confirmPassword;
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

### `src/main/java/com/example/todo/app/account/AccountCreateFormValidator.java`

```java
package com.example.todo.app.account;

import org.springframework.stereotype.Component;
import org.springframework.validation.Errors;
import org.springframework.validation.Validator;

/**
 * 相関チェック（発展A）：パスワードと確認用パスワードが一致すること。
 * 1つの項目だけでは判断できないチェックなので、Bean Validation ではなく Spring の Validator で書く。
 */
@Component
public class AccountCreateFormValidator implements Validator {

    @Override
    public boolean supports(Class<?> clazz) {
        return AccountCreateForm.class.isAssignableFrom(clazz);
    }

    @Override
    public void validate(Object target, Errors errors) {
        // 単項目チェックでエラーになっている項目は、相関チェックをしない
        if (errors.hasFieldErrors("password") || errors.hasFieldErrors("confirmPassword")) {
            return;
        }
        AccountCreateForm form = (AccountCreateForm) target;
        if (!form.getPassword().equals(form.getConfirmPassword())) {
            errors.rejectValue("confirmPassword", "e.td.account.8002");
        }
    }
}
```

## 演習4: 登録の流れと画面

### `src/main/java/com/example/todo/app/account/AccountController.java`

```java
package com.example.todo.app.account;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.WebDataBinder;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.InitBinder;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.service.account.AccountService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

@Controller
@RequestMapping("account")
public class AccountController {

    private final AccountService accountService;

    private final AccountCreateFormValidator accountCreateFormValidator;

    public AccountController(AccountService accountService,
            AccountCreateFormValidator accountCreateFormValidator) {
        this.accountService = accountService;
        this.accountCreateFormValidator = accountCreateFormValidator;
    }

    /** accountCreateForm の入力チェックに、相関チェックの Validator を追加する（発展A）。 */
    @InitBinder("accountCreateForm")
    public void initBinder(WebDataBinder binder) {
        binder.addValidators(accountCreateFormValidator);
    }

    /** ログイン中のアカウントの情報を表示する（セキュリティチュートリアルと同じ）。 */
    @GetMapping
    public String view(@AuthenticationPrincipal AccountUserDetails userDetails, Model model) {
        Account account = userDetails.getAccount();
        model.addAttribute(account);
        return "account/view";
    }

    /** 発展A：アカウント登録画面を表示する。 */
    @GetMapping("createForm")
    public String createForm(AccountCreateForm accountCreateForm) {
        return "account/createForm";
    }

    /** 発展A：アカウントを登録する。 */
    @PostMapping("create")
    public String create(@Validated AccountCreateForm accountCreateForm, BindingResult bindingResult,
            Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return "account/createForm";
        }

        Account account = new Account();
        account.setUsername(accountCreateForm.getUsername());
        account.setFirstName(accountCreateForm.getFirstName());
        account.setLastName(accountCreateForm.getLastName());
        try {
            accountService.create(account, accountCreateForm.getPassword());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return "account/createForm";
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.account.0001"));
        return "redirect:/login/loginForm";
    }
}
```

### `src/main/java/com/example/todo/config/web/SpringSecurityConfig.java`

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
                // アカウント登録も、ログインしなくても使えるようにする（発展A）
                .requestMatchers("/account/createForm", "/account/create").permitAll()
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

### `src/main/webapp/WEB-INF/views/account/createForm.jsp`

```jsp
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

        <%-- アカウント登録後のメッセージ（リダイレクト前に設定したもの）を表示する（発展A） --%>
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
```

### `src/test/java/com/example/todo/app/account/AccountControllerTest.java`

```java
package com.example.todo.app.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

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
        assertEquals("Yamada", account.getLastName());
    }

    @Test
    void 登録画面はログインしなくても表示できる() throws Exception {
        mockMvc.perform(get("/account/createForm"))
                .andExpect(status().isOk())
                .andExpect(view().name("account/createForm"));
    }

    @Test
    void 登録したアカウントでログインできる() throws Exception {
        mockMvc.perform(create("new_user", "password123", "password123"))
                .andExpect(redirectedUrl("/login/loginForm"));

        mockMvc.perform(formLogin("/login").user("new_user").password("password123"))
                .andExpect(redirectedUrl("/"));
    }

    @Test
    void 日本語や長いパスワードでも登録してログインできる() throws Exception {
        for (String[] c : new String[][] { { "ja_user", "あいうえおかきくけこ" }, { "long_user", "a".repeat(128) } }) {
            mockMvc.perform(create(c[0], c[1], c[1])).andExpect(redirectedUrl("/login/loginForm"));
            mockMvc.perform(formLogin("/login").user(c[0]).password(c[1])).andExpect(redirectedUrl("/"));
        }
    }

    @Test
    void 確認用パスワードが違うとエラーになる() throws Exception {
        mockMvc.perform(create("new_user", "password123", "password999"))
                .andExpect(view().name("account/createForm"))
                .andExpect(model().attributeHasFieldErrorCode("accountCreateForm", "confirmPassword",
                        "e.td.account.8002"));
    }

    @Test
    void パスワードが短すぎたり長すぎたりするとエラーになる() throws Exception {
        for (String password : new String[] { "a".repeat(7), "a".repeat(129) }) {
            mockMvc.perform(create("new_user", password, password))
                    .andExpect(view().name("account/createForm"))
                    .andExpect(model().attributeHasFieldErrorCode("accountCreateForm", "password", "Size"));
        }
    }

    @Test
    void 使われているユーザー名は登録できない_B06() throws Exception {
        mockMvc.perform(create("demo", "password123", "password123"))
                .andExpect(view().name("account/createForm"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    private MockHttpServletRequestBuilder create(String username, String password, String confirmPassword) {
        return post("/account/create").with(csrf())
                .param("username", username)
                .param("password", password)
                .param("confirmPassword", confirmPassword)
                .param("firstName", "Hanako")
                .param("lastName", "Sato");
    }
}
```

## 演習5: ブラウザで動かす

- 手順2：何も入力しないと、5つの項目すべてに「〇〇を入力してください。」が出ます。このとき、パスワードと確認用パスワードはどちらも空なので、Validator は相関チェックをせず、「一致しません」は出ません。ユーザー名とパスワードの欄には、文字数のメッセージも並びます。`@NotBlank` と `@Size` の両方に合わないからです。
- 手順2：7文字のパスワードと、違う確認用パスワードを入れると（ほかの項目は正しい値）、文字数のメッセージだけが出ます。パスワードがすでに単項目チェックでエラーになっているので、Validator は比べずに終わります。文字数を直したあとで、まだ一致していなければ、そのとき「一致しません」と出ます。
- 手順6：`/account` は、ログイン中のアカウントの情報を表示する画面です。`permitAll()` に `/account/**` と書くと、この画面までログインなしで開けるようになります。ログインしているユーザーがいないので、`AccountController` の `view` で例外になり、500 のエラー画面になります。
- 手順7：同じパスワードで登録しても、`{pbkdf2}` のあとのハッシュ値は毎回違います。`encode` がランダムなソルトを混ぜているからです。

## 演習6: 考えてみよう

**1. ハッシュ化せずに保存すると**

`password123` のように `{…}` の付かない値が保存されます。ログインのとき、`DelegatingPasswordEncoder` は先頭の `{…}` から方式を決めようとしますが、方式の名前がないので比べられず、例外になってログインできません（`There is no PasswordEncoder mapped for the id "null"`）。ログインできないだけでなく、データベースが漏れたときにパスワードがそのまま見えてしまいます。

**2. 「すでに使われています」の危険**

このメッセージを手がかりに、どのユーザー名が存在するかを調べられてしまいます（存在するユーザー名が分かれば、パスワードの総当たりの対象を絞れます）。それでも多くのサービスが出すのは、利用者が別のユーザー名を選ぶには、使えない理由を伝える必要があるからです。代わりに、同じところから短い時間に何度も登録を試せないようにする、ログインの失敗メッセージでは「ユーザー名とパスワードのどちらが違うか」を区別しない（Day16）、などで危険を小さくします。

**3. 相関チェックを Service で書くと**

確認用パスワードは、入力ミスを防ぐための **画面の項目** で、アカウントのデータ（`Account`）にはありません。Service で確かめるには、Service の引数に画面の都合の値を増やすことになり、ドメイン層が画面のことを知ってしまいます。また、Validator ならエラーを `confirmPassword` の項目に付けて、その入力欄の横に表示できますが、Service の業務エラー（`BusinessException`）では画面の上にまとめて出すことになります。画面の入力の正しさはアプリケーション層、データの正しさ（重複しない、ハッシュ化する）はドメイン層、と分けるのが基本です。
