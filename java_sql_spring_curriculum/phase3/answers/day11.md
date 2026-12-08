---
layout: default
title: "Day 11: Webアプリの仕組みとSpringの基本（DI・AOP） - 解答例"
---
# Day 11: Webアプリの仕組みとSpringの基本（DI・AOP） - 解答例

演習2・3のコードは、完成版のプロジェクト [`reference-app/day11-spring-basics`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/day11-spring-basics) から取っています。GitHub Actions で、ビルドとテストが通ることを毎回確かめています。

## 演習1: HTTPのやり取りを見る

### 手順Aの結果の例

| 確認すること | 結果 |
|---|---|
| リクエストのメソッド | `GET`（アドレス欄に入れたURLを開く・再読み込みするのは、ページをもらうだけなので GET） |
| ステータスコード | `200`（「キャッシュを無効化」にチェックを入れたので、サーバから中身をもらい直している） |
| `Content-Type` | `text/html; charset=utf-8`（HTMLで、文字コードはUTF-8） |
| 読み込まれたほかのファイル | CSS（見た目の指定）、画像（アイコンなど）、JavaScript など。ページのHTMLを読んだブラウザが、そこに書かれているファイルを **別のリクエストで** もらいに行っている |

存在しないページを開くと、ステータスコードは `404` になります。画面には「ページがない」という内容が表示されますが、これもサーバが返した「404のレスポンスのボディ」です。

### 手順Bの見方

`curl -i` の出力は、次の3つに分かれています。

```
HTTP/2 200                          ← ステータス行（HTTPのバージョンとステータスコード）
content-type: text/html; charset=utf-8
last-modified: ...                  ← ここまでがヘッダ（名前: 値）
...
                                    ← 空行（ここでヘッダが終わる）
<!DOCTYPE html>                     ← ここからボディ（ブラウザが画面に表示する中身）
...
```

ブラウザは、このボディのHTMLを読んで画面を作っています。curl は画面を作らないので、HTMLの文字がそのまま表示されます。

> `HTTP/2` と表示されることがあります。HTTPの新しい版で、通信の効率が上がっていますが、メソッド・ステータスコード・ヘッダ・ボディという考え方は同じです。

### 考えてみよう

- **304について**：`304 Not Modified` は「前に送ったものから変わっていないので、手元に保存してあるものを使ってください」という意味です。ブラウザは一度もらったCSSや画像を保存しておき（**キャッシュ**）、再読み込みのときに「これを持っているが、変わったか」とサーバに確かめます。変わっていなければ、中身を送り直さずに済みます。
  - `304` のレスポンスには本文（ボディ）が付かないので、`Content-Type` も省略されることがあります。手順Aで「キャッシュを無効化」にチェックを入れたのは、本文と `Content-Type` が付いた `200` を確実に見るためです。
  - チェックを外して再読み込みしたときの表示は、ファイルごとに次のどれかになります。`304` が出なくてもかまいません。
    - `304`：サーバに「変わったか」を確かめ、変わっていなかったので、保存してあった中身を使った
    - `200` で、「サイズ」の列にバイト数が出る：サーバから中身をもらった（保存してあった情報が使えなかったときなど）
    - `200` で、「サイズ」の列に「(メモリ キャッシュ)」などと出る：サーバに確かめずに、保存してあった中身をそのまま使った（通信していない）。ステータスが `200` でも、サーバからもらい直したとは限らないので、「サイズ」の列で見分けます
- **Set-Cookieについて**：この教材のページは、誰が見ても同じ内容で、ログインもありません。サーバが利用者を見分ける必要がないので、Cookieを使う理由がなく、`Set-Cookie` も送られていません。Day16でログインを作ると、`Set-Cookie: JSESSIONID=…` が返ってくるようになります。

## 演習2: DIコンテナで部品を組み立てる

### TaskRepository.java（問題ページと同じ）

```java
package com.example.basics.task;

import java.util.List;

/**
 * タスクを取り出す部品の「約束（インタフェース）」。
 * TaskService はこのインタフェースだけを知っていて、実際にどのクラスが使われるかは知らない。
 */
public interface TaskRepository {

    /** 未完了のタスクのタイトルを返す。 */
    List<String> findUnfinishedTitles();
}
```

### InMemoryTaskRepository.java

```java
package com.example.basics.task;

import java.util.List;

import org.springframework.stereotype.Repository;

/**
 * TaskRepository の実装。練習なので、データベースではなくプログラムの中にデータを持つ。
 * @Repository を付けると、DIコンテナがこのクラスのオブジェクト（Bean）を作って管理する。
 */
@Repository
public class InMemoryTaskRepository implements TaskRepository {

    @Override
    public List<String> findUnfinishedTitles() {
        return List.of("牛乳を買う", "報告書を書く", "部屋を掃除する");
    }
}
```

### TaskService.java

```java
package com.example.basics.task;

import java.util.List;

import org.springframework.stereotype.Service;

/**
 * タスクの業務処理。
 * 使う部品（TaskRepository）を自分で new せず、コンストラクタで受け取る（コンストラクタインジェクション）。
 */
@Service
public class TaskService {

    private final TaskRepository taskRepository;

    // コンストラクタが1つだけなら、DIコンテナは引数に合う Bean を自動で渡す（@Autowired を書かなくてよい）
    public TaskService(TaskRepository taskRepository) {
        this.taskRepository = taskRepository;
    }

    /** 未完了のタスクの件数を文章で返す。 */
    public String summary() {
        List<String> titles = taskRepository.findUnfinishedTitles();
        return "未完了のタスクは " + titles.size() + " 件です";
    }
}
```

### AppConfig.java

演習3の `@EnableAspectJAutoProxy` まで入った完成形です。演習2の時点では、`@Configuration` と `@ComponentScan` の2つがあれば動きます。

```java
package com.example.basics;

import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.EnableAspectJAutoProxy;

/**
 * DIコンテナの設定。
 * @ComponentScan：このクラスのパッケージ（com.example.basics）とその下から、
 *                 @Component・@Service・@Repository などが付いたクラスを探して Bean にする。
 * @EnableAspectJAutoProxy：@Aspect が付いた Bean を使えるようにする。
 */
@Configuration
@ComponentScan
@EnableAspectJAutoProxy
public class AppConfig {
}
```

### Main.java

演習3で足す「実際のクラス」の表示まで入った完成形です。

```java
package com.example.basics;

import org.springframework.context.annotation.AnnotationConfigApplicationContext;

import com.example.basics.task.TaskService;

/**
 * DIコンテナを起動して、TaskService を取り出して使う。
 */
public class Main {

    public static void main(String[] args) {
        // try-with-resources：最後に DIコンテナを閉じる（Day4 で学んだ書き方）
        try (AnnotationConfigApplicationContext context = new AnnotationConfigApplicationContext(AppConfig.class)) {
            TaskService taskService = context.getBean(TaskService.class);
            System.out.println(taskService.summary());
            // 実際に使われているクラスを表示する（AOP のための「代理のクラス」になっている）
            System.out.println("TaskService の実際のクラス: " + taskService.getClass().getName());
        }
    }
}
```

### 実行結果（演習2の時点）

```
未完了のタスクは 3 件です
```

### 解説

1. `InMemoryTaskRepository` に `@Repository`、`TaskService` に `@Service` を付けると、DIコンテナがそれぞれのBeanを作ります。
2. `@ComponentScan` が、`AppConfig` のあるパッケージ `com.example.basics` とその下（`com.example.basics.task` など）から、これらのクラスを見つけます。
3. DIコンテナは `TaskService` を作るとき、コンストラクタの引数 `TaskRepository` に合うBeanとして `InMemoryTaskRepository` を見つけて渡します。`TaskService` のコードには、`InMemoryTaskRepository` という名前は一度も出てきません。
4. `Main` は `new TaskService(...)` をせず、組み立て済みのBeanを `context.getBean(TaskService.class)` で受け取るだけです。

### 考えてみよう

- **DIコンテナなしでテストできる理由**：`TaskService` は使う部品をコンストラクタで受け取るので、テストでは「テスト用の部品」（ラムダ式で作った `TaskRepository`）を渡せます。DIコンテナが無くても、`new TaskService(テスト用の部品)` と書くだけで組み立てられます。
- **`new InMemoryTaskRepository()` と書いていたら**：`TaskService` は必ず `InMemoryTaskRepository` を使うので、テストで部品を差し替えられません。データが常に3件なので、「0件のとき」のテストも書けなくなります。部品がデータベースを使うクラスだったら、テストのたびにデータベースが必要になります。

### 発展：テストでDIコンテナを起動する

DIコンテナが正しく組み立てられているかを確かめるテストも書けます（`spring-test` の `@SpringJUnitConfig`）。完成版のプロジェクトには、次のテストも入れています。

#### `src/test/java/com/example/basics/AppConfigTest.java`

```java
package com.example.basics;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.springframework.aop.support.AopUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;

import com.example.basics.task.TaskService;

/**
 * DIコンテナを起動して、Bean が組み立てられていることを確かめるテスト。
 */
@SpringJUnitConfig(AppConfig.class)
class AppConfigTest {

    @Autowired
    TaskService taskService;

    @Test
    void TaskServiceにInMemoryTaskRepositoryが渡されている() {
        assertEquals("未完了のタスクは 3 件です", taskService.summary());
    }

    @Test
    void TaskServiceはAOPの代理のクラスになっている() {
        assertTrue(AopUtils.isAopProxy(taskService));
    }
}
```

## 演習3: AOPで処理を足す

### ExecutionTimeLoggingAspect.java

```java
package com.example.basics.aop;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

/**
 * 「Service のメソッドにかかった時間を表示する」という処理を、Service のコードを変えずに足す（AOP）。
 */
@Aspect
@Component
public class ExecutionTimeLoggingAspect {

    // execution(...)：どのメソッドに処理を足すかの指定（ポイントカット）。
    // 「com.example.basics.task パッケージの、名前が Service で終わるクラスの、すべてのメソッド」
    @Around("execution(* com.example.basics.task.*Service.*(..))")
    public Object logExecutionTime(ProceedingJoinPoint joinPoint) throws Throwable {
        long start = System.nanoTime();
        try {
            // 本来のメソッドを呼び出す
            return joinPoint.proceed();
        } finally {
            long elapsedMicros = (System.nanoTime() - start) / 1_000;
            System.out.println("[AOP] " + joinPoint.getSignature().toShortString()
                    + " にかかった時間: " + elapsedMicros + " マイクロ秒");
        }
    }
}
```

`AppConfig` と `Main` の完成形は、演習2の解答に載せたとおりです（`@EnableAspectJAutoProxy` と、実際のクラス名の表示を足しています）。

### 実行結果

```
[AOP] TaskService.summary() にかかった時間: 469 マイクロ秒
未完了のタスクは 3 件です
TaskService の実際のクラス: com.example.basics.task.TaskService$$SpringCGLIB$$0
```

### 解説

1. `@Aspect` と `@Component` で、アスペクトのBeanを登録します。`@EnableAspectJAutoProxy` があると、Springはアスペクトのポイントカットに当てはまるBean（ここでは `TaskService`）を、**代理のクラス** で包みます。
2. `Main` が受け取った `taskService` は、実は代理のクラス（`TaskService$$SpringCGLIB$$0`）のオブジェクトです。`summary()` を呼ぶと、代理のクラスが `logExecutionTime` を呼び、その中の `joinPoint.proceed()` で本物の `summary()` が実行されます。
3. `TaskService.java` は1文字も変えていません。これがAOPの利点です。

### 考えてみよう

- **クラス名が `TaskService$$SpringCGLIB$$0` になる理由**：Springが `TaskService` を継承した代理のクラスを実行時に作り、そのBeanを渡しているからです（CGLIB は、代理のクラスを作るのに使っているライブラリの名前です）。
- **`[AOP]` の行が先に出る理由**：`Main` の `System.out.println(taskService.summary())` は、先に `summary()` を最後まで実行してから、その結果を表示します。`summary()` の実行の最後（`finally`）で `[AOP]` の行が表示され、そのあとで `println` が結果を表示するので、この順番になります。

## 演習4: 処理を追う

### 記録の例

```
# 処理の追い方の記録

## 手順A：コールスタックにあった、自分のパッケージのクラスとメソッド（上から順に）
1. InMemoryTaskRepository.findUnfinishedTitles()
2. TaskService.summary()
3. ExecutionTimeLoggingAspect.logExecutionTime(...)
4. Main.main(...)

代理のクラスの名前：TaskService$$SpringCGLIB$$0

## 手順B：Main の taskService.summary() の行から、F5 を1回押したときに止まった場所
- ステップ・フィルターがオン：ExecutionTimeLoggingAspect.logExecutionTime(...)
- ステップ・フィルターがオフ：CglibAopProxy$DynamicAdvisedInterceptor.intercept(...)（Spring のクラス）
```

### 手順Aの見方

止まったときのコールスタックは、例えば次のようになっています。どこまでたたまれるかと `collapsed frames` の数は、EclipseやSpringなどのバージョンと設定で変わります。たたまれていないときは、`TaskService$$SpringCGLIB$$0.summary()` が `Main.main` のすぐ上に見えます。

```
InMemoryTaskRepository.findUnfinishedTitles()        ← 今いる場所
TaskService.summary()
10 collapsed frames                                  ← Spring が本物の summary() を呼ぶまで
ExecutionTimeLoggingAspect.logExecutionTime(...)
14 collapsed frames                                  ← 開くと、いちばん下に TaskService$$SpringCGLIB$$0.summary() がある
Main.main(String[])
```

呼ばれた順番は、下から上です。

1. `Main` が `taskService.summary()` を呼ぶ
2. `taskService` の中身は代理のクラス `TaskService$$SpringCGLIB$$0` なので、その `summary()` が動く
3. 代理のクラスが、Springの処理を通して `ExecutionTimeLoggingAspect.logExecutionTime` を呼ぶ
4. その中の `joinPoint.proceed()` で、本物の `TaskService.summary()` が動く
5. `TaskService` が `InMemoryTaskRepository.findUnfinishedTitles()` を呼ぶ

演習3の解説で説明した順番を、実際に目で見たことになります。

### 手順Bの見方

| ステップ・フィルター | `F5` を押していったときに止まる場所 |
|---|---|
| オン | `ExecutionTimeLoggingAspect.logExecutionTime` → `TaskService.summary()` → `InMemoryTaskRepository.findUnfinishedTitles()` と、自分のコードだけを進む |
| オフ | `CglibAopProxy$DynamicAdvisedInterceptor.intercept` に入り、そのあと何回押しても、Springの中の行を1つずつ進む |

{% include screenshot.html src="phase3/day11-step-in-on.png" width="697" alt="フィルターがオンのときのコールスタック。いちばん上が ExecutionTimeLoggingAspect.logExecutionTime の19行目" caption="オン：<code>F5</code> を1回押すと、自分のコードで止まる" %}

{% include screenshot.html src="phase3/day11-step-in-off.png" width="697" alt="フィルターがオフのときのコールスタック。いちばん上が CglibAopProxy$DynamicAdvisedInterceptor.intercept" caption="オフ：<code>F5</code> を1回押すと、Springのクラスに入る" %}

オフのときに自分のコードまで進むには、とても多くの回数 `F5` を押すことになります。「ステップインで前から追う」やり方がうまくいかないのは、このためです。

### 考えてみよう

- **`TaskService` から `InMemoryTaskRepository` へは、直接入れる理由**：ポイントカットは `execution(* com.example.basics.task.*Service.*(..))` で、名前が `Service` で終わるクラスだけが対象です。`InMemoryTaskRepository` は対象ではないので、代理のクラスが作られません。`TaskService` が受け取っているのは `InMemoryTaskRepository` そのもので、間にSpringの処理が入らないため、フィルターがオフでもそのまま入れます。**インタフェースを使っているからSpringの中に入るのではなく、代理のクラスがあるから入る** のです。

## 演習5: Cookieとセッションの確認問題

1. **ステートレス**：HTTPのサーバは、リクエストを1回ずつ別々に扱い、前のリクエストのことを覚えていません。そのため、ログインに成功しても、次のリクエストでは「さっきログインした人」かどうかが分かりません。ログインした状態を続けるには、別の仕組みが必要です。
2. **2回目以降の見分け方**：ログインに成功すると、サーバは利用者の情報を入れる **セッション** をサーバの中に作り、その番号である **セッションID** を、レスポンスの `Set-Cookie` で **Cookie**（`JSESSIONID`）としてブラウザに保存させます。ブラウザは次からのリクエストに必ずこのCookieを付けて送るので、サーバはセッションIDから自分のセッションを探し、「ログイン済みの〇〇さん」だと分かります。
3. **セッションIDを盗まれたら**：サーバはセッションIDしか見ていないので、同じ値を送ってきた人を本人だと思ってしまい、なりすましができてしまいます（**セッションハイジャック**）。対策の例：
   - 通信を `https` で暗号化し、Cookieに `Secure` を付けて https のときだけ送る
   - Cookieに `HttpOnly` を付けて、JavaScriptから読めないようにする
   - ログインに成功したときにセッションIDを新しくする（ログイン前のIDを使い回させない）
   - ログアウトしたらセッションを消す。一定時間使われていないセッションは無効にする
4. **ログインフォームを GET で送ると**：ユーザー名とパスワードが、URLのクエリ文字列（`?username=…&password=…`）に入ります。URLは、ブラウザの履歴、サーバのアクセスログ、ブックマークなどに残るため、パスワードが漏れる原因になります。また、GET は「何も変えない操作」として扱われるので、ログインのように状態を変える操作には使いません。ログインは POST で送ります。
