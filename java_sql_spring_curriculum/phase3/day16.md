---
layout: default
title: "Day 16: ログイン（Spring Security）"
---
# Day 16: ログイン（Spring Security）

## 学習の目的と背景

Day15 で ToDo の画面ができましたが、今は誰でも URL を開くだけで使えます。今日は **ログイン** を作り、ログインした人だけがアプリを使えるようにします。TERASOLUNA 公式の「セキュリティチュートリアル」と同じ範囲です。

**今日の終わりには、1周目（公式チュートリアルの範囲）のアプリが完成します。**

| 作るもの | 層 | 役割 |
|---|---|---|
| `account` テーブル、`data.sql` | データベース | アカウント（ユーザー名・パスワード・氏名）と、動作確認用の `demo` アカウント |
| `Account`、`AccountRepository` と XML | ドメイン層 | アカウントのデータと、ユーザー名で探す SQL |
| `AccountSharedService`、`AccountSharedServiceImpl` | ドメイン層 | ユーザー名でアカウントを探す処理 |
| `AccountUserDetails`、`AccountUserDetailsService` | ドメイン層 | Spring Security に「ログインしようとしている人の情報」を渡す部品 |
| `SpringSecurityConfig`（変更） | 設定 | ログイン画面の場所、ログインが必要な URL、パスワードの照合方法 |
| `LoginController`、`login/loginForm.jsp` | アプリケーション層 | ログイン画面 |
| `AccountController`、`account/view.jsp` | アプリケーション層 | ログイン中のアカウントの情報を表示する画面 |
| `welcome/home.jsp`（変更） | アプリケーション層 | 氏名、各画面へのリンク、ログアウトボタンを表示する |

**前提**

- Day15 の演習が終わっていること
- Day11 の「Cookie とセッション」（ログインの状態をどう覚えているか）
- 今日の作業用のブランチ（`day16`）を作っておくこと（前の日のプルリクエストがまだマージされていないときは、[Gitによる資産管理](../phase0/git.md)の「8.2 前の日のレビューを待っているときの始め方」の手順で作ります）

---

## 1. 認証と認可

| 言葉 | 意味 | 今日作るもの |
|---|---|---|
| **認証**（Authentication） | 「あなたは誰か」を確かめること | ユーザー名とパスワードによるログイン |
| **認可**（Authorization） | 「その操作をしてよいか」を確かめること | ログインしていない人は、ログイン画面以外を見られない |

**Spring Security** は、認証・認可・セキュリティ対策（CSRF 対策、セッション管理など）を行うライブラリです。ブランクプロジェクトに最初から入っていて、`SpringSecurityConfig` で設定します。

## 2. ログインの流れ

{% include figure.html src="phase3/login.svg" alt="①ログインしていない人が GET /todo/list を送ると、Spring Security が「ログインが必要」と判断し、開こうとした URL を覚えて、302 で /login/loginForm へ移す。②GET /login/loginForm を LoginController が受け、login/loginForm.jsp（ログイン画面）を返す。③POST /login で username=demo、password=demo、_csrf を送ると、Spring Security がログイン処理を行う。自分で Controller は作らない。(a) AccountUserDetailsService.loadUserByUsername(&quot;demo&quot;) を呼び、AccountSharedService、AccountRepository を通して account テーブルから探す。(b) 入力されたパスワードと、データベースのハッシュ値を PasswordEncoder で照合する。(c) 合っていれば、ログインした人の情報（AccountUserDetails）をセッションに保存し、セッションIDを新しくする。成功なら 302 で、①で開こうとした /todo/list へ移る。失敗なら 302 で /login/loginForm?error=true へ移る。④GET /todo/list を Cookie の JSESSIONID を付けて送ると、ログイン済みなので Spring Security が通し、Spring MVC の DispatcherServlet が TodoController.list() を呼ぶ。todo/list.jsp が動いて、一覧画面が表示される。" caption="ログインの流れ" %}

- **POST /login の処理は Spring Security が行います。** 自分で作るのは、ログイン画面（②）と、「ユーザー名からアカウントを探す部品」（③(a)）です。
- ③(c) で **セッションIDを新しくする** のは、ログイン前のセッションIDを他人に知られていても、なりすましできないようにするためです（**セッション固定攻撃** の対策）。Spring Security が自動で行います。

## 3. パスワードの保存：ハッシュ化

パスワードは、**そのまま（平文で）データベースに保存してはいけません。** データベースの中身が漏れたとき、全員のパスワードがそのまま知られてしまうからです。

代わりに、**ハッシュ化** した値を保存します。ハッシュ化は、パスワードを「元に戻せない別の文字列」に変換することです。ログインのときは、入力されたパスワードを同じ方法で変換し、保存してある値と一致するかを比べます。

ブランクプロジェクトは、**PBKDF2** という方式でハッシュ化する設定になっています（`ApplicationContextConfig` の `passwordEncoder`）。データベースには、次のような形で保存されます。

```
{pbkdf2}6d9b8764c4873286f2334f50814c2aa8e396b46d85afaeb12d4120dfae7c2837943c0fdc1e0d83d307ac28f9f5a4d8df
```

- 先頭の `{pbkdf2}` は、「どの方式でハッシュ化したか」の印です。
- PBKDF2 は、ハッシュ化のたびにランダムな値（**ソルト**）を混ぜるので、同じパスワードでも毎回違う値になります。

> 今日は、`demo` アカウント（パスワード `demo`）のハッシュ値を `data.sql` で直接入れます。画面からアカウントを登録して、パスワードをハッシュ化して保存する処理は、発展Aで作ります。

## 4. Spring Security に渡す部品

### 4.1 `UserDetailsService` と `UserDetails`

Spring Security は、ログインのときに **`UserDetailsService`** インタフェースの `loadUserByUsername(ユーザー名)` を呼び、ユーザーの情報（**`UserDetails`**：ユーザー名、ハッシュ化したパスワード、権限）を受け取ります。

| 作るクラス | 役割 |
|---|---|
| `AccountUserDetailsService` | `UserDetailsService` の実装。`AccountSharedService` でアカウントを探し、`AccountUserDetails` にして返す。見つからなければ `UsernameNotFoundException` を投げる |
| `AccountUserDetails` | `UserDetails` の実装。Spring Security の `User` クラスを継承し、`Account` を持たせる。ログイン中の人の氏名などを画面に出すときに使う |

### 4.2 ログイン中の人の情報は、どこにあるのか

ログインした人の情報は、**サーバの中のセッション** にあります。Day11 の1.5節「HTTPはステートレス：Cookieとセッション」で見た「箱」に、`AccountUserDetails` が入っている形です。

**ログインしたとき**

1. `AccountUserDetailsService` が、`account` テーブルから読んだ値で `AccountUserDetails` を作ります。
2. パスワードが合っていれば、Spring Security が、その `AccountUserDetails` をセッションに保存します。
3. ブラウザに渡るのは、セッションを見分ける番号（セッションID）だけです。`JSESSIONID` という名前の Cookie に入っています。ユーザー名や氏名は、Cookie に入っていません。

**次のリクエストから**

1. ブラウザが、`JSESSIONID` の Cookie を付けてリクエストを送ります。
2. サーバは、その番号のセッションを探し、中から `AccountUserDetails` を取り出します。見つからなければ、ログインしていない人として扱い、ログイン画面に移します。
3. Controller のメソッドの引数に `@AuthenticationPrincipal` が付いていれば、Spring が、取り出した `AccountUserDetails` をその引数に渡します。

**プリンシパル**（principal）は、「認証された本人」という意味の言葉です。`@AuthenticationPrincipal` は、「ログインで確かめた本人の情報を、ここに渡してください」という印です。

**「誰の操作か」は、この値で決めます。** 利用者が書き換えられるかどうかが、画面から送られてくる値と違うからです。

| 値 | どこにあるか | 利用者が書き換えられるか |
|---|---|---|
| `@AuthenticationPrincipal` で受け取る値 | サーバの中（セッション） | 書き換えられない。パスワードを確かめたあとに、サーバが入れた値なので、「誰の操作か」を決めるのに使える |
| URL のパラメータ、フォームの入力値、隠し項目 | ブラウザから送られてくる | 書き換えられる。Form に同じ名前のフィールドがあれば、入力欄がなくても値が入る（[Day15 の3.1節「Form」](day15#31-form)） |

> **Cookie の `JSESSIONID` は、利用者が書き換えられるのでは？**
>
> 書き換えられます。でも、でたらめな番号にしても、その番号のセッションがないので、ログインしていない人として扱われるだけです。セッションの中身は変わりません。困るのは、ほかの人の番号を知られたときです（Day11 の1.5節のセッションハイジャック）。そのため、セッションIDは推測できない長い文字列になっています。

演習7「ブラウザで動かす」で、Cookie を消すとどうなるかを確かめます。

### 4.3 ログインした人の情報を使う

- **Controller**：引数に `@AuthenticationPrincipal AccountUserDetails userDetails` と書くと、ログイン中の人の `AccountUserDetails` が渡されます。ユーザー名は `userDetails.getUsername()` で取り出せます。
- **JSP**：`<sec:authentication property="principal.account" var="account" />` で、ログイン中の人の `Account` を `account` という変数に入れられます。`principal` は、4.2節のプリンシパル（`AccountUserDetails`）のことです。

## 5. `SpringSecurityConfig` の設定

ブランクプロジェクトの `SpringSecurityConfig` の `filterChain` メソッドは、今は次のようになっていて、すべての URL を誰でも見られます。

```java
http.formLogin(Customizer.withDefaults());
http.logout(Customizer.withDefaults());
...
http.authorizeHttpRequests(authz -> authz.requestMatchers("/**").permitAll());
```

これを、次のように変えます（演習4）。

| 設定 | 内容 |
|---|---|
| `formLogin` | ログイン画面は `/login/loginForm`、ログイン処理は `/login`、失敗したら `/login/loginForm?error=true` |
| `logout` | ログアウトしたら `/` へ。セッションIDの Cookie（`JSESSIONID`）を消す |
| `authorizeHttpRequests` | `/login/**` は誰でも見られる。それ以外はログインが必要 |

**パスワードの照合方法をはっきり指定する**

ブランクプロジェクトの `ApplicationContextConfig` には、`PasswordEncoder`（パスワードのハッシュ化・照合の部品）の Bean が3つ（`passwordEncoder`、`pbkdf2PasswordEncoder`、`bCryptPasswordEncoder`）あります。3つあると、Spring Security はどれを使えばよいか自動では決められず、**正しいパスワードでもログインできません**。そこで、セキュリティチュートリアルと同じく、`passwordEncoder` を使う **`DaoAuthenticationProvider`**（ユーザー名とパスワードでログインを判定する部品）の Bean を定義します。

## 6. ログイン画面と CSRF

ログイン画面のフォームは、`POST /login` に `username` と `password` という名前で送ります（Spring Security が決めている名前です）。ログアウトのフォームは、`POST /logout` に送ります（GET ではログアウトできません。リンクを踏ませるだけで勝手にログアウトさせられないようにするためです）。

**ログインとログアウトのフォームは、Day15 のフォームと形が違います。** 送り先の `POST /login` と `POST /logout` は、Controller に届く前に **Spring Security が受け取って処理する** からです。受け取る Controller のメソッドがないので、入力値を入れる Form クラスも作りません。

| | ToDo の作成（Day15） | ログイン・ログアウト（今日） |
|---|---|---|
| POST を受け取るもの | `TodoController` | Spring Security |
| Form クラス | `TodoForm` | **作らない** |
| `<form:form>` の `modelAttribute` | `todoForm` | **書かない** |
| 入力欄とボタン | `<form:input>`、`<form:button>` | `form:` の付かない、普通の HTML の `<input>`、`<button>` |

それでも、外側は普通の `<form>` ではなく `<form:form>` で書きます。どちらも POST なので **CSRF トークンが必要** で、`<form:form>` を使えば、トークンの隠し項目が自動で入るからです。

中の入力欄とボタンに `<form:input>` や `<form:button>` を使うと、**画面を開いたときに 500 エラーになります。** `form:` の付くタグは、`modelAttribute` の Form を Model から探しますが（Day15 の7.1節「タグライブラリ」）、このフォームには、対応する Form がないためです。

> **ログイン画面に、入力チェックはないのか**
>
> 今日のログイン画面には、入力チェックを入れません。ユーザー名が空でも、Spring Security が「そのユーザーはいない」と判断し、パスワードが違うときと同じように、ログインに失敗します。入力チェックは、1つの項目を調べる **単項目チェック** を Day15 で作りました。2つの項目を比べる **相関チェック** は、Day19 の作成日検索で、開始日と終了日の順序を確かめるときに作ります。
>
> 現場では、ログイン画面にも入力チェックを入れることがあります。`POST` をいったん Controller で受け取り、Form で入力チェックをしてから、問題がなければ Spring Security の処理に **フォワード**（サーバの中での転送）する形です。この形なら、Form クラスも Controller のメソッドも作ります。この教材では作りませんが、書き方は、TERASOLUNA のガイドラインの [「認証時の入力チェック」](https://terasolunaorg.github.io/guideline/5.11.0.RELEASE/ja/Security/Authentication.html#springsecurityauthenticationbeanvalidation) にあります。

ログインに失敗したときの理由（例外）は、Spring Security がセッションに `SPRING_SECURITY_LAST_EXCEPTION` という名前で保存します。ログイン画面でそれを表示するため、共通の `include.jsp` の `session="false"` を `session="true"` に変えます（セキュリティチュートリアルと同じ）。

---

## 実践課題（演習）

### 演習1: `account` テーブルと初期データ（難易度：基本）

#### 課題

1. Day12 で作った `src/main/resources/database/schema.sql` を、次のように変えます。

   ```sql
   -- 1周目（Day12〜16）のテーブル。何度実行しても同じ状態になる。
   DROP TABLE IF EXISTS todo;
   -- TODO: account テーブルがあれば消す

   -- Day12：Todoチュートリアルと同じ todo テーブル
   CREATE TABLE todo (
       todo_id    VARCHAR(36) PRIMARY KEY,
       todo_title VARCHAR(30) NOT NULL,
       finished   BOOLEAN     NOT NULL,
       created_at TIMESTAMP   NOT NULL
   );

   -- Day16：セキュリティチュートリアルと同じ account テーブル
   -- TODO: 次の4列の account テーブルを作る
   --   username   VARCHAR(128) 主キー
   --   password   VARCHAR(124) NOT NULL（PBKDF2 のハッシュ値は {pbkdf2} を含めて104文字）
   --   first_name VARCHAR(128) NOT NULL
   --   last_name  VARCHAR(128) NOT NULL
   ```

2. 同じフォルダに `data.sql` を作ります（このファイルは完成版です）。

   ```sql
   -- 動作確認用の初期データ（セキュリティチュートリアルと同じ）
   -- ユーザー名 demo / パスワード demo
   -- パスワードは「{pbkdf2}」＋PBKDF2のハッシュ値で保存する（{pbkdf2} はハッシュの方式を表す）
   INSERT INTO account (username, password, first_name, last_name)
   VALUES ('demo', '{pbkdf2}6d9b8764c4873286f2334f50814c2aa8e396b46d85afaeb12d4120dfae7c2837943c0fdc1e0d83d307ac28f9f5a4d8df', 'Taro', 'Yamada');
   ```

3. Day12 と同じ方法で、`todo` ユーザーで `schema.sql` → `data.sql` の順に実行します。**`schema.sql` を実行すると、それまでに作った ToDo は消えます。**

```
psql -h localhost -U todo -d todo -f src/main/resources/database/schema.sql
psql -h localhost -U todo -d todo -f src/main/resources/database/data.sql
```

### 演習2: Account と Repository（難易度：基本）

#### 課題

Day13 の `Todo`・`TodoRepository` と同じ考え方で、次の3つを作ってください。

**`com.example.todo.domain.model.Account`**

```java
package com.example.todo.domain.model;

import java.io.Serializable;

/**
 * アカウント（account テーブルの1行）。セキュリティチュートリアルと同じ項目。
 */
public class Account implements Serializable {

    private static final long serialVersionUID = 1L;

    // TODO: account テーブルの4つの列に対応するフィールド（username、password、firstName、lastName。すべて String）を宣言する

    // TODO: ゲッターとセッターを作る
}
```

**`com.example.todo.domain.repository.account.AccountRepository`**

```java
package com.example.todo.domain.repository.account;

import java.util.Optional;

import com.example.todo.domain.model.Account;

/**
 * account テーブルを操作する Repository（セキュリティチュートリアルと同じ）。
 */
public interface AccountRepository {

    // TODO: ユーザー名でアカウントを1件探す findById を宣言する（見つからなければ空の Optional）
}
```

**`src/main/resources/com/example/todo/domain/repository/account/AccountRepository.xml`**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.example.todo.domain.repository.account.AccountRepository">

    <!-- TODO: account の4つの列と Account のフィールドの対応（resultMap、id は accountResultMap）を書く -->

    <!-- TODO: findById：username が一致する行を1件取り出す SELECT を書く -->
</mapper>
```

#### 確かめ方

ログインの設定に進む前に、`demo` を探す SQL が正しいかを確かめます。`src/test/java` の下にパッケージ `com.example.todo.domain.repository.account` を作り、次の確認用のテストを置きます（完成版です）。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：AccountRepositoryCheckTest.java</summary>

```java
package com.example.todo.domain.repository.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Account;

/** Day16 の途中で、AccountRepository だけを確かめるテスト。確かめたら消す。 */
@SpringJUnitConfig(ApplicationContextConfig.class)
class AccountRepositoryCheckTest {

    @Autowired
    AccountRepository accountRepository;

    @Test
    void demoを探せる_いないユーザーは空() {
        Account demo = accountRepository.findById("demo").orElseThrow();

        assertEquals("demo", demo.getUsername());
        assertEquals(104, demo.getPassword().length(), "パスワードのハッシュ値は {pbkdf2} を含めて104文字");
        assertEquals("Taro", demo.getFirstName());
        assertEquals("Yamada", demo.getLastName());
        assertFalse(accountRepository.findById("no-such-user").isPresent());
    }
}
```

</details>
</div>

`（リポジトリ）\todo` フォルダで、このテストだけを動かします。`-Dtest=クラス名` は、「そのクラスのテストだけを動かす」という指定です。使い方と結果の読み方は、[Day13](day13) の1.5節「テストの動かし方」にあります。

```
mvn test -Dtest=AccountRepositoryCheckTest
```

このクラスのテストは1つなので、1件で正しい状態です。`Tests run: 1, Failures: 0, Errors: 0` になれば、演習3に進みます。`No value present` のエラーなら、演習1の `data.sql` を実行したかを確かめます。`expected: <Taro> but was: <Yamada>` のような失敗なら、`resultMap` の列とフィールドの対応を見直します。

確かめ終わったら、**`AccountRepositoryCheckTest.java` は消します**（Day17 で、`AccountRepository` のテストを改めて作ります。残しておくと、このあとのテストの件数が、課題文より1件多くなります）。

### 演習3: アカウントを探す Service と、Spring Security に渡す部品（難易度：応用）

#### 課題

次の4つを作ってください。

**`com.example.todo.domain.service.account.AccountSharedService`（完成版）**

```java
package com.example.todo.domain.service.account;

import com.example.todo.domain.model.Account;

/**
 * アカウントを探す処理（セキュリティチュートリアルと同じ）。
 * ほかの Service からも使う共通の処理なので SharedService という名前にしている。
 */
public interface AccountSharedService {

    /** 見つからなければ ResourceNotFoundException。 */
    Account findOne(String username);
}
```

**`com.example.todo.domain.service.account.AccountSharedServiceImpl`**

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
        // TODO: accountRepository.findById で探し、見つからなければ ResourceNotFoundException を投げる
        //       （メッセージは "The given account is not found! username=" + username。
        //        ResourceNotFoundException は、文字列を1つ受け取るコンストラクタでも作れる）
        return null;
    }
}
```

**`com.example.todo.domain.service.userdetails.AccountUserDetails`**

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
        // TODO: 親クラス User のコンストラクタ（ユーザー名、パスワード、権限の一覧）を呼ぶ。
        //       権限は「ROLE_USER」1つだけ：List.of(new SimpleGrantedAuthority("ROLE_USER"))
        // TODO: account をフィールドに入れる
    }

    public Account getAccount() {
        return account;
    }
}
```

**`com.example.todo.domain.service.userdetails.AccountUserDetailsService`**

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
        // TODO: accountSharedService.findOne でアカウントを探し、AccountUserDetails にして返す
        // TODO: ResourceNotFoundException が投げられたら、UsernameNotFoundException（"user not found."）に変えて投げる
        //       （Spring Security が「ユーザーが見つからない」と分かる例外にするため。元の例外も第2引数で渡す）
        return null;
    }
}
```

#### 実装ヒント

1. `super(...)` は、コンストラクタの **最初の1行** に書きます。
2. ユーザーが見つからないときも、パスワードが違うときも、ログイン画面には同じメッセージ（`Bad credentials`）が出ます。「そのユーザー名は存在する」ことを、攻撃者に教えないためです。

### 演習4: ログインの設定とログイン画面（難易度：応用）

#### 課題

**① `SpringSecurityConfig.java`（`src/main/java/com/example/todo/config/web/`）**

`filterChain` メソッドの、`formLogin`・`logout`・`authorizeHttpRequests` の3か所を変えます。

```java
        // TODO: ログイン画面は /login/loginForm、ログイン処理は /login、失敗したときは /login/loginForm?error=true にする
        //       http.formLogin(login -> login.loginPage(…).loginProcessingUrl(…).failureUrl(…));
        http.formLogin(Customizer.withDefaults());
        // TODO: ログアウトしたら / に戻り、JSESSIONID の Cookie を消すようにする
        //       http.logout(logout -> logout.logoutSuccessUrl(…).deleteCookies(…));
        http.logout(Customizer.withDefaults());
        http.exceptionHandling(ex -> ex.accessDeniedHandler(accessDeniedHandler()));
        http.addFilterAfter(userIdMDCPutFilter(), AnonymousAuthenticationFilter.class);
        http.sessionManagement(Customizer.withDefaults());
        http.authorizeHttpRequests(authz -> authz.requestMatchers("/**").permitAll());
```

`authorizeHttpRequests` は、次のように書き換えます（完成版です）。

```java
        http.authorizeHttpRequests(authz -> authz
                // Controller が JSP を表示するときの内部的な転送（FORWARD）と、エラー画面への転送（ERROR）は許可する。
                // 許可しないと、ログイン前にログイン画面を表示しようとしてもログイン画面へのリダイレクトが繰り返される
                .dispatcherTypeMatchers(DispatcherType.FORWARD, DispatcherType.ERROR).permitAll()
                // ログイン画面は、ログインしなくても見られるようにする
                .requestMatchers("/login/**").permitAll()
                // それ以外はログインが必要
                .requestMatchers("/**").authenticated());
```

クラスの最後に、パスワードの照合方法を指定する Bean を足します（完成版です。理由は「5. `SpringSecurityConfig` の設定」）。

```java
    @Bean
    public AuthenticationProvider authenticationProvider(UserDetailsService userDetailsService,
            @Qualifier("passwordEncoder") PasswordEncoder passwordEncoder) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider(userDetailsService);
        provider.setPasswordEncoder(passwordEncoder);
        return provider;
    }
```

足した部分で使うクラスの import（`DispatcherType` は `jakarta.servlet` パッケージ）を、`Ctrl + Shift + O` で入れます。`PasswordEncoder` は `org.springframework.security.crypto.password.PasswordEncoder` を選びます。

**② `include.jsp`（`src/main/webapp/WEB-INF/views/common/`）**

2行目の `<%@ page session="false"%>` を `<%@ page session="true"%>` に変えます。

**③ `com.example.todo.app.login.LoginController`**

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

    // TODO: GET /login/loginForm で、login/loginForm.jsp を表示する loginForm メソッドを作る
}
```

**④ `src/main/webapp/WEB-INF/views/login/loginForm.jsp`**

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

        <%-- TODO: POST で ${pageContext.request.contextPath}/login に送る form:form を作り、
             ユーザー名（name="username"）とパスワード（name="password"、type="password"）の入力欄と、
             「Login」ボタンを置く。練習用なので、初期値に demo を入れておいてよい。
             送り先は Spring Security で、対応する Form がない。入力欄もボタンも、form: の付かない普通の HTML で書く --%>
    </div>
</body>
</html>
```

#### 実装ヒント

1. ログイン画面のフォームには、対応する Form クラスがありません。`modelAttribute` は書かず、`<form:form action="…" method="post">` だけにします（`<form:form>` を使うのは、CSRF トークンを自動で入れるためです）。
   - 入力欄は `<input type="text" …>`、ボタンは `<button type="submit">…</button>` のように、**`form:` の付かない普通の HTML** で書きます。Day15 で使った `<form:input>` や `<form:button>` をここで使うと、画面を開いたときに 500 エラーになり、ログに `Neither BindingResult nor plain target object for bean name 'command' available as request attribute` と出ます。理由は、6節「ログイン画面と CSRF」にあります。
2. `dispatcherTypeMatchers(…FORWARD, …ERROR)` を書き忘れると、ログインしていない状態でログイン画面を開こうとしたとき、「ログイン画面の JSP への転送」までログインが必要と判定され、ログイン画面へのリダイレクトが繰り返されます（ブラウザに「リダイレクトが多すぎます」と表示されます）。

#### 確かめ方

ログインの設定とログイン画面が、ここまでで動くことを確かめます。

**`mvn test` は、まだ実行しません。** ログインが必要になったので、Day15 の `TodoControllerTest` は失敗するのが正しい状態です。演習6で直します。war ファイルを作って Tomcat に置いている人は、ここだけ `mvn package -DskipTests`（テストをせずに war を作る）で `todo.war` を作り直し、`webapps` フォルダに置き直してください。

Tomcat を再起動して、次の2つを見てください。

1. `http://localhost:8080/todo/todo/list` を開くと、ログイン画面が表示される。**500 エラーになったら**、ログイン画面のフォームの中で、`form:` の付く入力欄やボタンを使っていないかを確かめる（実装ヒントの1）。
2. `demo` / `demo` でログインすると、ToDo 一覧が表示される。`Bad credentials` と出るときは、解答ページの「よくあるエラー」の表を見る。

- ログアウトのボタンは、演習5で作ります。それまでにログインし直したいときは、ブラウザを閉じて開き直すか、シークレットウィンドウを使います。
- 起動のログに、`WARN` で `Global AuthenticationManager configured with an AuthenticationProvider bean. UserDetailsService beans will not be used by Spring Security for automatically configuring username/password login.` と出ますが、**問題ありません**。「`AuthenticationProvider` の Bean があるので、`UserDetailsService` から自動で組み立てることはしない」という知らせです。5節「`SpringSecurityConfig` の設定」のとおり、`PasswordEncoder` を自分で指定するために、わざとそうしています。

### 演習5: アカウント情報の画面とウェルカム画面（難易度：基本）

#### 課題

**① `com.example.todo.app.account.AccountController`**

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

    // TODO: GET /account を受け付ける view メソッドを作る
    //       - 引数で、ログイン中の人の AccountUserDetails を受け取る（@AuthenticationPrincipal）
    //       - その Account を Model に入れ（名前を省略すると "account" になる）、account/view.jsp を表示する
}
```

**② `src/main/webapp/WEB-INF/views/account/view.jsp`**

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
                <%-- TODO: Model の account のユーザー名を、f:h() でエスケープして表示する --%>
            </tr>
            <tr>
                <th>First name</th>
                <%-- TODO: 名（firstName）を表示する --%>
            </tr>
            <tr>
                <th>Last name</th>
                <%-- TODO: 姓（lastName）を表示する --%>
            </tr>
        </table>
        <p><a href="${pageContext.request.contextPath}/">Home</a></p>
    </div>
</body>
</html>
```

**③ `welcome/home.jsp`（ブランクプロジェクトのものを変える）**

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
            <%-- TODO: 「Hello 名 姓!」と表示する（f:h() でエスケープ） --%>
            <p>The time on the server is ${f:h(serverTime)}.</p>
            <%-- TODO: ToDo一覧（/todo/list）とアカウント情報（/account）へのリンクを置く --%>
            <%-- TODO: POST で /logout に送る form:form と、「Logout」ボタンを置く。
                 ログイン画面と同じく、対応する Form がないので、ボタンは form: の付かない普通の HTML で書く --%>
        </div>
        <jsp:include page="../layout/footer.jsp" />
    </div>
</body>
</html>
```

### 演習6: テスト（難易度：応用）

#### 課題

**① `TodoControllerTest` を、ログインした状態で動くように変える**

ログインが必要になったので、Day15 の `TodoControllerTest` は、そのままでは全部ログイン画面へのリダイレクトになって失敗します。各リクエストに「demo でログインしている」という情報を付けます。

```java
    // 次の2つのフィールドとメソッドを足す（import も足す）
    @Autowired
    AccountSharedService accountSharedService;

    /** demo ユーザーでログインしている状態にする。 */
    RequestPostProcessor demo() {
        return user(new AccountUserDetails(accountSharedService.findOne("demo")));
    }
```

そのうえで、すべての `mockMvc.perform(post(…))`・`mockMvc.perform(get(…))` に `.with(demo())` を付けます。例：

```java
mockMvc.perform(post("/todo/create").with(demo()).with(csrf()).param("todoTitle", "牛乳を買う"))
```

使う import：`static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user`、`org.springframework.test.web.servlet.request.RequestPostProcessor`、`com.example.todo.domain.service.account.AccountSharedService`、`com.example.todo.domain.service.userdetails.AccountUserDetails`

**② `com.example.todo.app.login.LoginTest`**

`// TODO:` の2つを完成させます（雛形のままだと `fail` でわざと失敗します）。

```java
package com.example.todo.app.login;

import static org.junit.jupiter.api.Assertions.fail;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.logout;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.forwardedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;

import com.example.todo.app.WebTestSupport;

/**
 * ログイン・ログアウトのテスト。
 */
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
        // formLogin("/login")：ログイン画面のフォームから送るのと同じリクエスト（CSRF トークン付き）を作る
        mockMvc.perform(formLogin("/login").user("demo").password("demo"))
                .andExpect(redirectedUrl("/"));
    }

    @Test
    void パスワードが違うとログインできない() throws Exception {
        // TODO: demo ユーザーで間違ったパスワードを送ると、/login/loginForm?error=true にリダイレクトすることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void ログアウトするとトップに戻る() throws Exception {
        // TODO: logout("/logout") を送ると、/ にリダイレクトすることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
}
```

**③ `com.example.todo.app.account.AccountControllerTest`（完成版）**

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：AccountControllerTest.java</summary>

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

</details>
</div>

#### 動かし方

`（リポジトリ）\todo` フォルダで `mvn test` を実行し、`Tests run: 25, Failures: 0, Errors: 0` になれば成功です（Repository 6・Service 6・Todo の Controller 7・ログイン 5・アカウント情報 1）。**演習1の `data.sql` を実行していないと、`demo` が見つからずに失敗します。** 26件になったときは、演習2の確認用の `AccountRepositoryCheckTest` が残っているので、消してください。

> **テストが25件とも成功しても、画面が壊れていることがあります。** MockMvc のテストは、「どの JSP を表示するか」までを確かめるもので、JSP の中身は動かしません。例えば、ログイン画面やウェルカム画面で `<form:button>` を使って 500 エラーになる状態でも、テストは全部成功します。JSP を変えたら、次の演習7のように、必ずブラウザで開いて確かめてください。

### 演習7: ブラウザで動かす（難易度：基本）

#### 課題

Tomcat を再起動して、次を確かめてください。war ファイルを Tomcat に置いている人は、演習5・6で変えた内容が入るように、再起動の前に `mvn package` で `todo.war` を作り直し、`webapps` フォルダに置き直します。

1. `http://localhost:8080/todo/todo/list` を開くと、ログイン画面に移動する（一覧が表示されたら、演習4でログインした状態が残っています。ウェルカム画面の「Logout」を押してから、開き直してください）。
2. `demo` / `demo` でログインすると、最初に開こうとした ToDo 一覧の画面に移る。
3. ログインに失敗したときの表示を確かめる。先に一度ログアウトして（ウェルカム画面 `http://localhost:8080/todo/` の「Logout」）、ログイン画面で次の2つを試す。
   - `demo` と、違うパスワード：ログイン画面に戻り、`Bad credentials` と出る。
   - 存在しないユーザー名（`no-such-user` など）：**同じ `Bad credentials`** が出る。`The given account is not found! …` のように、別のメッセージが出たら、`AccountUserDetailsService` で、`ResourceNotFoundException` を `UsernameNotFoundException` に変えて投げているかを見直す。
4. `demo` / `demo` でログインし直し、ウェルカム画面に `Hello Taro Yamada!` と表示され、アカウント情報の画面に氏名が表示される。
5. 「Logout」を押すとログアウトし、もう一度 ToDo 一覧を開くとログイン画面に移動する。
6. 開発者ツールの「アプリケーション」（Application）→「Cookie」で、`JSESSIONID` の値を、**ログインの前と後** で比べる。値は変わりましたか。それはなぜですか（「2. ログインの流れ」の③(c)）。
7. ログインしたまま、`JSESSIONID` の行をもう一度見る。値は長い文字列で、`demo` や `Taro` は入っていません。ログイン中の人の情報は、サーバの中にあるからです（4.2節「ログイン中の人の情報は、どこにあるのか」）。
8. その Cookie を消すと、どうなるかを確かめる。
   1. アカウント情報の画面（`http://localhost:8080/todo/account`）を開く。
   2. 開発者ツールの Cookie の一覧で、`JSESSIONID` の行を右クリックして「削除」を選ぶ。
   3. 画面を開き直す（F5。Mac は `Command + R`）。**ログアウトしていないのに、ログイン画面に移ります。**
   4. Cookie の一覧をもう一度見る。別の値の `JSESSIONID` ができています。なぜログイン画面に移ったのか、この新しい `JSESSIONID` は何なのかを、「セッション」という言葉を使って、1〜2行でメモに書く。

---

## 解説と補足

### 今日作った・変えたファイル

```
src/main/resources/database/schema.sql（account を追加）、data.sql
src/main/java/com/example/todo/domain/model/Account.java
src/main/java/com/example/todo/domain/repository/account/AccountRepository.java
src/main/resources/com/example/todo/domain/repository/account/AccountRepository.xml
src/main/java/com/example/todo/domain/service/account/AccountSharedService.java、AccountSharedServiceImpl.java
src/main/java/com/example/todo/domain/service/userdetails/AccountUserDetails.java、AccountUserDetailsService.java
src/main/java/com/example/todo/config/web/SpringSecurityConfig.java（変更）
src/main/java/com/example/todo/app/login/LoginController.java
src/main/java/com/example/todo/app/account/AccountController.java
src/main/webapp/WEB-INF/views/common/include.jsp（変更）
src/main/webapp/WEB-INF/views/login/loginForm.jsp
src/main/webapp/WEB-INF/views/account/view.jsp
src/main/webapp/WEB-INF/views/welcome/home.jsp（変更）
src/test/java/com/example/todo/app/login/LoginTest.java、app/account/AccountControllerTest.java
src/test/java/com/example/todo/app/todo/TodoControllerTest.java（変更）
```

### 1周目の完成

これで、公式の Todoアプリ チュートリアルとセキュリティチュートリアルの範囲が完成しました。

ただし、今のアプリには、まだ業務で使うには足りないところがあります。

- **誰が作った ToDo も、全員に見えてしまう**（ToDo に持ち主の情報がない）
- ToDo のタイトルを直せない
- ToDo が増えると、一覧が長くなる
- メッセージが英語で、Service の中に直接書かれている

2周目（Day17〜19）では、これらを1つずつ足していきます。機能を1つ足すたびに、テーブル・Repository・Service・Controller・画面のうち **必要な層** を直すことになります。1周目で作った各層の役割を思い出しながら進めてください。
