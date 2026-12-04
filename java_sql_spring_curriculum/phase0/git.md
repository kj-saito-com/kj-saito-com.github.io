---
layout: default
title: "Phase0: Gitによる資産管理"
---
# Phase0: Gitによる資産管理

## 学習の目的

開発の現場では、プログラムやSQL、設計書などの成果物を「資産」と呼び、**いつ・誰が・何を・なぜ変えたか** が分かるように管理します。これを資産管理（構成管理）と言います。
このページでは、資産管理の道具として一番よく使われている **Git** と **GitHub** の基本を学びます。

このカリキュラムでは、毎日の演習で書いたコードをGitで記録し、GitHubに提出します。
今日の内容は、Day1から毎日使います。

**このページは、上から順に実行していくと、最後まで進められるように書いてあります。** 使うフォルダは2つです。コマンドの前に、どちらのフォルダで実行するかを書いてあるので、確かめてから実行してください。

| フォルダ | 何に使うか | GitHubとのつながり |
|---|---|---|
| `C:\work\git-practice`（Macは `~/work/git-practice`） | 4節で作る、練習用のリポジトリ。自分のパソコンの中だけで使う | なし（`git pull`・`git push` は使わない） |
| `C:\work\training`（Macは `~/work/training`） | 5節で作る、提出用のリポジトリ。7節からDay20まで使う | あり |

コマンドは、Windowsはコマンドプロンプト、Macはターミナルで実行します。今いるフォルダは、コマンドプロンプトなら `>` の左に表示されます（例：`C:\work\training>`）。Macでは `pwd` を実行すると表示されます。

## 1. なぜ資産管理が必要か

Gitを使わずに開発すると、こんなことが起きます。

- `TodoController_修正版_最終_本当に最終.java` のようなファイルが増えて、どれが最新か分からなくなる
- 間違えて上書きしてしまい、昨日まで動いていたコードに戻せない
- 2人が同じファイルを直して、片方の修正が消える
- 「このバグはいつから？」「この行はなぜこう書いた？」が誰にも分からない

Gitを使うと、変更の履歴がすべて残るので、いつでも前の状態に戻せます。複数人で同じファイルを直しても、変更をまとめる（マージする）ことができます。

## 2. 用語

| 用語 | 意味 |
|---|---|
| リポジトリ | Gitで管理するフォルダと、その変更履歴の入れ物 |
| コミット | 「ここまでの変更」を1つの記録として保存すること。保存した記録そのものもコミットと呼ぶ |
| ステージ（add） | 次のコミットに含めるファイルを選ぶこと |
| ブランチ | 履歴の枝分かれ。本筋（`main`）に影響を与えずに作業するために使う |
| リモートリポジトリ | GitHubなど、ネットワーク上にあるリポジトリ。チームで共有する |
| clone | リモートリポジトリを自分のパソコンにコピーすること |
| origin | 手元のリポジトリに登録する、リモートリポジトリの呼び名。cloneすると自動で登録される |
| push | 自分のパソコンのコミットをリモートリポジトリに送ること |
| pull | リモートリポジトリの変更を自分のパソコンに取り込むこと |
| プルリクエスト（PR） | 「このブランチの変更を `main` に取り込んでください」というお願い。ここでレビューを受ける |
| マージ | ブランチの変更を別のブランチに取り込むこと |

## 3. 最初の設定

Gitを入れたら、最初に一度だけ、自分の名前とメールアドレスを設定します。この情報がコミットに記録されます。パソコン全体の設定なので、どのフォルダで実行してもかまいません。名前とメールアドレスは、自分のものに置き換えてください。

```
git config --global user.name "Yamada Taro"
git config --global user.email "taro.yamada@example.com"
git config --global init.defaultBranch main
git config --global core.autocrlf input
```

- `user.name` / `user.email`：会社で決められたものがあればそれを使います。
- `core.autocrlf input`：WindowsとMacで改行コードが混ざらないようにする設定です（Windowsの人も `input` にしてください）。

設定を確認します。

```
git config --global --list
```

GitHubのアカウントは、講師の指示に従って作成（または会社のアカウントを使用）してください。

## 4. 基本の流れ（ひとりで使う）

まずは自分のパソコンの中だけでGitを使ってみます。**この節で使う `git-practice` は、GitHubにはつなぎません。** `git pull` や `git push` は、5節「提出用のリポジトリを用意する」でGitHubにリポジトリを作ってから使います。

### 4.1 リポジトリを作って、コミットする

作業用のフォルダを作り、その中に練習用の `git-practice` を作ります。

**Windows**（コマンドプロンプト）：`C:\work` がすでにある場合、最初の `mkdir` は「既に存在します」と表示されますが、そのまま次に進んでかまいません。`cd` に `/d` を付けると、コマンドプロンプトを `D:` などほかのドライブで開いていても、`C:` に切り替えて移動できます。

```
mkdir C:\work
cd /d C:\work
mkdir git-practice
cd git-practice
git init
```

**Mac**（ターミナル）：`-p` を付けると、すでにあってもエラーになりません。

```
mkdir -p ~/work
cd ~/work
mkdir git-practice
cd git-practice
git init
```

`git init` で、このフォルダがリポジトリになります。**ここから4節の終わりまで、コマンドはすべて `git-practice` フォルダで実行します。**

`hello.txt` というファイルを作ります。次のコマンドで空のファイルを作り、メモ帳で開きます。

```
type nul > hello.txt
notepad hello.txt
```

Macでは、代わりに次のコマンドを使います（テキストエディットで開きます）。

```
touch hello.txt
open -e hello.txt
```

「こんにちは」と書き、`Enter` を押して改行してから、保存して閉じます。保存したら、状態を確認します。

```
git status
```

`Untracked files:` の下に `hello.txt` と表示されます。「まだGitが管理していないファイルがある」という意味です。

コミットします。

```
git add hello.txt
git commit -m "hello.txtを追加"
git log --oneline
```

`git log` に、いまのコミットが1行で表示されます。

> Windowsでは、`git add` や `git diff` のときに `warning: in the working copy of 'hello.txt', CRLF will be replaced by LF the next time Git touches it` と表示されることがあります。3節「最初の設定」の `core.autocrlf input` によって、改行コードをそろえて記録するというお知らせです。エラーではないので、そのまま進めてください。

`hello.txt` をもう一度開き（Windowsは `notepad hello.txt`、Macは `open -e hello.txt`）、2行目に「よろしくお願いします」と書き、`Enter` を押して改行してから、保存して閉じます。何が変わったかを確認してからコミットします。

```
git diff
git add hello.txt
git commit -m "あいさつを1行追加"
git log --oneline
```

`git diff` では、変更した行の頭に `+`（追加）や `-`（削除）が付いて表示されます。**コミットする前に必ず `git diff` で中身を確認する** 習慣をつけましょう。

> `git diff` や `git log` の結果が長いと、画面の一番下に `:` や `(END)` と表示されて止まります。`Enter` で続きを表示し、`q` を押すと元に戻ります。

### 4.2 演習1〜3（`git-practice` で行う）

続けて、同じ `git-practice` フォルダで行います。ここも自分のパソコンの中だけで終わるので、`git push` は使いません。

**演習1**：`hello.txt` に好きな1行を追加して、もう一度コミットしてください。`git log --oneline` を実行し、コミットが3つ並んでいることを確認します。

**演習2**：ブランチを作り、そこでコミットします。

1. 次のコマンドで、`practice-branch` というブランチを作って切り替えます。

   ```
   git switch -c practice-branch
   ```

2. `hello.txt` に1行追加して保存し、`git add` と `git commit` でコミットします。
3. `hello.txt` を閉じてから、`main` ブランチに戻ります。

   ```
   git switch main
   ```

4. `hello.txt` を開き直して、2. で追加した行が **ない** ことを確認し、閉じます。追加した行は、`practice-branch` のほうに残っています。

**演習3**：`practice-branch` の変更を `main` に取り込み（マージし）ます。

1. `main` にいることを確かめてから、マージします。`git branch` では、今いるブランチの左に `*` が付きます。

   ```
   git branch
   git merge practice-branch
   ```

2. `hello.txt` を開き直して、演習2で追加した行が入っていることを確認します。

`git-practice` を使うのは、ここまでです。

## 5. 提出用のリポジトリを用意する

ここからはGitHubを使います。講師の指示が別にあれば、そちらに従ってください。特に指示がなければ、次の方法で提出します。

演習のコードは、**自分のGitHubアカウントに作った提出用のリポジトリ** に置きます。講師をそのリポジトリの **Collaborator**（共同作業者。リポジトリに書き込んだり、レビューしたりできる人）として招待し、毎日プルリクエストでレビューを受けます。

### 5.1 提出用のリポジトリを作る（最初に1回だけ）

1. GitHubにサインインし、右上の「＋」→「New repository」を選びます。
2. 次のように入力して、「Create repository」を押します。

| 項目 | 入力する内容 |
|---|---|
| Repository name | `training`（講師から名前の指示があれば、それに従う） |
| Visibility（公開範囲） | **Private**（自分と招待した人だけが見られる） |
| Add README | **オン**にする（`main` ブランチが最初から作られ、すぐにcloneできるようになる） |
| Add .gitignore | なし（No .gitignore）のまま。`.gitignore`（コミットしないファイルを書いておくファイル）は、7節「チームでの流れ」で自分で追加する |
| Add license | なし（No license）のまま |

> 画面の表示は、GitHubの更新で少し変わることがあります。項目の名前が違っていても、上の表の内容になるように選んでください。

### 5.2 講師をCollaboratorとして招待する（最初に1回だけ）

講師のGitHubのユーザー名は、講師に確認してください。

1. 作ったリポジトリのページで、上のメニューの「Settings」を開きます。
2. 左のメニューの「Collaborators」を開きます。パスワードや2段階認証の確認を求められたら、画面に従います。
3. 「Add people」を押し、講師のユーザー名を入力して、候補に出た講師を選び、追加します。
4. 講師に「招待を送った」と伝えます。講師が招待を承認すると、Collaboratorsの一覧で「Pending」（承認待ち）の表示が消えます。

講師が招待を承認するまでは、プルリクエストのレビュアー（レビューをする人）に講師を選べません。承認を待っている間も、このまま次に進んでかまいません。

### 5.3 アクセストークンを準備する（Macの人だけ。最初に1回だけ）

Windowsの人は、この節を飛ばして、5.4「リポジトリをcloneする」に進んでください。

MacのターミナルからGitHubにつなぐときは、GitHubのパスワードの代わりに、**アクセストークン**（パスワードの代わりに使う、長い文字列の鍵）を使います。アクセストークンは、**`training` リポジトリだけに使える種類（Fine-grained token）** で作ります。ほかのリポジトリには使えないので、もし漏れても影響が小さくて済みます。

1. ターミナルで次を実行します。入力したアクセストークンをMacのキーチェーン（パスワードを保存する仕組み）に保存して、次から聞かれないようにする設定です。

   ```
   git config --global credential.helper osxkeychain
   ```

2. GitHubの右上の自分のアイコン →「Settings」→ 左のメニューの一番下の「Developer settings」→「Personal access tokens」→「Fine-grained tokens」を開き、「Generate new token」を押します。
3. 次のように入力して、「Generate token」を押します。

   | 項目 | 入力する内容 |
   |---|---|
   | Token name | 用途が分かる名前（例：`training`） |
   | Expiration（有効期限） | 研修が終わるまでの期間 |
   | Resource owner | 自分のユーザー名 |
   | Repository access | 「Only select repositories」を選び、`training` だけを選ぶ |
   | Permissions | 「Repository permissions」の「Contents」を「Read and write」にする（cloneとpushに必要。ほかは変えない） |

4. 表示された文字列（`github_pat_` で始まる）をコピーします。次の5.4「リポジトリをcloneする」で貼り付けるので、**cloneが終わるまで、この画面は閉じないでください。**

> **アクセストークンはパスワードと同じです。** ファイルに書いたり、コミットしたり、チャットに貼ったりしないでください。画面を閉じると二度と表示されないので、もし分からなくなったり、有効期限が切れてpushできなくなったりしたら、同じ手順で作り直します。

### 5.4 リポジトリをcloneする（最初に1回だけ）

リポジトリのページの緑の「Code」ボタンを押し、「HTTPS」のURLをコピーしておきます。

cloneは、4節「基本の流れ（ひとりで使う）」で作った作業用のフォルダ（`C:\work`、Macは `~/work`）で実行します。**`git-practice` の中で実行すると、その中に提出用のリポジトリができてしまう** ので、必ず先に移動してください。`（自分のユーザー名）` は、自分のGitHubのユーザー名に置き換えます（コピーしたURLをそのまま貼り付けてもかまいません）。

**Windows**（コマンドプロンプト）

```
cd /d C:\work
git clone https://github.com/（自分のユーザー名）/training.git
cd training
```

**Mac**（ターミナル）

```
cd ~/work
git clone https://github.com/（自分のユーザー名）/training.git
cd training
```

Privateのリポジトリなので、最初のcloneのときにGitHubへのサインインを求められます。

- **Windows**：ブラウザ（またはサインインの画面）が開くので、「Sign in with your browser」を選んでGitHubにサインインし、許可します。一度サインインすると、次からは聞かれません（Git for Windowsに入っている Git Credential Manager という仕組みが覚えておきます）。
- **Mac**：ターミナルで `Username` と `Password` を聞かれます。`Username` には自分のユーザー名を入れます。`Password` には、5.3「アクセストークンを準備する」でコピーした **アクセストークン** を貼り付けます（GitHubのパスワードでは失敗します）。貼り付けても画面には何も表示されませんが、そのまま `Enter` を押します。一度成功すると、キーチェーンに保存され、次からは聞かれません。

`C:\work\training`（Macは `~/work/training`）ができます。このフォルダが、Day1〜20の提出用のリポジトリです。

cloneしたリポジトリには、GitHub側のリポジトリの場所が、**`origin`** という名前で登録されています。`training` フォルダで、次のコマンドを実行して確かめます。

```
git remote -v
```

`origin` と、cloneしたURLが2行（`fetch` と `push`）表示されればOKです。このあとの `git pull` と `git push` は、この `origin` を相手にします。`git-practice` は `git init` で作っただけなので `origin` がなく、`git pull` や `git push` は使えません。

## 6. コミットしてはいけないもの

一度コミットしてGitHubに送ったファイルは、あとから消しても履歴に残ります。次のものは **絶対にコミットしないでください**。

- パスワード、APIキー、アクセストークン
- 個人情報や顧客データ
- ビルドでできるファイル（`target/` フォルダ、`.class` ファイル）
- IDEが作る設定ファイル（`.metadata/` など）

コミットしたくないファイルは、リポジトリの一番上に `.gitignore` というファイルを作って書いておきます。書いておいたファイルは、`git status` に表示されなくなり、間違えてコミットするのを防げます。次の7節「チームでの流れ」で、提出用のリポジトリに追加します。

> もし間違ってパスワードなどをpushしてしまったら、**自分で消そうとせず、すぐに講師に報告してください**。パスワードの変更など、消すだけでは足りない対応が必要になります。

## 7. チームでの流れ（ブランチとプルリクエスト）

### 7.1 全体の流れ

チーム開発では、`main` ブランチに直接コミットせず、次の流れで作業します。**この表は説明です。まだ実行しないでください。** 7.2 から、同じ流れを順に実行します。

| 順番 | すること | 使うもの |
|---|---|---|
| 1 | 最新の `main` を取り込む | `git pull` |
| 2 | 作業用のブランチを作る | `git switch -c 作業ブランチ名` |
| 3 | ファイルを編集する | メモ帳、Eclipseなど |
| 4 | 変更を記録する（何回に分けてもよい） | `git add`・`git commit` |
| 5 | GitHubに送る | `git push` |
| 6 | プルリクエストを作る | GitHubの画面 |
| 7 | レビューを受けて、指摘があれば 3〜5 を繰り返す | GitHubの画面 |
| 8 | 承認されたらマージする | GitHubの画面 |

ブランチ名は、何の作業か分かる名前にします。例：`day01`、`feature/todo-list`、`fix/login-error`

ここでは **演習4** として、提出用のリポジトリに `.gitignore` を追加し、講師のレビューを受けてマージするところまでを、`day00` ブランチで行います。**7節のコマンドは、すべて `training` フォルダで実行します。**

### 7.2 ブランチを作って、`.gitignore` を追加する

1. `training` フォルダに移動します（Macは `cd ~/work/training`）。

   ```
   cd /d C:\work\training
   ```

2. 最新の `main` を取り込み、`day00` ブランチを作ります。

   ```
   git switch main
   git pull
   git switch -c day00
   ```

   cloneしたばかりなので、`Already on 'main'`（もう `main` にいる）、`Already up to date.`（もう最新）と表示されますが、問題ありません。

3. `.gitignore` を作って開きます。

   **Windows**（エクスプローラーやメモ帳の「名前を付けて保存」で作ると、名前が `.gitignore.txt` になってしまうことがあるので、コマンドで作ります）

   ```
   type nul > .gitignore
   notepad .gitignore
   ```

   **Mac**（名前が `.` で始まるファイルはFinderに表示されないので、コマンドで作ります）

   ```
   touch .gitignore
   open -e .gitignore
   ```

4. 次の内容を貼り付けて、保存して閉じます。

   ```
   # ビルド結果
   target/
   *.class

   # Eclipse
   .metadata/
   .settings/
   .classpath
   .project

   # OS
   .DS_Store
   Thumbs.db

   # ログ
   *.log
   ```

5. 状態を確認します。`On branch day00` と、`Untracked files:` の下に `.gitignore` が表示されればOKです。

   ```
   git status
   ```

6. コミットします。

   ```
   git add .gitignore
   git commit -m ".gitignoreを追加"
   ```

### 7.3 GitHubに送って、プルリクエストを作る

1. `training` フォルダで、`day00` をGitHubに送ります。

   ```
   git push -u origin day00
   ```

   新しく作ったブランチは、まだGitHub側に同じ名前のブランチがありません。そのため、**最初のpushだけは `-u origin ブランチ名` を付けて**、「このブランチはGitHubの同じ名前のブランチと対応している」と登録します。付けずに `git push` だけを実行すると、エラーになります。同じブランチの2回目からは、`git push` だけで送れます。

2. GitHubの `training` リポジトリのページを開き（開いていたら再読み込みし）、「Compare & pull request」というボタンを押します。ボタンが出ていなければ、「Pull requests」→「New pull request」を開き、`base:` を `main`、`compare:` を `day00` にして、「Create pull request」を押します。
3. タイトルを `Day0 .gitignoreの追加` のようにし、本文に「できたこと」「分からなかったこと」を書きます。
4. 右側の「Reviewers」の歯車を押し、**講師をレビュアーに選びます**。講師が候補に出ないときは、まだ招待を承認していません。選ばずに次に進み、承認されたあとで、プルリクエストの画面の同じ場所から選んでください。
5. 「Create pull request」を押します。

### 7.4 レビューを受けて、マージする

1. 講師のレビューで指摘があれば、`training` フォルダの `day00` ブランチのまま直して、`git add`・`git commit`・`git push` を実行します。プルリクエストに自動で反映されます。
2. 直したら、プルリクエストの画面の右側の「Reviewers」で、講師の名前の横にある矢印が回ったマーク（Re-request review）を押し、もう一度レビューを依頼します。
3. 講師が承認（Approve）したら、プルリクエストの画面の「Merge pull request」→「Confirm merge」を押します。GitHub側の `main` に、`.gitignore` が入ります。
4. `training` フォルダで、手元の `main` にも取り込みます。

   ```
   git switch main
   git pull
   git log --oneline
   ```

   `git log` に「.gitignoreを追加」のコミットが出て、`training` フォルダに `.gitignore` があれば、演習4は完了です。

Day1のブランチは、この `main` から作ります。

## 8. 毎日の提出

Day1からは、7節「チームでの流れ」と同じことを、日ごとのブランチで繰り返します。この節のコマンドは、Day1以降に、その日の番号に置き換えて実行します。**Phase0では、読んでおくだけでかまいません。**

### 8.1 毎日の提出の流れ

1. `training` フォルダに移動して（Macは `cd ~/work/training`）、その日の作業用ブランチを作ります。

   ```
   cd /d C:\work\training
   git switch main
   git pull
   git switch -c day01
   ```

2. 演習のコードを書き、区切りのよいところでコミットします。
3. その日の終わりに、`training` フォルダでpushします。

   ```
   git push -u origin day01
   ```

4. GitHubのリポジトリのページに「Compare & pull request」というボタンが出るので押し、プルリクエストを作ります。
   - タイトルは `Day1 入出力処理` のようにします。
   - 本文には「できたこと」「分からなかったこと」を書きます。
   - 右側の「Reviewers」の歯車を押し、**講師をレビュアーに選びます**。これで講師に通知が届きます。選び忘れると、講師がプルリクエストに気づけません。
   - 「Create pull request」を押します。
5. 講師のレビューで指摘があれば、同じブランチで直してコミットし、`git push` します。プルリクエストに自動で反映されるので、作り直す必要はありません。
   - 直したら、プルリクエストの画面の右側の「Reviewers」で、講師の名前の横にある矢印が回ったマーク（Re-request review）を押し、**もう一度レビューを依頼します**。押さないと、講師に「直した」ことが伝わりません。
6. 講師が承認（Approve）したら、プルリクエストの画面の「Merge pull request」→「Confirm merge」を押して、自分で `main` に取り込みます。

次の日は、また 1. から始めます。`git pull` で、マージした前の日の変更が手元の `main` に取り込まれます。

> 前の日のプルリクエストがまだマージされていないと、`main` から作ったブランチには、前の日の作業が入りません。Day1〜12 は、前の日のコードを使わないので、そのまま 1. から始めてかまいません。**Day13〜20 は前の日のコードの続きを作るので、次の「8.2 前の日のレビューを待っているときの始め方」の手順で始めます。**
>
> **7節「チームでの流れ」の `day00` がまだマージされていない間は、Day1 以降も `main` からは作りません。** `main` に `.gitignore` がなく、コミットしてはいけないファイルが混ざるからです。8.2 の手順の「Day12」を「Day0」、`day12` を `day00`、「Day13」と `day13` をその日の番号に読み替えて、`day00` からブランチを作ってください。

### 8.2 前の日のレビューを待っているときの始め方

講師のレビューが次の日の朝までに終わらなくても、作業は進められます。`main` の代わりに、**前の日のブランチから** その日のブランチを作ります。ここでは、Day12 のレビューを待ちながら Day13 を始める場合で説明します。コマンドは、すべて `training` フォルダで実行します。

**① 始める**

`day12` の作業を全部コミットして、プッシュしてあることを確かめてから、`day12` から `day13` を作ります。

```
git switch day12
git status
git push
git switch -c day13
```

`git status` で `nothing to commit, working tree clean` と出れば、コミットし忘れはありません。

**② 提出する**

1. いつもどおり、`git push -u origin day13` でプッシュし、プルリクエストを作る画面を開きます。
2. Day12 のプルリクエストが、もうマージされたかを確かめます。
   - **まだマージされていない**：画面の上の **`base:` を `main` から `day12` に変えます**。`main` のままだと、Day12 の変更も一緒に表示され、講師がどこを見ればよいか分からなくなります。本文のいちばん上には、「Day12 のプルリクエスト（#番号）の続きです。先に Day12 を見てください」と書きます。
   - **もうマージされた**：`base:` は `main` のままにします。
3. 8.1「毎日の提出の流れ」と同じように、「Reviewers」で **講師をレビュアーに選んで** から、プルリクエストを作ります。

**③ Day12 に指摘があったら、`day12` で直し、`day13` に取り込む**

`day13` を提出する前でも、あとでも、同じ手順です。今の作業をコミットしてから、`day12` に移ります。

```
git switch day12
```

ファイルを直して、`git add` と `git commit` でコミットします。コミットしたら、GitHubに送り、`day13` に戻って取り込みます。

```
git push
git switch day13
git merge --no-edit day12
```

`--no-edit` は、取り込みのコミットのメッセージを、Git が用意した文のままにする指定です。付けないと、メッセージを編集する画面が開くことがあります。

`day13` を一度でもプッシュしていたら、続けて `git push` を実行します。まだなら、②で提出するときに一緒に送られるので、ここでは何もしません。

`day13` から `day14` も作っていたら、`day14` に移って `git merge --no-edit day13` を実行します。**土台にしたブランチが変わったら、そのあとの日のブランチにも、古い日から順に取り込みます。** Day13 に指摘がなくても必要です。

最後に、Day12 のプルリクエストの画面で「Re-request review」を押し、**もう一度レビューを依頼します**（8.1 の 5. と同じです）。

`git merge` で `CONFLICT` と表示されたら、Day12 で直したところと、Day13 で変えたところが重なっています。直し方が分からなければ、そのまま講師に相談してください。

**④ マージは、必ず古い日から**

1. Day12 が承認されたら、Day12 のプルリクエストを `main` にマージします。ボタンは、8.1 と同じ **「Merge pull request」** を使います。「Squash and merge」や「Rebase and merge」と表示されていたら、ボタンの横の ▼ で「Create a merge commit」を選びます（ほかの2つでは Day12 のコミットが作り直されるので、Day13 のプルリクエストに Day12 の変更がもう一度出てきます）。
2. Day13 のプルリクエストを開き、タイトルの下の「… wants to merge … into `day12`」を見ます。**`day12` のままなら、タイトルの横の「Edit」を押して、`base:` を `main` に変えます。** 変えずにマージすると、Day13 の作業が `main` ではなく `day12` に入ってしまいます（Day12 のマージのあとに `day12` ブランチを消した場合は、自動で `main` に変わります）。
3. Day13 が承認されたら、マージします。

前の日までのプルリクエストが全部 `main` に入ったら、次の日からは、8.1「毎日の提出の流れ」の 1. のとおり、`main` からブランチを作ります。

> レビュー待ちのプルリクエストが **2つ** たまったら、3つ目を作る前に、講師に「どの日まで見てもらえそうか」を確かめてください。古い日の指摘が大きいと、あとの日を全部直すことになるからです。

## 9. コミットメッセージの書き方

コミットメッセージは、あとから履歴を見た人（未来の自分を含む）のために書きます。

- 1行目に「何をしたか」を短く書く（例：`ToDo一覧画面に検索フォームを追加`）
- 「修正」「変更」「いろいろ」だけのメッセージは避ける
- 1つのコミットには1つの目的の変更だけを入れる

## 10. 困ったときのコマンド

| やりたいこと | コマンド |
|---|---|
| 今の状態を知りたい | `git status` |
| まだコミットしていない変更を確認したい | `git diff` |
| まだコミットしていないファイルの変更を取り消したい | `git restore ファイル名` |
| addしたけど、やっぱり次のコミットに入れたくない | `git restore --staged ファイル名` |
| 履歴を見たい | `git log --oneline` |
| 今どのブランチにいるか知りたい | `git branch` |

`git reset --hard` や `git push --force` は、履歴やほかの人の変更を消してしまうことがあります。**意味が分からないうちは使わず、講師に相談してください。**

### `'origin' does not appear to be a git repository` と表示されたとき

`git push -u origin ブランチ名` などで、次のように表示されることがあります。

```
fatal: 'origin' does not appear to be a git repository
fatal: Could not read from remote repository.
```

**原因**：今いるフォルダのリポジトリに、`origin`（GitHub側のリポジトリの場所）が登録されていません。このカリキュラムでは、`training` ではなく `git-practice` で実行しているときに起きます。`git-practice` で `git pull` を実行したときは、代わりに `There is no tracking information for the current branch.` と、`git push` だけを実行したときは `fatal: No configured push destination.` と表示されます。原因と対処は同じです。

**対処**：`git-practice` に `origin` を登録する必要はありません。エラーのメッセージに `git remote add …` と案内が出ることがありますが、実行しないでください。`training` フォルダに移動して（Macは `cd ~/work/training`）、`origin` があることを確かめてから、やり直します。

```
cd /d C:\work\training
git remote -v
```

`training` フォルダがなければ、5.4「リポジトリをcloneする」がまだ終わっていません。5節「提出用のリポジトリを用意する」に戻って、順に進めてください。

### 間違えて `git-practice` に `origin` を登録したとき

`git-practice` で `git remote add origin …` を実行して、`training` のURLを登録してしまったときは、登録を外します。`git-practice` フォルダに移動して（Macは `cd ~/work/git-practice`）、次を実行します。

```
cd /d C:\work\git-practice
git remote remove origin
git remote -v
```

`git remote -v` で何も表示されなければ、外れています。消えるのは「GitHubのどこにつなぐか」の登録だけで、`git-practice` のファイルやコミットも、GitHubの `training` も消えません。

**`git-practice` からは `git push` しないでください。** 練習用の履歴が、提出用のリポジトリに混ざってしまいます。もう `git push` してしまっていたら、登録を外したうえで、講師に相談してください。

## 完了チェック

次のことができていれば、このページは完了です。

- 演習1〜3（4.2）：`git-practice` で3回以上コミットし、`practice-branch` を作って `main` にマージした
- 5節：提出用のリポジトリ `training` を作り、講師を招待して、`C:\work\training`（Macは `~/work/training`）にcloneした
- 演習4（7節）：`day00` のプルリクエストを講師に承認してもらい、マージして、手元の `main` に `.gitignore` が入った（講師のレビューを待っている間にDay1を始めるときは、8.1「毎日の提出の流れ」の最後の注意を読む）

## 確認問題

1. `git add` と `git commit` はそれぞれ何をするコマンドですか。
2. `main` ブランチに直接コミットせず、ブランチを作って作業するのはなぜですか。
3. パスワードを書いたファイルを間違えてpushしてしまいました。まず何をしますか。

答えは、下の「▶ 答えを見る」をクリックすると表示されます。自分で考えてから開いてください。

<details markdown="1">
<summary>答えを見る（クリックで開く）</summary>

1. `git add` は次のコミットに含めるファイルを選ぶ（ステージする）コマンド、`git commit` は選んだ変更を1つの記録として保存するコマンドです。
2. 作業中の不完全な変更が `main` に入るのを防ぎ、プルリクエストでレビューを受けてから取り込めるようにするためです。複数人が同時に別の作業をしても、互いに邪魔をしません。
3. 自分で消そうとせず、すぐに講師（現場ではリーダー）に報告します。履歴にはパスワードが残っているので、パスワードを変更するなどの対応が必要です。

</details>
