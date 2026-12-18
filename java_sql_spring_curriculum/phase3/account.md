---
layout: default
title: "発展A：アカウント登録とパスワードのハッシュ化"
---
# 発展A：アカウント登録とパスワードのハッシュ化

Day19 の完成形（43件成功）から独立して進めます。開始前に変更をコミットし、Day19 の最終コミット（Day20 でアプリやテストを直した人は、Day20 の最終コミット）を起点に `git switch -c extra-account 起点のコミットID` で新しいブランチを作ります。`起点のコミットID` は `git log --oneline` で調べた値に置き換えます。ブランチを切り替えてもデータベースは切り替わりません。両方試す場合は、先に発展A、次に列を増やす発展Bの順がおすすめです。

切り替えたら、`todo` フォルダで `mvn clean test` を実行します。別のブランチでコンパイルしたクラスを消してから、43件が成功することを確かめます（Day20 でテストを足した人は、その分だけ多くなります）。

## 学習の目的

これまでは、初期データや SQL で利用者を用意しました。今度はログイン画面から利用者自身が登録できるようにします（F09）。Day19 の日付と違い、ここでは2項目が等しいかを調べます。

アカウント登録では、次の3つを学びます。

| 学ぶこと | 内容 |
|---|---|
| パスワードのハッシュ化（B07） | パスワードはそのまま保存せず、元に戻せない形（ハッシュ値）にして保存する |
| 相関チェック | 「パスワードと確認用パスワードが同じ」のような、**2つ以上の項目を比べる** 入力チェック |
| 重複のチェック（B06） | ユーザー名は、すでに使われていたら登録できない。同時に登録された場合も、データベースの主キー制約で防ぐ |

**この課題の業務ルール**

| No | ルール | 違反したとき |
|---|---|---|
| B06 | ユーザー名は重複できない | 登録できない（業務エラー） |
| B07 | パスワードはハッシュ化して保存する（ブランクプロジェクトの初期設定の PBKDF2）。平文では保存しない | ― |

**前提**

- Day19 の演習が終わっていること
- Day16（Spring Security、`PasswordEncoder`、`permitAll`）、Day15（入力チェック、Form）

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

`Validator` には、2つのメソッドを書きます。

| メソッド | 書くこと |
|---|---|
| `supports(Class<?> clazz)` | どの Form をチェックするか |
| `validate(Object target, Errors errors)` | チェックの中身。`target` が Form、`errors` がエラーの入れ物 |

**書き方の例**：Day19 の「1.2 動的 SQL」で見た、社員を給与の範囲で探す画面を考えます。下限と上限を両方入力したときは、下限が上限以下かどうかを確かめます。

```java
@Component
public class SalarySearchFormValidator implements Validator {

    @Override
    public boolean supports(Class<?> clazz) {
        return SalarySearchForm.class.isAssignableFrom(clazz);
    }

    @Override
    public void validate(Object target, Errors errors) {
        SalarySearchForm form = (SalarySearchForm) target;
        // どちらかが空なら、比べない
        if (form.getMinSalary() == null || form.getMaxSalary() == null) {
            return;
        }
        if (form.getMinSalary() > form.getMaxSalary()) {
            errors.rejectValue("maxSalary", "e.td.employee.8001");
        }
    }
}
```

- `errors.rejectValue(項目名, メッセージコード)` で、その項目のエラーにします。画面では `<form:errors path="maxSalary" />` に表示されます。
- **単項目チェックでエラーになっている項目は、相関チェックをしない** ようにします。たとえばパスワードが空のときに「一致しません」まで表示されると、利用者はどちらを直せばよいか迷います。また、値が `null` のまま比べると、`NullPointerException` になることがあります。
- ある項目が、すでに単項目チェックでエラーになっているかは、`errors.hasFieldErrors(項目名)` で分かります。

### 2.3 Controller に Validator を登録する

Controller に `@InitBinder` を付けたメソッドを作り、Validator を足します。

**書き方の例**：社員を探す画面で、給与の範囲と、入社日の範囲の2つを確かめます。

```java
    @InitBinder("employeeSearchForm")
    public void initSearchBinder(WebDataBinder binder) {
        binder.addValidators(salaryRangeValidator, hireDateRangeValidator);
    }
```

- `@InitBinder` のかっこの中は、Model に入る Form の名前（クラス名の先頭を小文字にしたもの）です。名前を書かないと、この Controller のすべての Form にも Validator が使われ、`supports` で対象外の Form にも呼ばれてエラーになることがあります。
- `addValidators` には、Controller がコンストラクタで受け取った Validator を渡します。1つだけでも構いません。
- こうしておくと、Controller の引数で `@Validated` を付けた Form の入力チェックで、Bean Validation（単項目チェック）のあとに、Validator（相関チェック）も実行されます。結果はどちらも `BindingResult` に入ります。

## 3. 重複のチェック（B06）

Service で、登録する前にユーザー名が使われていないかを `findById` で確かめ、使われていれば業務エラー（`e.td.account.8001`）にします。

ただし、これだけでは十分ではありません。2人がほぼ同時に同じユーザー名で登録すると、どちらの `findById` も「まだない」と判断し、両方が `INSERT` に進みます（Day17 の B01 と同じ問題です）。

このときは、`account` テーブルの **主キー制約** が、あとの `INSERT` をエラーにします。MyBatis と Spring は、このエラーを `DuplicateKeyException` という例外にして投げるので、Service でこれを受け取り、同じ業務エラーにします。

**書き方の例**：データベースの制約のエラーを、業務エラーに変える形です。Day6 の6節「データベース設計の基本」の `departments`（部門）を削除します。その部門の社員（`employees`）がまだいると、**外部キー制約** のエラーになり、`DataIntegrityViolationException` が投げられます。

```java
        try {
            departmentRepository.delete(departmentId);
        } catch (DataIntegrityViolationException e) {
            // まだ社員がいる部門は、削除できない（外部キー制約で検出）
            throw new BusinessException(ResultMessages.error().add("e.td.department.8001", departmentId), e);
        }
```

`BusinessException` の2つ目の引数に、元の例外 `e` を渡しておくと、ログで本当の原因を調べられます。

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

> **自分で書くのは `TODO` の部分です。** この課題の狙いは、アカウントを登録する処理（B06・B07）、相関チェック、登録の流れと、それを確かめるテストです。それ以外の部分は、完成したコードを渡します。貼り付ける前に、「どこがこの課題の変更で、何のためか」を読んでください。
>
> **演習ごとに `mvn test` で確かめます。** Controller は、演習3で入力チェックまで、演習4で登録の処理まで、と2回に分けて書きます。

### 演習1: メッセージを足す（難易度：基本）

#### 課題

`application-messages.properties` に、アカウント登録のメッセージを足します。文言は、統一仕様の「5.6 メッセージ」と同じです。

**① ToDo のメッセージの下**：登録できたときと、業務エラー（B06）、相関チェックのメッセージです。

```properties
i.td.account.0001 = アカウントを登録しました。ログインしてください。
e.td.account.8001 = このユーザー名はすでに使われています。
e.td.account.8002 = パスワードと確認用パスワードが一致しません。
```

**② `Size.todoForm.todoDescription` の下**：アカウント登録の Form だけで使う、入力チェックの文言です。

```properties
Size.accountCreateForm.username = {0}は{2}文字以上{1}文字以内で入力してください。
Size.accountCreateForm.password = {0}は{2}文字以上{1}文字以内で入力してください。
Size.accountCreateForm.firstName = {0}は{1}文字以内で入力してください。
Size.accountCreateForm.lastName = {0}は{1}文字以内で入力してください。
Pattern.accountCreateForm.username = {0}は半角英数字と「_」だけで入力してください。
```

**③ ファイルの最後**：②の文言の `{0}` に入る、項目名です。

```properties
username = ユーザー名
password = パスワード
confirmPassword = 確認用パスワード
firstName = 名
lastName = 姓
```

> `@Pattern` のメッセージは、正規表現をそのまま見せても利用者には分からないので、何を入力すればよいかを日本語で書きます。

### 演習2: Service（難易度：応用）

#### 課題

`com.example.todo.domain.service.account` パッケージに、次の2つを作ります。

**① `AccountService.java`**

平文のパスワードは、`Account` に入れずに、別の引数（`rawPassword`）で受け取ります。`Account` の `password` には、ハッシュ値だけを入れるためです。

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

**② `AccountServiceImpl.java`**：`create` の `TODO` を埋めます。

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
        // TODO: B06：ユーザー名が、すでに使われていれば登録しない
        // TODO: B07：パスワードを、平文のまま保存しないようにする
        // TODO: アカウントを登録する。同時に同じユーザー名で登録された場合も、B06 と同じ業務エラーにする（「3. 重複のチェック（B06）」）
        return account;
    }
}
```

**③ テスト：`AccountServiceImplTest.java`**（`src/test/java` の同じパッケージに作る）：3つのテストの `TODO` を埋めます。`fail` は、書き終えたら消します。

```java
package com.example.todo.domain.service.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.fail;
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
        // TODO: まだ使われていないユーザー名で登録すると、ハッシュ化した値が保存されることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void ユーザー名が使われていたら登録できない_B06() {
        // TODO: すでに使われているユーザー名で登録すると、業務エラー（e.td.account.8001）になり、登録されないことを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 同時に同じユーザー名が登録されたら登録できない_B06() {
        // TODO: 先の確認では見つからなかったのに、登録するときに主キー制約のエラーになった場面を作り、
        //       B06 と同じ業務エラーになることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
}
```

3つ目のテストでは、2人を本当に同時に動かす必要はありません。「3. 重複のチェック（B06）」で説明した場面が、Service からどう見えるかを、モックで作ります。

**書き方の例**：`create` のように **戻り値のないメソッド** に例外を投げさせるときは、`when(…).thenReturn(…)` ではなく、`doThrow(投げる例外).when(モック).メソッド(引数)` の形で書きます。次の例は、「3. 重複のチェック（B06）」の例の `departmentRepository` をモックにして、部門の削除を失敗させています。

```java
doThrow(new DataIntegrityViolationException("社員がいる")).when(departmentRepository).delete(1);
```

`when(…)` のかっこに入れるのは **モックだけ** で、`.delete(1)` はその外に書きます。

> `PasswordEncoder` もモックにします。本物のハッシュ化は時間がかかり、毎回ちがう値になるので、テストでは「`encode` が返した値が、そのまま保存される」ことを確かめれば十分です。本物の `PasswordEncoder` で正しくログインできることは、演習4の Controller のテストで確かめます。

#### 動かし方

`（リポジトリ）\todo` フォルダで次を実行します。`AccountServiceImplTest` だけを動かすので、件数は、このクラスの3件です。`Tests run: 3, Failures: 0, Errors: 0` になれば成功です。PostgreSQL は使いません。

```
mvn test -Dtest=AccountServiceImplTest
```

続けて `mvn test` を実行すると、全部で `Tests run: 46, Failures: 0, Errors: 0` になります（Day19 の終わりの43件に、演習2の3件が加わります）。

> **「同時に同じユーザー名が登録されたら登録できない_B06」だけが失敗するとき**：`DuplicateKeyException` が投げられたと出ていれば、`AccountServiceImpl` の `create` で、登録するときの例外を業務エラーに変えていません。「3. 重複のチェック（B06）」を見直してください。

### 演習3: 入力チェック（難易度：応用）

#### 課題

登録画面を開いて、入力チェックをするところまでを作ります。登録の処理は、演習4で足します。

**① `AccountCreateForm.java`（新しく作る。`com.example.todo.app.account` パッケージ）**

統一仕様の「5.5 パッケージとクラス」の `AccountCreateForm` の表のとおりに、`TODO` の4つの項目に入力チェックを付けます。`username` は、見本として付けてあります。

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
    // TODO: password の入力チェックを付ける
    private String password;

    // TODO: confirmPassword の入力チェックを付ける
    private String confirmPassword;

    // TODO: firstName の入力チェックを付ける
    private String firstName;

    // TODO: lastName の入力チェックを付ける
    private String lastName;

    // （ここに、下のゲッターとセッターを貼り付ける）
}
```

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：AccountCreateForm.java のゲッターとセッター</summary>

```java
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
```

</details>
</div>

> 入力チェックは、ハッシュ化する **前の** 平文のパスワードに対して行います。`Account` の `password`（ハッシュ値が入る）とは、意味がちがう値です。

**② `AccountCreateFormValidator.java`（新しく作る。同じパッケージ）**

相関チェックの `TODO` を埋めます。メッセージコードは `e.td.account.8002` です。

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
        // TODO: パスワードと確認用パスワードが違うときに、confirmPassword のエラーにする。
        //       どちらかが単項目チェックでエラーになっていれば、何もしない
    }
}
```

**③ `AccountController.java`**：ファイルの中身を、次に置き換えます。1周目の `view` は、そのまま残っています。**`TODO（演習3）` の2か所を埋めます。** `TODO（演習4）` は、まだ書きません。

| この課題の変更 | 何のためか |
|---|---|
| コンストラクタで `AccountService` と `AccountCreateFormValidator` を受け取る | 登録の処理と、相関チェックに使う |
| `createForm` の引数の `AccountCreateForm` | 空の Form を Model に入れる。画面の `<form:form modelAttribute="accountCreateForm">` が、この Form を使う |
| `create` の引数の `@Validated` と `BindingResult` | 入力チェックを行い、結果を受け取る |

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

    // TODO（演習3）: accountCreateForm の入力チェックに、相関チェックの Validator を加える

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
        // TODO（演習3）: 入力エラーがあれば、登録画面をもう一度表示する

        // TODO（演習4）: Form の値で、アカウントを登録する。業務エラー（B06）なら、メッセージを出して登録画面を表示する
        // TODO（演習4）: 登録できたら、成功のメッセージ（i.td.account.0001）を、リダイレクト先の画面で表示できるように渡す
        return "redirect:/login/loginForm";
    }
}
```

**④ `SpringSecurityConfig.java`**：登録画面は、まだログインしていない人が使います。`authorizeHttpRequests` に、設定を1つ足します。

```java
                // ログイン画面は、ログインしなくても見られるようにする
                .requestMatchers("/login/**").permitAll()
                // TODO: アカウント登録の2つの URL（「4. 画面の流れ」）も、ログインしなくても使えるようにする

                // それ以外はログインが必要
                .requestMatchers("/**").authenticated());
```

> 最後の行 `.requestMatchers("/**").authenticated()` より **前** に書いてください。設定は上から順に見て、最初に当てはまったものが使われます。後ろに足すと、先に `/**`（すべての URL）に当てはまり、ログイン画面へリダイレクトされてしまいます。

**⑤ テスト：`AccountControllerTest.java`**

1周目の「ログイン中のアカウント情報を表示できる」の下に、次を足します。3つ目のテストの `TODO` を埋めてください。最後の `create` は、登録画面から送るのと同じリクエストを作るメソッドで、演習4のテストでも使います。

```java
    @Test
    void 登録画面はログインしなくても表示できる() throws Exception {
        mockMvc.perform(get("/account/createForm"))
                .andExpect(status().isOk())
                .andExpect(view().name("account/createForm"));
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
        // TODO: 下限より1文字短いパスワードと、上限より1文字長いパスワードが、どちらも password の入力エラーになることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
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

足す import は、次のとおりです。すでに書いてあるものは、足さなくて構いません。`fail` は、書き終えたら消します。

```java
import static org.junit.jupiter.api.Assertions.fail;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;
```

#### 動かし方

PostgreSQL が動いていることを確かめて、`（リポジトリ）\todo` フォルダで次を実行します。`AccountControllerTest` だけを動かすので、件数は、このクラスの4件です。`Tests run: 4, Failures: 0, Errors: 0` になれば成功です。

```
mvn test -Dtest=AccountControllerTest
```

続けて `mvn test` を実行すると、全部で `Tests run: 49, Failures: 0, Errors: 0` になります。

- 「登録画面はログインしなくても表示できる」が失敗したら、④の設定の場所と URL を見直します。
- 「確認用パスワードが違うとエラーになる」が失敗したら、②の Validator と、③の `TODO（演習3）` の2か所を見直します。

> 登録画面の JSP は、まだ作っていません。このテストは JSP を表示しないので、成功します。ブラウザで開くのは、演習4のあとです。

### 演習4: 登録の流れと画面（難易度：応用）

#### 課題

**① `AccountController.java`**：`create` の `TODO（演習4）` の2か所を埋めます。流れは「4. 画面の流れ」のとおりで、Day18 で作った ToDo の更新と同じ形です。Form のパスワードは `Account` に入れず、`AccountService` の `create` に別の引数で渡します。

**② `account/createForm.jsp`（新しく作る）**：次のコードを貼り付けて、`TODO` の2か所に、パスワードの入力欄を置きます。ほかの部分は、Day18 の更新画面と同じ形です。

- パスワードの入力欄には、`<form:input>` ではなく `<form:password>` を使います。書き方は `<form:input>` と同じで、`path` に項目名を書きます。入力した文字が画面に見えません。
- `<form:password>` は、エラーで画面に戻ったときに、入力したパスワードを表示しません。ページの HTML にパスワードが残らないようにするためです。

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
                        <%-- TODO: password の入力欄を置く --%>
                        <div class="note">8〜128文字</div>
                        <form:errors path="password" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="confirmPassword">確認用パスワード</form:label></th>
                    <td>
                        <%-- TODO: confirmPassword の入力欄を置く --%>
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

**③ `login/loginForm.jsp`**：次の2か所に足します。

ログインのフォーム（`<form:form action="…/login" method="post">`）のすぐ上に足します。登録が終わってログイン画面へ移ったときに、「アカウントを登録しました。…」を表示するためです。ログインに失敗したときのメッセージとは、別のものです。

```jsp
        <%-- アカウント登録後のメッセージ（リダイレクト前に設定したもの）を表示する（発展A） --%>
        <t:messagesPanel />
```

ログインのフォーム（`</form:form>`）のすぐ下に足します。登録画面への入口です。

```jsp
        <p><a href="${pageContext.request.contextPath}/account/createForm">アカウントを登録する</a></p>
```

**④ テスト：`AccountControllerTest.java`**：次の3つを、`create` メソッドの上に足します。2つ目のテストの `TODO` を埋めてください。

```java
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
        // TODO: 日本語10文字のパスワードと、上限と同じ長さのパスワードで、それぞれ登録してログインできることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 使われているユーザー名は登録できない_B06() throws Exception {
        mockMvc.perform(create("demo", "password123", "password123"))
                .andExpect(view().name("account/createForm"))
                .andExpect(model().attributeExists("resultMessages"));
    }
```

`formLogin` は、ログイン画面からユーザー名とパスワードを送るのと同じリクエストを作ります。足す import は、次のとおりです。`fail` は、書き終えたら消します。

```java
import static org.junit.jupiter.api.Assertions.fail;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
```

テストは `@Transactional` でロールバックされるので、登録したアカウントはデータベースに残りません。

#### 動かし方

`（リポジトリ）\todo` フォルダで `mvn test` を実行し、`Tests run: 52, Failures: 0, Errors: 0` になれば成功です（`AccountRepositoryTest` 3・`TodoRepositoryTest` 7・`AccountServiceImplTest` 3・`TodoServiceImplTest` 13・`AccountControllerTest` 7・`TodoControllerTest` 12・同時実行テスト2件・`LoginTest` 5）。

> **Day19 の終わりが43件でなかった人**：演習2〜4の件数も、同じ数だけ違います。多くても、失敗がなければ、そのまま進めて構いません。

### 演習5: ブラウザで動かす（難易度：基本）

#### 課題

ブラウザで確認する前に、変更を反映します。Eclipse の人は Tomcat を再起動します。war ファイルの人は Tomcat を止め、`todo` フォルダで `mvn package` を実行し、`webapps` の `todo.war` を `target/todo.war` で置き換えてから起動します。

1. ログアウトした状態で、ログイン画面の「アカウントを登録する」から登録画面を開けることを確かめる。
2. 次の入力で、それぞれのメッセージが出ることを確かめる。2つ目からは、書いていない項目には正しい値を入れておく（空のままだと、その項目のメッセージも出る）。
   - 何も入力しない（ユーザー名とパスワードの欄には、「入力してください」と「〇文字以上…」の2つのメッセージが並びます。空の値は、必須のチェックにも文字数のチェックにも合わないためで、正しい動きです。並ぶ順番は、変わることがあります）
   - ユーザー名に「ab」（短い）、「taro!」（使えない文字）
   - パスワードに7文字
   - パスワードに7文字、確認用パスワードに **それとは違う値** を入れる（ほかの項目が正しければ、出るメッセージは、パスワードの文字数の **1つだけ** です。「一致しません」も出たら、`AccountCreateFormValidator` で、単項目チェックのエラーを先に確かめていません）
   - パスワードを8文字以上にして、確認用パスワードを違う値にする
   - ユーザー名に「demo」（使われている）
3. エラーで画面に戻ったとき、パスワードの欄が空になっていることを確かめる。`<form:input>` で書いていても `mvn test` は成功するので、ここで必ず確かめる。
4. ユーザー名に `manual_a` を使って正しく入力して登録し、ログイン画面に「アカウントを登録しました。ログインしてください。」と表示されることを確かめる。そのユーザーでログインし、ToDo が1件もないこと（`demo` の ToDo が見えないこと）を確かめる。
5. Home（`http://localhost:8080/todo/`）を開き、`Hello 名 姓!` の順に、登録した氏名が表示されることを確かめる。姓と名が逆なら、`AccountController` の `create` で、Form から `Account` に入れるところを見直す。
6. ログアウトしてから、`http://localhost:8080/todo/account` を開き、ログイン画面に移ることを確かめる。`System Error!` の画面になったら、`SpringSecurityConfig` で、ログインしなくても使える URL を広げすぎている。登録画面の2つの URL だけを許可する。
7. A5:SQL Mk-2 で `SELECT username, password FROM account;` を実行し、登録したユーザーのパスワードが `{pbkdf2}…` の形で保存されていて、入力したパスワードがどこにも見えないことを確かめる。同じパスワードで `manual_b` を登録し、ハッシュ値が違うことも確かめる。

> 再度試す場合は `manual_a2`、`manual_b2` のように未使用の名前を使います。テストで使う `new_user` は登録しないでください。
>
> 手順2の「文字数のメッセージが1つだけ」と、手順5・6は、間違えていても `mvn test` は全部成功します。ブラウザで確かめてください。

### 演習6: 考えてみよう（難易度：発展）

#### 課題

次の問いに、それぞれ3〜5行で答えてください。

1. パスワードを `encode` せずにそのまま保存すると、ログインはどうなりますか。（ヒント：`DelegatingPasswordEncoder` は、ハッシュ値の先頭の `{pbkdf2}` を見て方式を決めます）
2. 「このユーザー名はすでに使われています」というメッセージには、どんな危険がありますか。それでも多くのサービスがこのメッセージを出すのはなぜですか。
3. 相関チェックを、Controller ではなく Service（`AccountServiceImpl`）で書くと、どんな違いがありますか。

---

## 解説と補足

### この課題で変えたところ（層ごと）

| 層 | ファイル | 変更 |
|---|---|---|
| Service | `AccountService`、`AccountServiceImpl` | 重複のチェック（B06）、ハッシュ化（B07） |
| アプリケーション層 | `AccountCreateForm`、`AccountCreateFormValidator`、`AccountController` | 単項目チェック、相関チェック、登録の流れ |
| 設定 | `SpringSecurityConfig` | 登録画面を `permitAll()` |
| 画面 | `account/createForm.jsp`、`login/loginForm.jsp` | 登録画面、登録後のメッセージとリンク |
| メッセージ | `application-messages.properties` | アカウントのメッセージ、入力チェックのメッセージ |

Repository（`AccountRepository.create`）は Day17 で作ってあるので、この課題では変えません。


[解答例で照合する](answers/account)
