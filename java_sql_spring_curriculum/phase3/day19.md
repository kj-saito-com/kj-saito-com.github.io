---
layout: default
title: "Day 19: アカウント登録（パスワードのハッシュ化、相関チェック）"
---
# Day 19: アカウント登録（パスワードのハッシュ化、相関チェック）

## 学習の目的と背景

1周目のアプリでは、ユーザーは初期データの `demo` だけで、ほかのユーザーは SQL で入れるしかありませんでした。今日は、ログイン画面から **自分でアカウントを登録できる** ようにします。今日で、統一仕様の機能（F01〜F09）がすべてそろい、`reference-app/final` と同じ形になります。

アカウント登録では、次の3つを学びます。

| 学ぶこと | 内容 |
|---|---|
| パスワードのハッシュ化（B07） | パスワードはそのまま保存せず、元に戻せない形（ハッシュ値）にして保存する |
| 相関チェック | 「パスワードと確認用パスワードが同じ」のような、**2つ以上の項目を比べる** 入力チェック |
| 重複のチェック（B06） | ユーザー名は、すでに使われていたら登録できない。同時に登録された場合も、データベースの主キー制約で防ぐ |

**今日の業務ルール**

| No | ルール | 違反したとき |
|---|---|---|
| B06 | ユーザー名は重複できない | 登録できない（業務エラー） |
| B07 | パスワードはハッシュ化して保存する（ブランクプロジェクトの初期設定の PBKDF2）。平文では保存しない | ― |

**前提**

- Day18 の演習が終わっていること
- Day16（Spring Security、`PasswordEncoder`、`permitAll`）、Day15（入力チェック、Form）
- 今日の作業用のブランチ（`day19`）を作っておくこと（前の日のプルリクエストがまだマージされていないときは、[Gitによる資産管理](../phase0/git.md)の「6.5 前の日のレビューを待っているときの始め方」の手順で作ります）

---

## 1. パスワードのハッシュ化（B07）

### 1.1 なぜハッシュ化するのか

データベースのデータが漏れてしまったときに、パスワードがそのまま保存されていると、すぐに不正ログインされます。多くの人は同じパスワードを別のサービスでも使っているので、被害はこのアプリだけで済みません。

そこで、パスワードは **ハッシュ関数** で変換した値（ハッシュ値）だけを保存します。

- ハッシュ値から、元のパスワードには戻せません。
- ログインのときは、入力されたパスワードを同じ方法でハッシュ化し、保存しているハッシュ値と同じかどうかを比べます。

### 1.2 PasswordEncoder

Spring Security の `PasswordEncoder` が、ハッシュ化と比較をしてくれます。

| メソッド | 意味 |
|---|---|
| `encode(平文)` | ハッシュ化する。登録のときに使う |
| `matches(平文, ハッシュ値)` | 同じパスワードかどうかを比べる。ログインのときに Spring Security が使う |

ブランクプロジェクトの `ApplicationContextConfig` には、`passwordEncoder` という名前の `DelegatingPasswordEncoder` が定義されています（Day16）。ハッシュ値の先頭に `{pbkdf2}` のような **方式の名前** が付き、その方式でハッシュ化・比較します。初期データの `demo` のパスワードも `{pbkdf2}…` の形です。

```
{pbkdf2}6d9b8764c4873286f2334f50814c2aa8e396b46d85afaeb12d4120dfae7c28…
```

- PBKDF2 は、わざと計算に時間がかかるようにしたハッシュ化の方式です。漏れたハッシュ値から、総当たりでパスワードを探すのに時間がかかるようにしています。
- `encode` は、毎回ちがう **ソルト**（ランダムな値）を混ぜるので、同じパスワードでも毎回ちがうハッシュ値になります。そのため、「ハッシュ値が同じユーザーは、パスワードも同じ」ということが分かりません。

> ブランクプロジェクトには、`passwordEncoder` のほかに、`pbkdf2PasswordEncoder` と `bCryptPasswordEncoder` の Bean もあります。`PasswordEncoder` 型の Bean が3つあるので、型だけでは1つに決まりません。`@Qualifier("passwordEncoder")` で名前を指定して、ログインのとき（`SpringSecurityConfig`）と同じものを使います。

### 1.3 パスワードの長さ

統一仕様では、パスワードは **8〜128文字** です。

- 下限の8文字は、短すぎて推測されやすいパスワードを防ぐためです。
- 上限の128文字は、極端に長い入力でハッシュ化に時間がかかり、サーバーが重くなるのを防ぐためです。

## 2. 相関チェック

### 2.1 単項目チェックと相関チェック

| | 単項目チェック | 相関チェック |
|---|---|---|
| 確かめること | 1つの項目だけで判断できること（必須、文字数、使える文字） | 2つ以上の項目を比べないと判断できないこと（パスワードと確認用パスワードが同じ） |
| 書き方 | Form のフィールドに Bean Validation のアノテーション（`@NotBlank`、`@Size`、`@Pattern`） | Spring の `Validator` を実装したクラス |

### 2.2 Validator

```java
@Component
public class AccountCreateFormValidator implements Validator {

    @Override
    public boolean supports(Class<?> clazz) {
        return AccountCreateForm.class.isAssignableFrom(clazz);   // どの Form をチェックするか
    }

    @Override
    public void validate(Object target, Errors errors) {
        AccountCreateForm form = (AccountCreateForm) target;
        if (!form.getPassword().equals(form.getConfirmPassword())) {
            errors.rejectValue("confirmPassword", "e.td.account.8002");   // 項目名、メッセージコード
        }
    }
}
```

- `errors.rejectValue(項目名, メッセージコード)` で、その項目のエラーにします。画面では `<form:errors path="confirmPassword" />` に表示されます。
- **単項目チェックでエラーになっている項目は、相関チェックをしない** ようにします。たとえばパスワードが空のときに「一致しません」まで表示されると、利用者はどちらを直せばよいか迷います。また、空（`null`）のまま `equals` を呼ぶと `NullPointerException` になります。

```java
        if (errors.hasFieldErrors("password") || errors.hasFieldErrors("confirmPassword")) {
            return;
        }
```

### 2.3 Controller に Validator を登録する

Controller に `@InitBinder` を付けたメソッドを作り、Validator を足します。

```java
    @InitBinder("accountCreateForm")
    public void initBinder(WebDataBinder binder) {
        binder.addValidators(accountCreateFormValidator);
    }
```

- `@InitBinder("accountCreateForm")` の名前は、Model に入る Form の名前（クラス名の先頭を小文字にしたもの）です。名前を書かないと、この Controller のすべての Form（ログイン中のアカウントの表示など）にも Validator が使われ、`supports` で対象外の Form にも呼ばれてエラーになることがあります。
- こうしておくと、`@Validated AccountCreateForm accountCreateForm` の入力チェックで、Bean Validation（単項目チェック）のあとに、Validator（相関チェック）も実行されます。結果はどちらも `BindingResult` に入ります。

## 3. 重複のチェック（B06）

Service で、登録する前にユーザー名が使われていないかを `findById` で確かめ、使われていれば業務エラー（`e.td.account.8001`）にします。

ただし、これだけでは十分ではありません。2人がほぼ同時に同じユーザー名で登録すると、どちらの `findById` も「まだない」と判断し、両方が `INSERT` に進みます（Day18 の B01 と同じ問題です）。

このときは、`account` テーブルの **主キー制約** が、あとの `INSERT` をエラーにします。MyBatis と Spring は、このエラーを `DuplicateKeyException` という例外にして投げるので、Service でこれを受け取り、同じ業務エラーにします。

```java
        try {
            accountRepository.create(account);
        } catch (DuplicateKeyException e) {
            // 存在チェックのあとに、別の人が同じユーザー名で登録した場合（主キー制約で検出）
            throw new BusinessException(ResultMessages.error().add("e.td.account.8001"), e);
        }
```

> 「先に確かめる」のは、ほとんどの場合に分かりやすいメッセージを出すため、「主キー制約」は、同時に登録されたときにも **データを確実に正しく保つため** です。データベースの制約は最後の守りです。

## 4. 画面の流れ

| HTTPメソッド | URL | 処理 |
|---|---|---|
| GET | `/account/createForm` | 登録画面を表示する（ログインしなくても使える） |
| POST | `/account/create` | 登録する。成功：「アカウントを登録しました。ログインしてください。」をフラッシュ属性に入れて、ログイン画面へリダイレクト。入力エラー・業務エラー：登録画面にメッセージを出す |

ログインしていない人が使う画面なので、`SpringSecurityConfig` で `permitAll()` にします（Day16 のログイン画面と同じ）。

> 登録したあと、自動でログインした状態にはしません。ログイン画面で、登録したユーザー名とパスワードでログインしてもらうことで、登録した内容が正しいことを確かめられます。

---

## 実践課題（演習）

完成版のコードは、[`reference-app/final`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/final) です。今日の演習が終わると、同じ形になります。

### 演習1: メッセージを足す（難易度：基本）

#### 課題

`application-messages.properties` に、アカウント登録のメッセージを足します。

1. ToDo のメッセージの下に、次の3つを足します（文言は統一仕様の「5.6 メッセージ」）。

```properties
i.td.account.0001 = アカウントを登録しました。ログインしてください。
e.td.account.8001 = このユーザー名はすでに使われています。
e.td.account.8002 = パスワードと確認用パスワードが一致しません。
```

2. 入力チェックのメッセージに、次を足します。`// TODO:` の部分を埋めてください。

```properties
Size.accountCreateForm.username = {0}は{2}文字以上{1}文字以内で入力してください。
# TODO: Size.accountCreateForm.password（ユーザー名と同じ文言）
# TODO: Size.accountCreateForm.firstName と lastName（「{0}は{1}文字以内で入力してください。」）
Pattern.accountCreateForm.username = {0}は半角英数字と「_」だけで入力してください。

# 項目名
username = ユーザー名
# TODO: password（パスワード）、confirmPassword（確認用パスワード）、firstName（名）、lastName（姓）
```

> `@Pattern` のメッセージは、正規表現をそのまま見せても利用者には分からないので、何を入力すればよいかを日本語で書きます。

### 演習2: Service（難易度：応用）

#### 課題

`com.example.todo.domain.service.account` パッケージに、次の2つを作ってください。

```java
package com.example.todo.domain.service.account;

import com.example.todo.domain.model.Account;

/**
 * アカウントの登録（Day19）。
 */
public interface AccountService {

    /** B06：ユーザー名が使われていれば BusinessException。B07：パスワードはハッシュ化して保存する。 */
    Account create(Account account, String rawPassword);
}
```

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
        // TODO: B06：findById でユーザー名が使われていれば BusinessException（e.td.account.8001）
        // TODO: B07：passwordEncoder でハッシュ化したパスワードを account に入れる
        // TODO: accountRepository.create で登録する。DuplicateKeyException になったら、
        //       同じ業務エラー（e.td.account.8001）にする（「3. 重複のチェック」）
        return account;
    }
}
```

**テスト：`AccountServiceImplTest`**（`src/test/java` の同じパッケージ）

```java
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

        // TODO: 戻り値のパスワードが "{pbkdf2}hashed"（ハッシュ化した値）であることと、
        //       accountRepository.create が呼ばれたことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void ユーザー名が使われていたら登録できない_B06() {
        // TODO: findById("demo") がアカウントを返すようにし、create で BusinessException になること、
        //       メッセージのコードが e.td.account.8001 であること、accountRepository.create が呼ばれないことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
}
```

#### 実装ヒント

1. テストでは、`PasswordEncoder` もモックにします。本物のハッシュ化は時間がかかり、毎回ちがう値になるので、「`encode` の戻り値がそのまま保存される」ことを確かめれば十分です。本物の `PasswordEncoder` で正しくログインできることは、演習4の Controller のテストで確かめます。
2. 必要な `import static` は、`org.junit.jupiter.api.Assertions.*`（`assertEquals`、`assertThrows`、`fail`）と `org.mockito.Mockito.*`（`when`、`verify`、`never`）、`org.mockito.ArgumentMatchers.any` です。

### 演習3: Form と Validator（難易度：基本）

#### 課題

`com.example.todo.app.account` パッケージに、次の2つを作ってください。

**① `AccountCreateForm`**：統一仕様の「5.5」の `AccountCreateForm` の表のとおりに、5つの項目と入力チェックを書きます。

```java
public class AccountCreateForm implements Serializable {

    private static final long serialVersionUID = 1L;

    @NotBlank
    @Size(min = 4, max = 128)
    @Pattern(regexp = "^[a-zA-Z0-9_]*$")
    private String username;

    /** 上限の128文字は、極端に長い入力でハッシュ化に時間がかかるのを防ぐため。 */
    // TODO: password（必須、8〜128文字）

    // TODO: confirmPassword（必須）

    // TODO: firstName、lastName（どちらも必須、128文字以内）

    // TODO: ゲッターとセッター
}
```

> 入力チェックは、ハッシュ化する **前の** 平文のパスワードに対して行います。`Account` の `password`（ハッシュ値が入る）とは、意味がちがう値です。そのため、Form を `Account` に詰め替えるとき、パスワードは詰め替えずに、Service に別の引数で渡します。

**② `AccountCreateFormValidator`**：「2.2 Validator」のコードに、「単項目チェックでエラーになっている項目は、相関チェックをしない」処理を入れて作ります。`@Component` を付けて、Controller に注入できるようにします。

### 演習4: Controller と画面（難易度：応用）

#### 課題

**① `AccountController`**

```java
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

    // TODO: accountCreateForm の入力チェックに、相関チェックの Validator を追加する（@InitBinder）

    /** ログイン中のアカウントの情報を表示する（セキュリティチュートリアルと同じ）。 */
    @GetMapping
    public String view(@AuthenticationPrincipal AccountUserDetails userDetails, Model model) {
        ...（1周目のまま）...
    }

    /** Day19：アカウント登録画面を表示する。 */
    @GetMapping("createForm")
    public String createForm(AccountCreateForm accountCreateForm) {
        return "account/createForm";
    }

    /** Day19：アカウントを登録する。 */
    @PostMapping("create")
    public String create(@Validated AccountCreateForm accountCreateForm, BindingResult bindingResult,
            Model model, RedirectAttributes attributes) {
        // TODO: 入力エラーなら登録画面をもう一度表示する
        // TODO: Form のユーザー名・名・姓を新しい Account に入れ、accountService.create(account, 平文のパスワード) を呼ぶ。
        //       業務エラー（B06）なら、メッセージを Model に入れて登録画面を表示する
        // TODO: 成功したら i.td.account.0001 をフラッシュ属性に入れて、ログイン画面（/login/loginForm）へリダイレクトする
        return "redirect:/login/loginForm";
    }
}
```

> `createForm` の引数に `AccountCreateForm accountCreateForm` と書くと、空の Form が Model に入ります。画面の `<form:form modelAttribute="accountCreateForm">` が、この Form を使います。

**② `SpringSecurityConfig`**：`authorizeHttpRequests` に、`/account/createForm` と `/account/create` をログインしなくても使えるようにする設定を足します。

```java
        http.authorizeHttpRequests(authz -> authz
                .dispatcherTypeMatchers(DispatcherType.FORWARD, DispatcherType.ERROR).permitAll()
                // ログイン画面は、ログインしなくても見られるようにする
                .requestMatchers("/login/**").permitAll()
                // アカウント登録も、ログインしなくても使えるようにする（Day19）
                // TODO: ここに .requestMatchers(…).permitAll() を足す
                // それ以外はログインが必要
                .requestMatchers("/**").authenticated());
```

> Day16 から引き継いだ最後の行 `.requestMatchers("/**").authenticated()` より **前** に書いてください。設定は上から順に見て、最初に当てはまったものが使われます。後ろに足すと、`/account/createForm` が先に `/**`（すべての URL）に当てはまり、ログインしていないとログイン画面へリダイレクトされてしまいます。

**③ `account/createForm.jsp`（新しく作る）**

ToDo の更新画面（Day17）と同じ形で、次を作ります。

- タイトル「Create Account」、`<t:messagesPanel />`（業務エラーのメッセージ）
- `/account/create` に POST する `<form:form modelAttribute="accountCreateForm">`
- ユーザー名・パスワード・確認用パスワード・姓・名の入力欄と、それぞれの `<form:errors>`
  - パスワードの2つは `<form:password>` にします。`<form:password>` は、エラーで画面に戻ったとき、入力したパスワードを表示しません（ページの HTML にパスワードが残らないようにするため）。
  - ユーザー名の下に「4〜128文字。半角英数字と「_」が使えます」、パスワードの下に「8〜128文字」と説明を書きます。
- 「Create」ボタンと、ログイン画面に戻るリンク

**④ `login/loginForm.jsp`**

- 登録が終わったあとのメッセージを表示するため、`<t:messagesPanel />` を足します（ログインに失敗したときのメッセージとは別のものです）。
- 「アカウントを登録する」リンク（`${pageContext.request.contextPath}/account/createForm`）を足します。

**⑤ テスト：`AccountControllerTest`**

1周目のテスト（ログイン中のアカウント情報を表示できる）に、次のテストを足します（雛形のままだと `fail` で失敗します）。

```java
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

        // 本物の PasswordEncoder でハッシュ化して保存し、ログインのときに同じパスワードと判定できること
        mockMvc.perform(formLogin("/login").user("new_user").password("password123"))
                .andExpect(redirectedUrl("/"));
    }

    @Test
    void 日本語や長いパスワードでも登録してログインできる() throws Exception {
        // TODO: 「あいうえおかきくけこ」と、128文字の「a」のパスワードで、それぞれ別のユーザーを登録し、ログインできることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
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
        // TODO: 7文字と129文字のパスワードで、password 項目に Size のエラーになることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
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
```

- `formLogin` は `org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin` です。ログイン画面からユーザー名とパスワードを送るのと同じリクエストを作ります。
- テストは `@Transactional` でロールバックされるので、登録したアカウントはデータベースに残りません。

#### 動かし方

`（リポジトリ）\todo` フォルダで `mvn test` を実行し、`Tests run: 44, Failures: 0, Errors: 0` になれば成功です。

### 演習5: ブラウザで動かす（難易度：基本）

#### 課題

1. ログアウトした状態で、ログイン画面の「アカウントを登録する」から登録画面を開けることを確かめる。
2. 次の入力で、それぞれのメッセージが出ることを確かめる。
   - 何も入力しない
   - ユーザー名に「ab」（短い）、「taro!」（使えない文字）
   - パスワードに7文字
   - パスワードと確認用パスワードを違う値にする
   - ユーザー名に「demo」（使われている）
3. エラーで画面に戻ったとき、パスワードの欄が空になっていることを確かめる。
4. 正しく入力して登録し、ログイン画面に「アカウントを登録しました。ログインしてください。」と表示されることを確かめる。そのユーザーでログインし、ToDo が1件もないこと（`demo` の ToDo が見えないこと）を確かめる。
5. A5:SQL Mk-2 で `SELECT username, password FROM account;` を実行し、登録したユーザーのパスワードが `{pbkdf2}…` の形で保存されていて、入力したパスワードがどこにも見えないことを確かめる。同じパスワードでもう1人登録し、ハッシュ値が違うことも確かめる。

### 演習6: 考えてみよう（難易度：発展）

#### 課題

次の問いに、それぞれ3〜5行で答えてください。

1. パスワードを `encode` せずにそのまま保存すると、ログインはどうなりますか。（ヒント：`DelegatingPasswordEncoder` は、ハッシュ値の先頭の `{pbkdf2}` を見て方式を決めます）
2. 「このユーザー名はすでに使われています」というメッセージには、どんな危険がありますか。それでも多くのサービスがこのメッセージを出すのはなぜですか。
3. 相関チェックを、Controller ではなく Service（`AccountServiceImpl`）で書くと、どんな違いがありますか。

---

## 解説と補足

### 今日変えたところ（層ごと）

| 層 | ファイル | 変更 |
|---|---|---|
| Service | `AccountService`、`AccountServiceImpl` | 重複のチェック（B06）、ハッシュ化（B07） |
| アプリケーション層 | `AccountCreateForm`、`AccountCreateFormValidator`、`AccountController` | 単項目チェック、相関チェック、登録の流れ |
| 設定 | `SpringSecurityConfig` | 登録画面を `permitAll()` |
| 画面 | `account/createForm.jsp`、`login/loginForm.jsp` | 登録画面、登録後のメッセージとリンク |
| メッセージ | `application-messages.properties` | アカウントのメッセージ、入力チェックのメッセージ |

Repository（`AccountRepository.create`）は Day17 で作ってあるので、今日は変えません。

### 2周目のまとめ

| Day | 1周目の問題 | 直したこと |
|---|---|---|
| 17 | ToDo が全員で共有、文言がコードの中 | 持ち主（B03）、更新と楽観ロック（B05）、メッセージファイル |
| 18 | 一覧が長い、同時に作成すると B01 が破れる | 検索・ページ切り替え、未完了に戻す（B04）、行ロック |
| 19 | ユーザーを増やせない | アカウント登録（B06・B07）、相関チェック |

明日の Day20 は、ここまでのアプリに新しい機能を、自分で設計から足す総合演習です。

## 解答例

<a href="answers/day19">解答例はこちら</a>
