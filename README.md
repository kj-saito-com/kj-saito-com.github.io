# kj-saito-com.github.io

社内エンジニア教育の教材を公開している GitHub Pages のリポジトリです。

> このファイルは、サイトのトップページ（<https://kj-saito-com.github.io/>）にもそのまま表示されます。

## 公開している教材

| 教材 | URL | 内容 |
|---|---|---|
| [Java・SQL・Spring（TERASOLUNA）学習カリキュラム](https://kj-saito-com.github.io/java_sql_spring_curriculum/) | <https://kj-saito-com.github.io/java_sql_spring_curriculum/> | Java の基礎研修を終えた新人〜若手向けの20日間の教材。Java（Day1〜5）、SQL（Day6〜10）、TERASOLUNA での Web アプリ開発（Day11〜19）と総合テスト・レビュー（Day20）。修了後は [発展A アカウント登録](https://kj-saito-com.github.io/java_sql_spring_curriculum/phase3/account)・[発展B 期限日](https://kj-saito-com.github.io/java_sql_spring_curriculum/phase3/deadline) に取り組めます |
| [アルゴリズムとデータ構造](https://kj-saito-com.github.io/algorithms_data_structures/) | <https://kj-saito-com.github.io/algorithms_data_structures/> | Java の基礎研修を終えた新人〜若手向けの10日間の教材。計算量、配列・リスト・ハッシュ・木などの仕組み、業務コードの性能改善 |
| [オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/) | <https://kj-saito-com.github.io/object_memory/> | Java の基礎研修を終えた新人〜若手向けの8日間の教材。参照・同一性・複製・生成・共有・寿命を、矢印の図で追う |
| [ITエンジニアの仕事の基礎](https://kj-saito-com.github.io/engineering_work_basics/) | <https://kj-saito-com.github.io/engineering_work_basics/> | 新人〜若手向けの全9回の教材（Java などの受講歴は不要）。仕事の話を受け取り、まとめ、図と会話で相手と認識をそろえて、次に渡す |
| [Webアプリが動くしくみと調べ方](https://kj-saito-com.github.io/app_runtime/) | <https://kj-saito-com.github.io/app_runtime/> | Web アプリを初めて引き継ぐ人向けの5日間の教材（使ったことのある言語は問わない）。小さなアプリを動かし、通信の記録とログを読んで、「手元では動くのに、本番ではログイン画面に戻る」理由を突き止める |
| [AI秘書を動かして、仕組みを調べる](https://kj-saito-com.github.io/ai_secretary/) | <https://kj-saito-com.github.io/ai_secretary/> | コードを読める新人〜若手向けの教材（Python や AI 開発の経験は不要）。友人とのボードゲーム会を題材に、AI 秘書が参照した資料・保存した値・操作の履歴を開いて、答えや操作の根拠を説明する。導入・第1回（RAG・ハルシネーション）・第2回（Memory と State）・第3回（操作と権限・間接プロンプトインジェクション）・第4回（オーケストレーション）・MCP の実演。希望者は、手元で Ollama を使うローカル版も動かせる |

カリキュラムの決まりごと（使う技術とバージョン、作る ToDo アプリの仕様）は、[カリキュラム統一仕様](https://kj-saito-com.github.io/java_sql_spring_curriculum/spec) にまとめています。

## リポジトリの構成

```
.
├── README.md                     このファイル（サイトのトップページ）
├── AGENTS.md  CLAUDE.md          AI エージェント向けの作業の決まり（サイトには公開しない）
├── docs/                         教材の設計メモ（サイトには公開しない）
├── script/                       手元で使うスクリプト（new-work.sh は作業用の worktree を作る。preview.py は手元のブラウザでサイトを確かめる。サイトには公開しない）
├── _config.yml                   トップページの Jekyll 設定
├── java_sql_spring_curriculum/   カリキュラムのサイト（/java_sql_spring_curriculum/ で公開）
│   ├── _config.yml               このサイトの Jekyll 設定（テーマ、公開しないフォルダ）
│   ├── index.md                  カリキュラムのトップページ
│   ├── spec.md                   カリキュラム統一仕様
│   ├── phase0/                   事前準備（開発環境、Git）
│   ├── phase1/  phase2/  phase3/ 各 Day の問題ページと解答例（answers/）
│   └── reference-app/            完成版アプリ（サイトには公開しない。GitHub でソースを見る）
├── algorithms_data_structures/   アルゴリズムとデータ構造のサイト（/algorithms_data_structures/ で公開）
│   ├── _config.yml               このサイトの Jekyll 設定
│   ├── _data/curriculum.yml      Day の一覧（★重点・準備中の印もここで付ける）
│   ├── index.md  setup.md        トップページと、演習の準備
│   ├── dayN.md  answers/dayN.md  各 Day の問題ページと解答例
│   ├── assets/figures/           図（SVG）。_tools/figures.py で作る（手で書き換えない）
│   ├── _tools/                   図を作るスクリプト（サイトには公開しない）
│   ├── exercises/                演習の Java プロジェクト（雛形と JUnit テスト。サイトには公開しない）
│   └── solutions/                演習の完成版（サイトには公開しない）
├── object_memory/                オブジェクトとメモリのサイト（/object_memory/ で公開。フォルダの構成は algorithms_data_structures/ と同じ）
├── engineering_work_basics/      ITエンジニアの仕事の基礎のサイト（/engineering_work_basics/ で公開。Java の演習はない）
│   ├── index.md  dayN.md         トップページと、各 Day のページ（答えの例も、この中の折りたたみに置く）
│   ├── teacher/                  講師用の手引き
│   └── _tools/                   図を作るスクリプト（サイトには公開しない）
├── app_runtime/                  Webアプリが動くしくみと調べ方のサイト（/app_runtime/ で公開）
│   ├── index.md  setup.md  logs.md  トップページ、演習の準備、記録の読み方
│   ├── dayN.md  answers/dayN.md  各 Day の問題ページと解答例
│   ├── _tools/                   図を作るスクリプト（サイトには公開しない）
│   └── exercises/                演習のアプリ（Python＋Flask）と、コンテナの設定（サイトには公開しない）
├── ai_secretary/                 AI秘書を動かして、仕組みを調べるのサイト（/ai_secretary/ で公開）
│   ├── index.md  intro.md        トップページと導入
│   ├── dayN.md  answers/dayN.md  各回の問題ページと、根拠つきの解答例
│   ├── _data/                    題材の資料・教材用の実行記録・問い
│   └── _includes/                実行記録・問い・説明を書く欄の部品
└── .github/
    ├── workflows/                GitHub Actions（デプロイと、教材の確認）
    ├── curriculum-check/         Phase1〜3 の解答例を確かめるスクリプト
    ├── algorithms-check/         演習と解答例を確かめるスクリプト（アルゴリズムとデータ構造、オブジェクトとメモリで共通）
    ├── object-memory-check/      オブジェクトとメモリの演習で、失敗するはずのテストの一覧
    ├── engineering-work-basics-check/  ITエンジニアの仕事の基礎の、組み立てたページを確かめるスクリプト
    ├── app-runtime-check/        Webアプリが動くしくみと調べ方の、組み立てたページを確かめるスクリプト
    ├── ai-secretary-check/       AI秘書を動かして、仕組みを調べるの、組み立てたページを確かめるスクリプト
    └── reference-app-e2e/        完成版アプリを起動して画面を確かめるスクリプト
```

### 完成版アプリ（reference-app）

Phase3 の解答例のコードは、`java_sql_spring_curriculum/reference-app/` の完成版アプリから取っています。

| フォルダ | 中身 |
|---|---|
| `round1/` | 1周目（Day12〜16）の完成形。TERASOLUNA 公式の Todo・セキュリティチュートリアルの範囲 |
| `final/` | 2周目（Day17〜19）まで終えた完成形。Day20 の総合テストでも使う |
| `checkpoints/` | 途中の Day（13〜15、17〜18）の状態を組み立てるための差分と、修了後の発展A・Bの解答例 |
| `day11-spring-basics/` | Day11 の演習（DI と AOP）の完成形 |

詳しくは [reference-app/README.md](https://github.com/kj-saito-com/kj-saito-com.github.io/blob/main/java_sql_spring_curriculum/reference-app/README.md) を見てください。

## 自動で行っていること（GitHub Actions）

| ワークフロー | いつ動くか | 何をするか |
|---|---|---|
| `jekyll-gh-pages.yml` | main に push したとき。手動でも動かせる（`deploy` を選ばなければ、公開しない） | トップページと各教材のサイトをビルドし、AI 向けの学習データを足して、GitHub Pages に公開する。公開したあとに、配信した内容を確かめる。手順は [script/ai_content/README.md](script/ai_content/README.md) |
| `pages-build-check.yml` | PR を作ったとき | 公開と同じ手順でビルドし、公開してはいけないもの（reference-app のソースなど）が含まれていないことを確かめる。ITエンジニアの仕事の基礎と、Webアプリが動くしくみと調べ方は、図とページの決まりもここで確かめる |
| `curriculum-check.yml` | 教材（Phase1〜3）か reference-app を変えた PR と、main への push。ほかに毎月1日 | Phase1 の解答例の Java が Java 21 でコンパイルできること、Phase2 の SQL が PostgreSQL 18 で実行できること、Phase3 の解答例のコードが完成版アプリのその Day の時点のファイルと同じことを確かめる |
| `algorithms-check.yml` | アルゴリズムとデータ構造を変えた PR と、main への push。ほかに毎月1日 | 完成版（solutions）のテストが通ること、演習の雛形では速さのテストだけが失敗すること、解答例のコードが完成版と一致すること、図がスクリプトから作った結果と同じことを確かめる |
| `object-memory-check.yml` | オブジェクトとメモリを変えた PR。ほかに毎月1日 | 完成版（solutions）のテストが通ること、演習の雛形では想定したテストだけが失敗すること、解答例のコードが完成版と一致すること、図がスクリプトから作った結果と同じことを確かめる |
| `app-runtime-check.yml` | Webアプリが動くしくみと調べ方を変えた PR。ほかに毎月1日 | 演習のアプリのテストが Windows と Linux で通ること、Day 4・5 のコンテナの環境で設計どおりの結果になること、ページに載せたログが実行結果と同じことを確かめる |
| `reference-app.yml` | reference-app を変えた PR と、main への push | 完成版アプリと途中の Day の状態をビルド・テストし、Tomcat 11 で起動して画面を通しで操作する |

## 教材を直すときの流れ

1. main からブランチを作り、教材を直す。`python3 script/preview.py` を実行すると、公開する前の見た目を手元のブラウザで確かめられる（Docker が必要）
2. PR を作る（上の確認が自動で動く）
3. レビューして、確認がすべて成功していればマージする。main にマージすると、サイトに自動で公開される

教材の書き方の決まりは、カリキュラム統一仕様の「8. 教材を書くときのルール」を見てください。

## サブサイトを足すとき

このリポジトリでは、1つのリポジトリで複数のサイトを公開できます。新しいサイト（例：`spring_boot_guide`）を足すときは、次のようにします。

1. フォルダを作り、その中に `_config.yml` と `index.md` を置く

   ```yaml
   # spring_boot_guide/_config.yml
   title: Spring Boot Guide
   description: Spring Boot の実践ガイド
   theme: jekyll-theme-midnight
   baseurl: "/spring_boot_guide"
   ```

2. 次の2つのワークフローに、同じビルドの手順を足す
   - `.github/workflows/jekyll-gh-pages.yml`（公開用）：`build` ジョブの、教材のビルドの最後（AI 向けの学習データを作る手順より前）
   - `.github/workflows/pages-build-check.yml`（PR での確認用）：`Build java_sql_spring_curriculum` の後ろ。こちらにも足しておくと、マージする前の PR の段階で、公開と同じ条件でビルドできるか確かめられる

   ```yaml
         - name: Build spring_boot_guide
           uses: actions/jekyll-build-pages@v1
           with:
             source: ./spring_boot_guide
             destination: ./_site/spring_boot_guide
   ```

3. この README の「公開している教材」の表に足す

main にマージすると、`https://kj-saito-com.github.io/spring_boot_guide/` で公開されます。
