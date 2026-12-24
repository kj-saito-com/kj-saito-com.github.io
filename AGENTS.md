# エージェント向けの作業ガイド

このリポジトリで作業する AI エージェント（Codex・Claude Code など）と、人のレビュアー向けの決まりです。
`CLAUDE.md` はこのファイルを読み込むだけなので、決まりを変えるときはこのファイルを直します。

## このリポジトリ

社内エンジニア教育の教材を GitHub Pages で公開しています。教材ごとに独立した Jekyll サイトです。

| フォルダ | 教材 | 公開 URL |
|---|---|---|
| `java_sql_spring_curriculum/` | Java・SQL・Spring（TERASOLUNA）20日間 | https://kj-saito-com.github.io/java_sql_spring_curriculum/ |
| `algorithms_data_structures/` | アルゴリズムとデータ構造 10日間 | https://kj-saito-com.github.io/algorithms_data_structures/ |
| `object_memory/` | オブジェクトとメモリ 8日間 | https://kj-saito-com.github.io/object_memory/ |
| `engineering_work_basics/` | ITエンジニアの仕事の基礎 全9 Day | https://kj-saito-com.github.io/engineering_work_basics/ |
| `app_runtime/` | Webアプリが動くしくみと調べ方 5日間 | https://kj-saito-com.github.io/app_runtime/ |
| `ai_secretary/` | AI秘書を動かして、仕組みを調べる 導入・全4回・MCP | https://kj-saito-com.github.io/ai_secretary/ |
| `code_design/` | コードの設計とデザインパターン 本編6 Day（TOP と Day 1〜4 まで作成） | 公開停止中 |

設計メモは `docs/` にあります（サイトには公開しません）。作業の前に、関係するものを読んでください。

| ファイル | 中身 |
|---|---|
| `docs/curriculum-map.md` | 教材全体の地図（6つの教材の層・参照の向き・作る順番） |
| `docs/algorithms_data_structures-design.md` | アルゴリズムとデータ構造の設計メモ（全体像・★の決まり・書き方の決まり・次にやること） |
| `docs/object-memory-design.md` | オブジェクトとメモリの設計メモ（構成・各 Day の主演習・作る順番・次にやること） |
| `docs/app-runtime-design.md` | Webアプリが動くしくみと調べ方の設計書（各 Day の問い・観察・到達条件、サンプルとログの仕様、公開の条件） |
| `docs/ai-secretary-curriculum-design.md` | AI秘書を動かして、仕組みを調べるの全編実装仕様（題材と資料・各回の問い・評価・技術構成） |
| `docs/engineering-work-basics-design.md` | ITエンジニアの仕事の基礎の設計メモ（到達目標・題材・各 Day の詳細・評価の決まり・次にやること） |
| `docs/code-design-design.md` | コードの設計とデザインパターンの設計メモ（目指す形・題材・各回の順番・各回の比較・次にやること） |
| `java_sql_spring_curriculum/spec.md` | Java・SQL・Spring の統一仕様と、教材を書くときの決まり（8節「教材を書くときのルール」） |

## 作業の進め方（必ず守る）

- **変更はすべて PR で出す。** main に直接コミットしない。1つの PR は1つの目的にする
- **作業は issue の登録から始める。** 目的・やること・完了の条件を書く。1つの issue に1つの PR とし、PR の説明に `Closes #番号` を書く（マージすると issue が閉じる）
- **作業ごとに worktree（同じリポジトリの、別の作業フォルダ）を分ける。** `script/new-work.sh issueの番号 ブランチ名`（例：`script/new-work.sh 32 chapter-to-section`）で作る。最新の `origin/main` から、`main/`（本体のフォルダ）の隣に `32-chapter-to-section/` ができる。`main/` の中や一時フォルダには作らない
- **`main/` では作業せず、いつも main ブランチのままにする。** 作業は、作った worktree のフォルダで Claude Code・Codex を起動して進める（起動したフォルダの `AGENTS.md` が使われるため）
- **main の `AGENTS.md` が変わったら、作業中の worktree に main を取り込んでから、セッションを始め直す**
- **ほかの人やエージェントの作業に触らない。** ほかの人やエージェントが使っているフォルダでは、ブランチを切り替えたり、コミットを足したりしない。覚えのないコミットや変更を見つけたら、触らずにユーザーに確かめる
- **PR は draft で作る（`gh pr create --draft`）。** draft の間は CI が動かないので、直すたびに push してよい
- **手元のレビューの結果も PR に残す。** draft の間に、手元の確認コマンドとレビュー（`git fetch origin` のあとに `codex review --base origin/main` など）を済ませる。レビューしたコミット・使ったモデル・指摘・対応（直したコミット、または見送った理由）を PR にコメントする
- **手元のレビューは、1つの PR につき2回まで。** P1・P2 は直す。P3 は、直すか、理由を書いて見送る。2回目の指摘を直したあとは、3回目のレビューをせずにユーザーに判断してもらう
- **指摘が片付いたら「Ready for review」（`gh pr ready`）にして、CI を動かす。** そのあとは push のたびに CI が動くので、指摘は手元で全部直して確かめてから、1回で push する
- **マージの前に、最新のコミットで CI が成功していることを確かめる。** draft の間の「skipped」は、確かめたことにならない
- **CI が始まったあとに、同じ教材や確認用のファイルを変えた別の PR が main に入っていたら、main を取り込んで CI を動かし直してからマージする。** マージの直前に `git fetch origin` をして、CI が始まったときの main から何が増えたかを確かめる。main に入ったあとは、サイトの公開だけで、教材の確認は動かないため（ほかに毎月1回動く）
- **マージは、最新のコミットで CI が成功してから、次のとおりに進める。**
  - 次のどれかに当てはまる PR は、ユーザーが「マージして」と言うまでマージしない：教材のページの見た目が変わる、ユーザーが自分で確かめると言った、指摘を見送った、2回目のレビューでも指摘が出た、2回目のレビューのあとにコミットが増えた（main の取り込みも含む）
  - どれにも当てはまらず、最新のコミットのレビューで指摘がなければ、確認を待たずにマージしてよい
- **教材のページの見た目が変わる PR は、マージの前にユーザーがプレビューで確かめる。** 文章・図・CSS・レイアウトなど、公開されるページに出るものを変えたときが当てはまる。エージェントは、worktree のフォルダ・プレビューのコマンド・見てほしいページをユーザーに伝える（使い方は「手元のブラウザで確かめる（プレビュー）」）
- **マージしたら片付ける。** 動かしたままのプレビューも止め、GitHub とローカルのブランチ、worktree を消す
- ユーザーは PR を P1〜P3 の指摘でレビューする。指摘に対応したら、何をどう直したかを PR に書き、CI が通ったことを確かめる
- **コミットメッセージや PR の説明文に、Claude のセッションへのリンク（`claude.ai/code/session_…` の行）を入れない。** 公開リポジトリに残るため
- **手元の絶対パス（ユーザー名の入ったホームフォルダなど）を、PR・issue・コメント・コミットメッセージ・ファイルに書かない。** プレビューの手順などでは、`cd 32-chapter-to-section` のように、worktree のフォルダ名だけを書く。公開リポジトリに残り、直しても編集履歴から見えるため（会話の画面でユーザーに伝えるときは、絶対パスでよい）
- 文章はすべて日本語。対象は「Java の基礎研修を終えた新人〜若手」。新人が手を止めない細かさで書き、初めて出てくる用語には一言説明を付ける（「ITエンジニアの仕事の基礎」だけは、Java の研修も前提にしない）
- **「章」は Day、「節」は各ページの「## 1.」などの見出しを指す。** 「## 4.」の見出しを「4章」と書かない（Day 4 と紛らわしいため）
- **節を指すときは、番号に見出しの名前を添える。** 番号だけだと、あとで番号が変わったときに、どこを指していたか分からなくなるため
  - 同じページ：`4節「実装の落とし穴：隠れたループ」`、ほかの Day：`Day 2 の4節「連結リスト（LinkedList）」`、ほかのページ：`「開発環境の準備」の2節「コマンドでJavaを使えるようにする」`
  - 見出しが長いときは、どの節か分かる範囲で短くしてよい。同じ段落や手順の中の2回目からは、番号だけでよい
- 教材は Windows 前提。Mac は読み替えで困らない程度に対応する

## アルゴリズムとデータ構造（`algorithms_data_structures/`）

### 構成
- `_data/curriculum.yml`：Day の一覧。`core: true`（★重点 Day）、`ready: false`（準備中。リンクしない）、`core_sections`（通常 Day の★の節。`name`・`why`・`exercise`）、`uses`。短縮ルートの表と各 Day 冒頭の表示はここから作る
- `index.md`（TOP）・`basics.md`（アルゴリズムとデータ構造とは）・`guide.md`（進め方）・`setup.md`（演習の準備）
- `dayN.md` と `answers/dayN.md`：各 Day の問題ページと解答例
- `exercises/`（雛形と JUnit 6・Java 21）と `solutions/`（完成版）：Maven プロジェクト。サイトには公開しない。記録ファイルは `exercises/notes/dayN.md`
- `_tools/`：図（SVG）を作る Python。`svgkit.py` が部品、`overview.py`・`dayN.py` が図、`figures.py` がまとめて作る。`assets/figures/` の SVG は手で書き換えない

### 各 Day ページの型
この日の要点 → 動作原理 → 実装の落とし穴 → 計算時間（実測）→ トピック：エンティティを入れるときの落とし穴（Day 9 以外は★。本編の最後に、番号を付けない見出しで置く）→ 他の言語では（JS・Python）→ 演習 → 完了チェック → まとめ図

### 書き方の決まり（レビューで決めたこと）
- 計算量はコードから見積もり、実測は「見積もりと合っているか」を確かめるために使う。倍率だけで決めない
- 別々に増える量は別の文字にする（注文 m 件・会員 n 件なら O(m × n)）
- 計算量を問う問題では、コレクションの実装型（`ArrayList` / `LinkedList` など）を明記する
- 計算量はデータ構造の実装ごとに書き分ける（例：`Iterator.remove` は `LinkedList` では O(1)、`ArrayList` では後ろがずれる）
- 「ならして O(1)」と書くのは、容量がいっぱいになったら一定の倍率で大きくする配列への、末尾・両端への追加だけ（`ArrayList` の `add(x)`（約1.5倍）、`ArrayDeque` の `push`・`offer`）。容量を一定の個数ずつ増やす作りなら、ならしても O(n)。途中への挿入（`add(i, x)`）は後ろの要素をずらすので O(n)。取り出し（`ArrayDeque` の `pop`・`poll`、`ArrayList` の末尾の削除）は O(1)
- 添字と「先頭から何個目」を区別する（添字3＝先頭から4つ目）
- 業務の例はエンティティ（`OrderEntity` など）を入れた形で書く。`Map` の作例では、キーが一意かどうかの前提を書く
- 参照のしくみ・シャローコピー／ディープコピーの詳しい説明はこの教材では扱わない（「オブジェクトとメモリ」へ回す）。要点を一言書くだけにする
- 解答例のコードも、本文で注意している書き方を避ける
- 課題の要件はテストで直接確かめる。速さのテストは、雛形がどのパソコンでも確実に遅くなる件数にする
- テストの失敗メッセージに書くコードのヒントは、そのまま正しく動く式にする
- メソッドの約束（`null` を受け付けない、など）は、問題文・Javadoc・雛形・テストでそろえる
- 計測は測りたい処理だけを測る。1回動かすと入力が変わる処理は `DoublingRunner.runFresh`

### 図
- Java・SQL・Spring の図も、同じ部品と決まりで作る（`java_sql_spring_curriculum/_tools/`。`phaseN.py` が図。色の意味は、そのフォルダの `svgkit.py` の先頭に書いてある）
- 色の意味：灰＝入力、紫＝データ構造（入れ物）、緑（teal）＝格納された要素、点線のオレンジ（coral）＝注意点・落とし穴、琥珀＝今見ている1か所
- 文字の縦位置は `dominant-baseline` ではなく `dy="0.35em"`（Safari 対策）
- `{% include figure.html ... %}` の `alt` にダブルクォート（`\"`）は使えない（Liquid でエスケープできない）

### 演習と CI
- 雛形は、演習で書く・直す部分のテストだけが赤になる。演習を増やしたら `.github/algorithms-check/expected-exercise-failures.txt` にも足す
- 解答例のコードブロックには `<!-- code-check: path -->`（完成版と一致を確かめる）か `<!-- code-check: skip … -->` の印を付ける
- 計測の演習（`ExerciseNMain`）を増やしたら、`.github/workflows/algorithms-check.yml` の実行一覧にも足す
- 新しいページや図を足したら、`.github/workflows/pages-build-check.yml` の確認にも足す

## オブジェクトとメモリ（`object_memory/`）

構成・書き方・図・演習と CI の決まりは、上の「アルゴリズムとデータ構造」と同じです。違うところだけを書きます。

- **各 Day ページの型**：この日の要点 → 悪いコードと予想 → 動かす → 矢印の図 → 仕組み → 直す → フレームワークでは → 他の言語では（JS・Python）→ 演習 → 完了チェック → まとめ図（「エンティティを入れるときの落とし穴」のトピックは置かない）
- **予想が先**：悪いコードを見せたら、動かす前に、予想とその理由を記録ファイルに書いてもらう。結果や図を先に見せない。冒頭の「この日の要点」と「この日のゴール」にも、予想の答えを書かない。予想が外れていても完了にする
- **予想の答えは折りたたむ**：折りたたむ（`<details markdown="1">`）のは、次の2つを両方とも満たすものだけ。(1) 動かして確かめる予想の、答えになっている（実行結果と、答えが描いてある図・説明）。(2) 予想を書いているときに、同じ画面に見える（上の折りたたみを閉じたときの並びで考える）。実例の紹介・仕組み・直し方の説明は折りたたまない
  - `<summary>` は文字だけにし、いつ開くか・何が出るかを書く。答えは書かない
  - `<details>` の中に、見出し（h2・h3）と、別の `<details>` を置かない
  - 折りたたみを閉じたときに、予想を書く場所と同じ画面に見える文と見出しにも、予想の答えを書かない
- **毎回同じように失敗する**：演習の悪いコードは、タイミングや環境で結果が変わらない形にする（例外は Day 6 の `ThreadMain`。結果が毎回変わることを観察するもので、回数は完了の条件にしない）
- **図**：変数と入れ物（紫）から実体（緑）へ、参照の矢印を引く。`int` などの値は灰の箱に直接書く。読み方は `guide.md` の「図の読み方」にある
- **ファイルの違い**：`basics.md` はない。Java のパッケージは `com.example.objmem.dayN`
- **CI**：雛形で失敗するはずのテストは `.github/object-memory-check/expected-exercise-failures.txt`、ワークフローは `object-memory-check.yml`。確かめるスクリプトは `.github/algorithms-check/` のものを共用する。問題ページに実行結果を載せたら、ワークフローで同じ結果になることも確かめる

## ITエンジニアの仕事の基礎（`engineering_work_basics/`）

- **対象**：新人〜若手。Java・SQL・ほかの教材の受講歴は前提にしない。技術の教材とは、本文で参照し合わない
- **構成**：`index.md`（TOP。舞台・登場人物・進め方も書く）、`dayN.md`（題材・答えの例・見る観点）、`teacher/dayN.md`（講師用の手引き）。回答例のページ（`answers/`）は作らず、答えの例と見る観点は `dayN.md` の折りたたみに置く。Java の演習・★重点・短縮ルートはない
- **講師用の手引き**：講師が見る点・つまずき・教え直し・受け手役のカードを書く。ほかの教材の解答例と同じように、`_data/curriculum.yml` の `teacher` に書き、タブ・左のメニュー・TOP の一覧の「講師用」から開けるようにする。題材の答えが入るので、「前へ・次へ」と本文からはリンクせず、手引きの冒頭に注意を書く
- **時間と名前**：全9 Day。Day 1〜8 は30分、Day 9（最終課題）は75分。決めたことは、設計メモの15節「9 Day・通常30分への改修方針（決定）」にある。ページの題名（`title` と `#` の見出し）と、`_data/curriculum.yml` の `short`・`title` は、同じ名前にする
- **ページの型**：この日の要点・ゴール → 場面を読む → 書く →（質問する Day は、聞いて書き上げる）→ 渡して、直す → 完了チェック → まとめ → このあとの話（要る Day だけ。導入だけを置く）→ もっと知りたい人へ。ページは場面の時刻の順に並べ、書いたものより後の出来事は、まとめのあとに置く（次の Day に要ることは、次の Day の場面にも書く）。解答例は、1つの折りたたみ「解答例と考え方」にまとめる。相手に渡すことと、直すことは1つの節にまとめ、同じものを二度振り返らせない（直した理由も書かせない）。1 Day は、1つの場面と1つの主練習にし、別の題材でもう一周しない。場面と時系列は、設計メモの6節「題材」・8節「各 Day の詳細」・15節にある。研修で使ったあとに見直す
- **もっと知りたい人へ**：主練習から外した事例のうち、独立して読めるものを、ページ末尾に折りたたみで置く。続きが気になる読み物にする：言いかけてやめる・打って消すなどの迷いから入り、そうしたら誰が困るかを見せ、相手の反応で終える。その対応を選ぶ理由は、解説の箇条書きにせず、話の中で分かるように書く。大げさな事件は起こさない。30分の配分と完了チェックには入れない。主練習と差し替えて使う類例は、講師用の手引きに置く
- **参考書ではなく、話として読めるようにする**：本文も、新人の迷い・思い違い・気づきで進める。新人を初めから上手にしない（打って消す、分かったつもりだったと気づく）。学びは、教材が解説する前に、相手の反応や新人の気づきで見せる。解答例も、新人がそこにたどり着くまでの話にし、比べるところは最後に短く置く。まとめは、ナレーションの目線で（新人の心の声にせず、外から見て）、その日の初めと何が変わったかから入る。表情・しぐさや、場面をつなぐだけの描写は足さない。冒頭の「この日の要点」と「この日のゴール」は残す。前の Day で覚えたことは、次の Day の新人の行動に出す
- **場面から書く**：図の種類を教える都合で、登場人物に質問させない。「何をしたい人が、何が分からなくて、誰に聞くのか」「答えを受けて何を判断するのか」が読める、短い会話と行動にする。考え方は、手が止まったあと、要る場面の直前に出す。Day をまたいで、時系列・登場人物・システムの動きを食い違わせない。場所や話す相手が変わったら、見出しか地の文で書く。会話は `<div class="talk" markdown="1">` の中に、「話す人」と「: 台詞」を並べる
- **違いは受講者が見つける**：論点（誰が・何を、など）を教材が先に指定しない。まず思い浮かべたものを描いてもらい、手が止まった人にだけ、手がかりや枠を折りたたみで渡す
- **先に書いてから開く**：「先に書く」の囲み（`callout write-first`）のあとに、答えや相手の図を `<details markdown="1">` で置く
  - `<summary>` は文字だけにし、いつ開くか・何が出るかを書く。答えは書かない
  - `<details>` の中に、見出し（h2・h3。ページの目次に出てしまう）と、別の `<details>` を置かない
  - 要点・まとめ図・言葉チェックなど、開く前に見えるところに、題材の答えを書かない
- **図の色と形**：人・役割＝紫の角の丸い箱、もの＝緑（teal）の四角い箱、すること＝灰の四角い箱（流れ図では、誰がするかを横の段で表す。1つの段に1人とし、同じ人がすることは同じ段に並べる）、未確認＝オレンジ（coral）の点線と「？ 未確認」の文字、つながらないと確かめたところ＝途中で止めた線と「× 届かない」などの文字、比べて違うところ＝琥珀の太い枠と「違う」の文字。色だけで区別しない
- **矢印**：関係図（人とものが、どうつながっているかを表す図）では、箱とつなげて読める言葉を書く（「通知メールが、上長に、届く」）。矢印がないだけで「つながらない」を表さない。流れ図では「次に進む」だけに使い、分かれ道には条件を書く。1枚の図に混ぜない
- **図の読み方は、その図を最初に使う直前に、読むのに要る分だけ書く**
- **図の幅は 400px**（スマートフォンでも文字が読めるように）。図のすぐ下に、同じ内容を文でも書き、図が見られない人も同じ問いに取り組めるようにする
- **CI**：`pages-build-check.yml` で確かめる。決まりを確かめるスクリプトは `.github/engineering-work-basics-check/check_site.py`。ページや、折りたたみの中にだけ置く図を増やしたら、このスクリプトの一覧にも足す

## Webアプリが動くしくみと調べ方（`app_runtime/`）

設計は `docs/app-runtime-design.md` に従う。

- **対象**：Web アプリを初めて引き継ぐ人。特定の言語・Docker・開発者ツール・ほかの教材の受講歴は前提にしない
- **ファイル**：`index.md`（TOP・進め方）、`setup.md`（演習の準備）、`logs.md`（記録の読み方。参照用）、`dayN.md` と `answers/dayN.md`。演習のアプリは `exercises/`（サイトには公開しない）、記録ファイルは `exercises/notes/dayN.md`。`notes/day1.md` は調査メモで、Day 5 でも使う
- **呼び名**：人は「佐藤さん」など、インスタンスは A・B（人を A・B と呼ばない）。「リクエスト ID」と「セッション ID」を、ただの「ID」で混ぜない
- **先に書く**：`callout important` の「先に書く」のあとに、答えと答えの図を `<details markdown="1">` で置く。`<summary>` は文字だけにし、答えを書かない。中に見出し（h2・h3）と別の `<details>` を置かない
- **動かせない人の経路**：演習のたびに、「アプリを動かせないとき」の折りたたみに、同じ問いに答えられる記録を置く
- **ログ**：教材に載せるログは、実際に動かして取る。コードブロックは ```` ```text ```` で書く（長い行を折り返して、右端の結果が隠れないようにする）。前の行に `<!-- log-check: 条件 インスタンス -->` を付けると、CI が実行結果と比べる（時刻・ID・プロセスの番号は除く）。Cookie・パスワード・セッション ID の値は、ログにも教材にも書かない
- **再現**：時刻やアクセス順の偶然に頼らない。Day 5 は、同じ入口 URL・同じ振り分けで、保存先だけを変えて比べる
- **図の色**：灰＝ブラウザ、緑（teal）＝動いているもの、紫＝置いてあるデータ、点線のオレンジ（coral）＝見つからない・届かないところ、琥珀＝強調したい1か所。色だけで区別しない
- **CI**：アプリと、Day 4・5 の環境は `app-runtime-check.yml`、サイトは `pages-build-check.yml` と `.github/app-runtime-check/check_site.py`。Day を足したら、このスクリプトの `DAYS`（折りたたみの中にだけ置く図も書く）と、`_tools/figures.py` の `DAYS` に足す

## AI秘書を動かして、仕組みを調べる（`ai_secretary/`）

設計は `docs/ai-secretary-curriculum-design.md` に従う（#196 は凍結した旧案なので使わない）。

- **対象**：既存のコードを読める新人・若手。Python や AI 開発の経験は前提にしない。Python の穴埋めや実装課題は置かず、受講者は、条件を選ぶ・結果を予想する・記録を確かめる・根拠を説明する。短いコード・検索ワード・AI への質問例は、各回の「Tips」に置く
- **題材**：土曜のボードゲーム会。資料（4通の連絡）は `_data/documents.json`、ページに出す実行記録は `_data/records.yml`、モデルへの指示は `_data/prompt.json`。人と時刻は、設計メモの「共通の題材とデータ」と食い違わせない
- **教材用の再現**：公開版の記録は固定の例で、`_includes/record.html` で出すと「教材用の再現」の印が付く。画面に出たもの（質問・回答・引用元）と、裏で使ったもの（検索対象・検索結果・モデルに渡した資料）を分けて見せる
- **選んでから開く**：問いは `_includes/choice.html`、説明を書く欄は `_includes/memo.html`。答えは `<details markdown="1" data-after="問いのid">` に置き、選ぶ・書くまで開けない（`assets/js/lab.js`。JavaScript がないときは開ける）。`<summary>` は文字だけにし、答えを書かない。中に見出し（h2・h3）と別の `<details>` を置かない
- **回の名前**：「導入」「第1回」〜「第4回」「MCP」。`_data/curriculum.yml` の `label` に書く
- **ローカル版**：`ai_secretary/app/`（Python・FastAPI。サイトには公開しない）。資料とモデルへの指示は、公開版と同じ `_data` を読む。標準は Ollama（`qwen3.5:4b`）で、OpenAI API は `--provider openai` を明示したときだけ使う。つながらなくても、もう一方へ自動で切り替えない。API キーはサーバーの環境変数だけで扱い、画面・記録・教材に出さない。実行記録には、実際の検索結果・送った文章・モデルの出力をそのまま出す（教材の例に置き換えない）
- **テスト**：`ai-secretary-check.yml`。モデルの応答は固定（`FixedClient`）。公開版の記録（`_data/records.yml`）とローカル版の検索の結果が同じことと、Tips に載せたコードがアプリのコードと同じことも確かめる。実際のモデルでの確認は手元で行い、PR に版・モデル名・条件を書く
- **教材用の操作画面**：第2回からは、秘書アプリの画面を `_includes/lab-N.html` と `lab.js` の `sims` で再現する。状態はこのブラウザの localStorage にだけ置き、「演習開始状態に戻す」で最初に戻せる。JavaScript がないときは、操作の部分を隠し、記録を順に読めるようにする
- **操作と権限（第3回〜）**：モデルは変更案を返すだけで、保存しない。保存は、画面にだけ渡した合言葉で主催者の確定を確かめてから、アプリが行う。操作のたびに、操作履歴（`operations` 表。公開版は `_data/operations.yml`）に、誰が・何を・結果・保存されている値を残す。あとから届く資料は `arrives_late: true` にし、索引に入っている記録でだけ並べる
- **オーケストレーション（第4回）**：分かれ道と止まる所はアプリ（`orchestrate.py`）が決め、モデルは頼みごとから条件と変更後の時刻を取り出すだけ。公開版の記録（`_data/runs.yml`）は、ローカル版の処理と同じ段階になることをテストで確かめる
- **MCP**：ローカル版の `mcp_server.py` は、ツールを読むもの（`get_schedule`）だけ出し、保存先を読み取り専用（`mode=ro`）で開く。公開版のやりとり（`_data/mcp.yml`）は、`mcp_check.py` で取った実際のやりとりで、ローカル版のサーバーと同じ中身になることをテストで確かめる
- **第3回の操作画面はタブごと**：確定した予定・変更案・操作履歴を1つにまとめて、タブの sessionStorage に置く（`assets/js/day3-sim.js`）。同じタブで再読み込みすると戻り、ほかのタブの操作やリセットとは混ざらない。「演習開始状態に戻す」で消す問い・欄（`data-resets`）も、`data-scope="tab"` でそのタブに置く。確定のときに書き込めなければ保存失敗として扱う。テストは `.github/ai-secretary-check/test_day3_sim.js`（`node --test`。`ai-secretary-check.yml` で動かす）
- **CI**：`pages-build-check.yml` と `.github/ai-secretary-check/check_site.py`。ページの記録の「送った文章」がアプリの作る文章と同じかは `check_prompts.py` で確かめる。答えになる文を、折りたたみの外に出していないかは、スクリプトの `SPOILERS` に足して確かめる

## コードの設計とデザインパターン（`code_design/`）

設計は `docs/code-design-design.md` に従う。公開は停止中で、再開はユーザーが決める。

- **対象と形**：Java の基礎研修を終えた新人・若手。コードを読んで判断する教材で、環境構築と実装の演習は、受講の必須手順にしない
- **ファイル**：`index.md`（TOP）、`dayN.md`（解答例もこのページの折りたたみに置き、`answers/` は作らない）、`_data/curriculum.yml`（Day の一覧。まだない Day は `ready: false`）。比較のコードは `examples/dayN/`（Java 21。サイトには公開しない）に、段階ごとにそのまま動く一式を置く
- **ページの型**：この日の要点・ゴール → 最初にあるもの → 依頼 → 2つの形を読み比べる → 問い → パターンの名前 → 元の形で十分な条件 → 完了チェックとまとめ
- **比較は公平に**：比べる相手は、現場で素直に書いた形。パターンを見せるための要件や不具合を足さない。データの変更や共通メソッドで済む例も見せ、直す場所の差は、そのまま書く
- **名前はあとで**：パターンの名前は、比べたあとの節で初めて出す。題名・要点・見出し（ページの目次に並ぶ）・メニュー・折りたたみの中にも出さない（TOP の「この教材で扱うパターンと、扱わないパターン」は除く）
- **先に書いてから開く**：問いの答えは `<details markdown="1">` に置く。`<summary>` は文字だけにし、答えを書かない。中に見出し（h2・h3）と別の `<details>` を置かない。変更後のコードと、直す場所の表も、折りたたみの中に置く
- **本文のコード**：`examples/` から取り出し、前の行に `<!-- code-check: examples/dayN/…/X.java -->` を付ける（メソッドだけを載せるときは、左に詰めてよい）。コメントは行の上に書く。2つの形で、同じ処理には同じコメントを付ける
- **CI**：比較のコードと本文の一致は `code-design-check.yml`、ページは `pages-build-check.yml` と `check_site.py`（どちらのスクリプトも `.github/code-design-check/`）。比較のコードは、両方の形の一致だけでなく、仕様から決めた期待値でも確かめる。Day を足したら、`check_site.py` の `DAYS` と `check_examples.py` にも足す

## 手元で確かめるコマンド

どれもリポジトリ直下で、上から順に実行できます。bash 用の書き方です（Windows では Git Bash で実行します。`|| true` と行末の `\` はコマンドプロンプトでは使えません）。

```
# 完成版のテスト
mvn -B -f algorithms_data_structures/solutions/pom.xml verify

# 雛形：想定したテストだけが失敗するか（雛形の mvn test は失敗するので、結果は Surefire の XML で確かめる）
# clean で前回の XML を消し、コンパイルまで成功したときだけ、テストと判定に進む（&& でつなぐ）。
# Maven が起動できない・コンパイルに失敗したなど準備の段階で失敗したら、ここで止まる（前回の XML で OK にならない）
mvn -B -f algorithms_data_structures/exercises/pom.xml clean test-compile \
  && { mvn -B -f algorithms_data_structures/exercises/pom.xml test || true; } \
  && python3 .github/algorithms-check/check_exercise_results.py \
       algorithms_data_structures/exercises/target/surefire-reports \
       .github/algorithms-check/expected-exercise-failures.txt

# 共通ファイル・解答例のコードの一致
python3 .github/algorithms-check/check.py

# 図を作り直す／作った結果と同じか
python3 algorithms_data_structures/_tools/figures.py
python3 algorithms_data_structures/_tools/figures.py --check

# Java・SQL・Spring の図
python3 java_sql_spring_curriculum/_tools/figures.py
python3 java_sql_spring_curriculum/_tools/figures.py --check
```

オブジェクトとメモリは、次のとおりです。

```
mvn -B -f object_memory/solutions/pom.xml verify

mvn -B -f object_memory/exercises/pom.xml clean test-compile \
  && { mvn -B -f object_memory/exercises/pom.xml test || true; } \
  && python3 .github/algorithms-check/check_exercise_results.py \
       object_memory/exercises/target/surefire-reports \
       .github/object-memory-check/expected-exercise-failures.txt

python3 .github/algorithms-check/check.py object_memory

python3 object_memory/_tools/figures.py
python3 object_memory/_tools/figures.py --check
```

ITエンジニアの仕事の基礎は、次のとおりです。ページの確認（`check_site.py`）は、組み立てたサイトが要るので CI で行います。

```
python3 engineering_work_basics/_tools/figures.py
python3 engineering_work_basics/_tools/figures.py --check
```

Webアプリが動くしくみと調べ方は、次のとおりです。1行目と2行目は、初めてのときだけ実行します。`check_day4.py` と `check_day5.py` は Docker が要り、ポート 8090 と、Compose のプロジェクト名 `bihin-day4`・`bihin-day5` を使うので、同時にも、ほかの worktree と一緒にも動かせません。

```
python3 -m venv app_runtime/exercises/.venv
app_runtime/exercises/.venv/bin/python -m pip install -r app_runtime/exercises/requirements.txt   # Windows の Git Bash では .venv/Scripts/python
(cd app_runtime/exercises && .venv/bin/python -m unittest discover tests)
python3 app_runtime/exercises/tests/check_day4.py
python3 app_runtime/exercises/tests/check_day5.py

python3 app_runtime/_tools/figures.py
python3 app_runtime/_tools/figures.py --check
```

AI秘書を動かして、仕組みを調べるのローカル版は、次のとおりです。1行目と2行目は、初めてのときだけ実行します。実際のモデルで確かめるときは、Ollama を動かして `qwen3.5:4b` を入れておき、`start.py` で起動します。

```
python3 -m venv ai_secretary/app/.venv
ai_secretary/app/.venv/bin/python -m pip install -r ai_secretary/app/requirements.txt   # Windows の Git Bash では .venv/Scripts/python
(cd ai_secretary/app && .venv/bin/python -m unittest discover tests)
```

コードの設計とデザインパターンは、次のとおりです。`check_examples.py` には JDK 21 が要ります。ページの確認（`check_site.py`）は、組み立てたサイトが要るので CI で行います。

```
python3 .github/code-design-check/check_examples.py
python3 .github/code-design-check/check_code.py
```

Jekyll の本番どおりのビルドは GitHub Actions（`pages-build-check.yml`）で確かめます。手元に Ruby がなくてもかまいません。

## 手元のブラウザで確かめる（プレビュー）

Docker を起動しておき、見たい worktree のフォルダで実行します。

```
# 1つの教材だけ（早く終わる。ふだんはこちら）
python3 script/preview.py algorithms_data_structures

# トップページとすべての教材（教材の間のリンクや、トップページを確かめるとき）
python3 script/preview.py
```

- 本番と同じイメージ（`jekyll-build-pages`）で組み立て、表示された URL（`http://localhost:4000/` など）で開けるようにする。初回はイメージの取得に時間がかかる
- 表示されるのは、スクリプトを置いてあるフォルダの内容。コミットしていない変更も入る。どのフォルダ・ブランチかは、起動したときに表示される
- 直したら Ctrl+C で止めて、もう一度実行する
- ポートは 4000 から順に空いている番号を使うので、別の worktree と同時に動かせる。番号を決めるときは、最後に `4100` のように書く
- 組み立てた結果は一時フォルダに置き、止めると消える。リポジトリの中には何も作らない
- 本番の URL を直接書いたリンク（「教材一覧」など）も、プレビューの中で開く（1つの教材だけのときは、トップページとほかの教材は開けない）
- 公開してはいけないファイルが入っていないかなどの確認は、これまでどおり CI で行う
