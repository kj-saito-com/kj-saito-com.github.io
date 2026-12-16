---
layout: default
title: "Day 20: 総合テストとレビュー - 解答例"
---
# Day 20: 総合テストとレビュー - 解答例

## 演習1: 仕様と動きを照合する

確かめ方の例です。テストの名前は「クラス名.メソッド名」です。

| No | 確かめ方 |
|---|---|
| F01 | ブラウザ：検索用データを使って10件ずつ表示されること、タイトル・状態・作成日で検索し、条件を付けたまま2ページ目に進めること（Day19 演習5）。テスト：`TodoRepositoryTest.ページ単位で新しい順に取得できる`、`検索条件で自分のToDoだけを絞り込める` |
| F01 | ブラウザ：URL に `page=99` を付けて開く |
| F02 | テスト：`TodoControllerTest.作成すると一覧に表示される` |
| F03・F08 | テスト：`TodoControllerTest.完了と未完了に戻すができる` |
| F04 | テスト：`TodoControllerTest.削除できる`。確認ダイアログはブラウザで（テストでは確かめていない） |
| F05 | テスト：`LoginTest` の5つ。ブラウザ：ログアウトして、一覧の URL を開くとログイン画面になる |
| F06 | テスト：`AccountControllerTest.ログイン中のアカウント情報を表示できる` |
| F07 | テスト：`TodoControllerTest.更新できる_古いバージョンでは更新できない_B05` |
| B01〜B05・B09 | 演習3の表 |

**実装ヒントの答え**

1. B02 は、ブラウザでは **2つのタブ** で確かめられます。両方のタブで一覧を開き、タブ1で Finish を押したあと、タブ2（まだ Finish ボタンが出ている）で同じ ToDo の Finish を押すと、「このToDoはすでに完了しています。」と表示されます。画面にボタンを出さないことと、サーバーでチェックすることは別の話で、**サーバーのチェックがあるから安全** です。
2. 開発者ツールで `todoId` を他人の ToDo の ID に書き換えて Finish を押すと、404（Resource Not Found Error!）になります。`finish` も `findOne` で持ち主を確かめているからです。画面からの値は書き換えられる前提で、サーバーで必ず確かめます。
3. 更新画面の `todoId` を書き換えて「Update」を押したときも、404 になります。`update` も `findOne` で取り出しているからです。更新画面を開けないこと（`updateForm` の確認）と、更新できないこと（`update` の確認）は、別の処理なので、両方を確かめます。

## 演習2: 例外が起きたときの画面とログを確かめる

| | 画面 | ログ（Console・`todo-application.log`） | 監視ログ（`todo-monitoring.log`） |
|---|---|---|---|
| 1. 見つからない | 404。タイトル「Resource Not Found Error!」、`[e.xx.fw.5001] Resource not found.` と「ToDoが見つかりません。（ID：nothing）」 | `WARN` で `[e.xx.fw.5001]` と `ResourceNotFoundException`（コード `e.td.todo.5001`） | 出ない |
| 2. 業務エラー | 一覧画面のまま、「未完了のToDoは5件までです。どれかを完了にしてから操作してください。」 | `WARN` で `[e.xx.fw.8001]` と `BusinessException`（コード `e.td.todo.8001`） | 出ない |
| 3. システムエラー | 500。タイトル「System Error!」、`[e.xx.fw.9001] System error occurred!` | `ERROR` で `[e.xx.fw.9001] Could not open JDBC Connection for transaction` と、スタックトレース | `ERROR` で同じ1行 |

{:start="4"}
4. 詳しい内容を画面に出すと、攻撃する人に、サーバーの構成（データベースの種類、ホスト名、ポート番号、使っているライブラリ）を教えることになるからです。また、利用者にとっては意味の分からない情報です。利用者には「システムエラーが発生した」ことだけを伝え、詳しい内容はログに残して、開発者・運用担当者が調べます。画面の例外コード（`e.xx.fw.9001`）は、問い合わせを受けたときに、どの種類のエラーかを確かめる手がかりになります。
5. 同じ `X-Track` の行を集めると、そのリクエストの最初から最後まで（どの URL に、どのユーザーがアクセスし、どの Controller のメソッドが呼ばれ、どこで例外が起きたか）を追えます。たくさんの人が同時に使っているとき、ログには複数のリクエストの行が混ざって出るので、1つのリクエストの行だけを取り出すのに使います。

## 演習3: 業務ルールとテストの対応を確かめる

**1. 対応表**

| ルール | テスト |
|---|---|
| B01 | `CreateRaceTest`、`UnfinishRaceTest`、`TodoServiceImplTest.create_未完了が5件なら作成できない_B01`、`unfinish_未完了が5件なら戻せない_B01`、`create_未完了が4件なら作成でき_アカウント行をロックしてから数える`、`TodoControllerTest.未完了が5件あると作成できない_B01` |
| B02 | `TodoServiceImplTest.finish_完了済みなら業務エラー_B02` |
| B03 | `TodoControllerTest.他人のToDoは更新できない_B03`、`TodoServiceImplTest.unfinish_他人のToDoは戻せない_B03`、`TodoServiceImplTest.findOne_他人のToDoは見つからない扱いになる_B03`、`delete_他人のToDoは削除できない_B03`、`TodoControllerTest.他人のToDoは表示も削除もできない_B03`、`TodoRepositoryTest.検索条件で自分のToDoだけを絞り込める` |
| B04 | `TodoServiceImplTest.unfinish_未完了のToDoは戻せない_B04` |
| B05 | `TodoRepositoryTest.バージョンが古ければ更新されない_楽観ロック`、`TodoServiceImplTest.update_バージョンが合わなければ業務エラー_B05`、`TodoControllerTest.更新できる_古いバージョンでは更新できない_B05` |
| B09 | `TodoControllerTest.開始日が終了日より後なら検索しない_B09`、`作成日の両端を含めて自分の分だけを検索できる_B09`、`不正な日付なら変換エラーで検索しない` |

**3. 壊したときに失敗するテスト**

| 変えたところ | 失敗したテスト |
|---|---|
| ① 上限を `>` に変更 | `TodoControllerTest.未完了が5件あると作成できない_B01`、`CreateRaceTest.作成と作成が重なっても5件まで_B01`、`TodoServiceImplTest.create_未完了が5件なら作成できない_B01`、`TodoServiceImplTest.unfinish_未完了が5件なら戻せない_B01`、`UnfinishRaceTest.作成と未完了に戻す操作が重なっても5件まで_B01` |
| ② 更新の version 条件を削除 | `TodoControllerTest.更新できる_古いバージョンでは更新できない_B05`、`TodoRepositoryTest.バージョンが古ければ更新されない_楽観ロック` |
| ③ findOne から持ち主の条件を削除 | `TodoControllerTest.他人のToDoは更新できない_B03`、`TodoControllerTest.他人のToDoは表示も削除もできない_B03`、`TodoServiceImplTest.delete_他人のToDoは削除できない_B03`、`TodoServiceImplTest.findOne_他人のToDoは見つからない扱いになる_B03`、`TodoServiceImplTest.unfinish_他人のToDoは戻せない_B03` |
| ④ update だけで持ち主の確認を省略 | `TodoControllerTest.他人のToDoは更新できない_B03` |

①で「4件なら作成できる」テストは失敗しません。`>` に変えても、4件のときは作成できるからです。**境界の値（ちょうど5件）のテスト** があることで、`>=` と `>` の違いに気づけます。

②で `TodoServiceImplTest.update_バージョンが合わなければ業務エラー_B05` は失敗しません。このテストは Repository をモックにしていて、「Repository が `false` を返したら業務エラーにする」ことだけを確かめているからです。SQL の誤りは、実際のデータベースを使う Repository のテストと Controller のテストが見つけます。**層ごとのテストは、それぞれ守っているものが違う** ことが分かります。

④では、更新画面を開く GET の確認は通ります。Day18 で追加した POST の確認が失敗します。同じ「更新」でも、入口ごとに確認が必要です。

## 演習4: コードレビュー

レビューの例です。**順番や言い回しは、同じでなくてかまいません。** 判断と理由がつながっていて、同期が次に何をすればよいかが分かれば完了です。表の番号は、下の「見つかる問題の一覧」の番号です。

### レビューの例

**1. 判断**

直してからマージする。今は、当てはまる ToDo があると更新がエラーになり、一括完了が動かない。しかも、そのエラーだけを直すと、ほかの人の ToDo まで完了にできるようになるため。

**2. マージを止める理由（急いで直すべき順）**

| 順番 | 止める理由 | この順にした理由 |
|---|---|---|
| ① | ほかの人の ToDo を完了にできる。`username` を URL から受け取っている（1）。検索の SQL が `${keyword}` で、SQL インジェクションができる（2） | ほかの利用者のデータが変わり、どれが元は未完了だったか分からなくなるので、元に戻せない |
| ② | 本人が知らないうちに操作される。更新が GET のリンク（4）。タイトルをエスケープせずに表示している（3） | 利用者が、ほかのサイトや、細工されたタイトルの出る画面を開くだけで起こる |
| ③ | 正しく使っても動かない。`readOnly = true` のトランザクションで更新している（5）。処理のあとにリダイレクトせず、一覧も正しく表示されない（7）。完了にした ToDo のタイトルを出す欄に、Controller が値を渡していない。「まとめて完了」のリンクの `${keyword}` にも、値が入っていない（一覧の検索語は `todoSearchForm.todoTitle` に入っている）ので、空の検索語が送られ、自分の未完了が全部対象になる | 困るのは自分だけで、ほかの人のデータは変わらないが、機能として使えない |
| ④ | 完了にした件数が、実際と食い違うことがある。`update` の戻り値を見ていない（6） | 同時に操作されたときだけ起こる |
| ⑤ | テストがない（10） | ①〜④が直ったことと、あとで壊れていないことを確かめられない |

①と②の中には、今の動きを見ただけでは気づきにくいものがあります。**③だけを直すと表に出てくる** ので、一緒に直す必要があります。

- **①と、②の GET での更新（4）**：今は `readOnly = true` のせいで `UPDATE` がエラーになり、データは変わりません。`readOnly` だけを外すと、ほかの人の ToDo や、本人が知らないうちの更新が、本当に起こるようになります。
- **②のエスケープ漏れ（3）**：`readOnly` とは関係がありません。今は Controller が JSP に値を渡していないので、何も表示されないだけです。タイトルを渡すように直すと、スクリプトが動くようになります。

**3. マージを止めるほどではないこと**

- メッセージの文言を、メッセージコードにする（8）
- 1件ずつ `UPDATE` している（9）。未完了は1人5件までなので、今は困らない

**4. 直したあとに確かめること**

| 対応する理由 | 確かめること |
|---|---|
| ① | 別のユーザー名をパラメータに付けて送っても、自分の ToDo だけが完了になる（Controller のテスト）。`%` や `'` を含む語で検索しても、その文字を含む自分の ToDo だけが対象になる（Repository のテスト） |
| ② | GET では実行できず、CSRF トークンのない POST は拒否される（Controller のテスト）。タイトルが `<script>alert(1)</script>` の ToDo を一括で完了にすると、「完了にした ToDo のタイトル」の欄に、文字のまま表示される（ブラウザ） |
| ③ | 一覧で、2件が当てはまる語で検索してから「まとめて完了」を押すと、その2件だけが完了になり、**当てはまらない未完了の ToDo は変わらない**。一覧に戻って、メッセージと2件のタイトルが出る（Service から完了にした ToDo の一覧を返し、Controller がフラッシュ属性の `finishedTodos` でリダイレクト先に渡す）。そのあと再読み込みしても、もう一度実行されない（ブラウザ） |
| ④ | `update` が `false` を返したときに、業務エラーになる（Service のテスト） |
| ⑤ | 上のテストを足して、`mvn test` が全部成功する |

### 見つかる問題の一覧

| No | 問題 | 起こること | 直し方 | 重さ |
|---|---|---|---|---|
| 1 | Controller が `username` を画面（リクエストパラメータ）から受け取っている | URL の `username` を書き換えるだけで、**他人の ToDo をまとめて完了にできる**（B03 違反） | `@AuthenticationPrincipal AccountUserDetails userDetails` から `userDetails.getUsername()` を使う | 必ず直す |
| 2 | SQL で `${keyword}` を使っている | **SQL インジェクション**。たとえば keyword に `' OR 'a' LIKE '` を入れると、SQL が `… AND todo_title LIKE '%' OR 'a' LIKE '%'` になり、`OR` の後ろがいつも正しいので、**全員の ToDo（完了済みも）** が対象になる | `#{…}` にして、`QueryEscapeUtils.toContainingCondition` でエスケープし、`ESCAPE '~'` を付ける（Day18） | 必ず直す |
| 3 | JSP で `${todo.todoTitle}` と `${keyword}`・`${username}` をエスケープせずに出している | **XSS**。タイトルに `<script>` を入れた ToDo があると、画面を開いた人のブラウザでスクリプトが動く | `${f:h(todo.todoTitle)}`。URL に入れる値は `${f:u(keyword)}` | 必ず直す |
| 4 | データを変える操作が GET（リンク）になっている | GET には CSRF トークンが付かないので、**ほかのサイトに置かれたリンクや画像を開いただけで、まとめて完了にされる**。ブラウザの先読みや履歴からの再表示でも実行されることがある | `@PostMapping` にして、`<form:form method="post">` のボタンで送る | 必ず直す |
| 5 | Service のメソッドが `@Transactional(readOnly = true)` | 読み取り専用のトランザクションの中で `UPDATE` を実行するので、PostgreSQL がエラーにする（`cannot execute UPDATE in a read-only transaction`）。**機能がまったく動かない** | `readOnly = true` を外す（クラスの `@Transactional` だけにする） | 必ず直す |
| 6 | `todoRepository.update` の戻り値（楽観ロックの結果）を見ていない | Service が `findByTitle` で読み込んでから `UPDATE` するまでの間に、ほかのリクエストが同じ ToDo を更新すると、その ToDo は `version` が合わずに更新されない。それなのに「完了にしました」の件数に数えられ、**画面の件数と実際が食い違う**（Day17 の完了と同じく、比べるのは Service が読み込んだときの `version` で、一覧を開いたときの `version` ではない） | `save` と同じように、`false` なら業務エラー（`e.td.todo.8004`）にする。まとめて処理する場合は、1件でも失敗したら全部取り消す（例外でロールバック）か、成功した件数だけを返すかを、仕様として決める | 必ず直す |
| 7 | POST・処理のあとに、リダイレクトせずに `"todo/list"` を返している | **PRG パターン違反**。再読み込みで同じ処理がもう一度動く。また、一覧の表示に必要な `page` などを Model に入れていないので、一覧が正しく表示されない | `RedirectAttributes` のフラッシュ属性にメッセージを入れて、`redirect:/todo/list` にする | 必ず直す |
| 8 | メッセージの文言を Java に直接書いている | 文言を直すたびに Java を直す必要があり、ほかのメッセージと言い回しがそろわない | メッセージコード（例：`i.td.todo.0006 = {0}件のToDoを完了にしました。`）を足し、`ResultMessages.success().add("i.td.todo.0006", count)` | できれば直す |
| 9 | ループの中で1件ずつ `UPDATE` している | 件数が多いと SQL の回数が増えて遅い（ただし、楽観ロックを1件ずつ確かめたいなら、この形にも理由がある） | 件数が多くなる場合は、`UPDATE todo SET finished = true, version = version + 1 WHERE username = ? AND finished = false AND todo_title LIKE ?` の1回にまとめることを検討する | できれば直す |
| 10 | 一括完了のテストがない | 1〜7 のどれも、テストで見つけられない | Repository（自分の ToDo だけ、エスケープ）、Service（楽観ロックの失敗）、Controller（他人のユーザー名を送っても自分の ToDo だけ、POST と CSRF）のテストを足す | 必ず直す |

ほかにも、`keyword` が空のときに全部の未完了が完了になってしまう（確認なしに大量に変わる）、完了にした ToDo のタイトルを出す `finishedTodos` を Controller が Model に入れていない、なども指摘できます。

> 1〜4 は、Day11〜18 でそれぞれ「なぜそうするのか」を学んだものです。動かしてみて正しく見えても、**悪意のある人がどう使えるか** を考えないと見つからない問題です。レビューでは、観点の表を上から順に当てはめると、見落としを減らせます。

## 演習5: 振り返り

決まった答えはありません。書いた内容を、講師や先輩と話す材料にしてください。書くときは、次のように **具体的に** 書くと、次に何をすればよいかが見えやすくなります。

- 「Spring が分かった」ではなく、「Controller・Service・Repository に何を書くかを説明できるようになった。Service に業務ルールを書く理由は、画面が変わってもルールは変わらないから」
- 「SQL が苦手」ではなく、「JOIN は書けるが、GROUP BY と HAVING の違いがあいまい。Day8 の課題1の「3. 専用の棚を作るカテゴリ」をやり直す」
