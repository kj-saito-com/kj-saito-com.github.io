# AI 向けの目次・Markdown・検索データ

- `discover.py`：Jekyll でビルドしたあとの `_site` と、公開用ワークフロー・トップページ・教材の設定を照らし合わせ、公開する教材とページの一覧を順番どおりに作ります。
- `extract.py`：公開するページの本文から、折りたたみや解答へのリンクなどを除き、節ごとの Markdown にします。
- `export.py`：抽出した本文から、出力するファイルの中身を組み立てます。
- `validate.py`：出力のデータの型・参照・リンク・ハッシュと、除外した文が出ていないことを確かめます。
- `cache.py`：入力が変わっていないページの、変換した結果を使い回します。
- `diff.py`：前回公開した `manifest.json` と比べて、節とページの変更を分類します。
- `__main__.py`：作って書き出す（`build`）、書き出したものを確かめる（`verify`）コマンドです。
- `publish.py`：公開用ワークフローで、前の版の取得（`fetch`）、サイトへの追加（`place`）、配信の確認（`check`）をします。

学習データを作って書き出すのは `build` だけです。通信するのは `publish.py` だけです。リポジトリ直下で実行します（Python 3.9 以上）。

```
python3 -m pip install -r script/ai_content/requirements.txt

# テスト（ビルドした _site は要らない）
python3 -m unittest script.ai_content.tests.test_discover script.ai_content.tests.test_extract script.ai_content.tests.test_export script.ai_content.tests.test_delta script.ai_content.tests.test_publish

# ビルドした _site でも、教材ごとの件数と、全ページの抽出・出力を確かめる
AI_CONTENT_SITE=_site python3 -m unittest script.ai_content.tests.test_discover script.ai_content.tests.test_extract script.ai_content.tests.test_export

# 作って書き出し、確かめる（--out は、まだないか空のフォルダ。_site の中は使えない）
python3 -m script.ai_content build --mode full --scope publish --site _site --out .build/public
python3 -m script.ai_content verify --site _site --out .build/public

# 公開する教材だけを確かめる
python3 -m script.ai_content.discover --site _site --scope publish

# 公開停止中の教材も含めて、PR のビルドの構造を確かめる（件数だけを返す）
python3 -m script.ai_content.discover --site _site --scope preview-check
```

終了コードは、0 が成功、2 が設定・入力の不備、3 が公開範囲・整合性の違反、4 が入出力の失敗です。

教材を足したり減らしたりして件数が変わったら、理由を確かめてから、テストの `BASELINE` を直します。

## 出力するファイル

`C` は教材のフォルダ名、`P` は教材の中のページの名前（`phase2/day8` など）です。

| ファイル | 中身 |
|---|---|
| `llms.txt`、`C/llms.txt` | 教材の一覧、ページの一覧（Markdown への絶対 URL） |
| `C/ai/P.md` | 元ページへのリンクと、公開してよい本文 |
| `C/ai/course.json` | ページ・節・学習目標・演習・完了チェック・phase |
| `C/ai/chunks.jsonl` | 1行に1チャンク（1,200字が目安。表やコードは途中で分けない） |
| `ai/catalog.json` | 教材の一覧と、各ファイルの場所 |
| `ai/manifest.json` | 元のコミット、生成の版、ファイル・ページ・節のハッシュ（自分自身のハッシュは含めない） |

- 同じ入力とコミットからは、いつも同じバイト列になります。生成日時や手元のパスは入れません。コミットは `--source-commit` で指定でき、省くとリポジトリの HEAD です。
- 本文のない節は、`chunk_ids` を空にして残します。本文は補いません。
- 図の中身が変わると、その図のある節のハッシュが変わります。チャンクのハッシュは、文だけで決まります。
- 出力先が空でない、シンボリックリンクである、`_site` に同じ名前のファイルがあるときは、何も消さずに止めます。検証を通ってから書き出すので、途中のファイルは残りません。
- `verify` は、検証のあと、同じ入力から作り直してバイト単位で比べます。余分なファイルがあるとき、コミットが違うときも失敗します。
- 変換の決まりを変えたら、`export.py` の `GENERATOR_VERSION` を上げます。

## 変わったページだけを変換する

```
# 全ページを変換し、キャッシュも作る（キャッシュは読まない）
python3 -m script.ai_content build --mode full --site _site --cache .build/cache --out .build/full

# 入力が同じページは、キャッシュの結果を使い回す
python3 -m script.ai_content build --mode incremental --site _site --cache .build/cache --out .build/incremental

# 全件と差分の結果が、バイト単位で同じか
diff -r .build/full .build/incremental
python3 -m script.ai_content verify --site _site --out .build/incremental
```

3つのコマンドは同じコミットで動かします。`verify` はキャッシュを使わずに作り直すので、`verify` だけでも、差分の結果が全件と同じことを確かめられます。

- 使い回すかどうかは、ページごとの入力の指紋で決めます。指紋に入れるのは、除外したあとの HTML、リンク先の公開判定と URL、図の中身、教材とページの設定、このフォルダのコード、Python と部品の版です。リンクしていないページが増えても、変換し直しません。
- 折りたたみの中だけの変更では、変換し直しません。除外した件数は、いつも今の HTML から数えます。
- 目次や `manifest.json` は毎回組み立て、使い回したページも含めて、全体を検証します。
- 欠けたページ・古いページは、変換し直します。壊れたページは、警告を出して変換し直します。使い回した結果が検証を通らないときは、全ページを変換し直します。
- 保存するのは、検証を通った変換結果・指紋・ハッシュだけです。元の HTML や、除外した内容は入れません。今の一覧にないページの分は、保存のときに消します。
- ハッシュは、壊れたことに気づくためのもので、作った人の証明ではありません。main で使うキャッシュは、main で作ったものに限ります。
- `--cache` には、専用のフォルダを指定します。ほかのファイルやシンボリックリンクがあるとき、`--site`・`--out` などと重なるときは、何も変えずに止めます。
- まだないか空のフォルダを指定すると、保存のときに、専用のフォルダの目印になる識別ファイル `ai-content-cache.txt` を作ります。空でないフォルダに識別ファイルがないとき、中身が違うとき、シンボリックリンクのときは、書き込みも削除もせずに止めます。ファイル名の形が同じだけの、別の用途の JSON を消さないためです。
- キャッシュを別の場所に移すときは、識別ファイルも一緒に移します。識別ファイルのない古いキャッシュは使えないので、新しいフォルダを指定して作り直します。

### PR での確認

`pages-build-check.yml` が、全教材をビルドしたあとに、全件・差分・比較・`verify` の順で実行します。デプロイと、キャッシュの共有はしません。

- 公開停止中の教材は、構造だけを確かめます（`preview-check`）。学習データは作りません。
- 件数の確認は `.github/ai-content-check/check_output.py` です。差分で全ページを使い回したこと、警告がないこと、公開停止中の教材が入っていないことを確かめ、件数を Actions の summary に出します。summary の「変更」は、全件の結果と比べた件数（0 が正しい）で、公開中の版との差分ではありません。
- すべて通ると、生成したファイルだけを `ai-content-preview` という名前で7日間保存します。Actions の実行結果の Artifacts からダウンロードできます。サイトのプレビュー（`site-preview`）とは別のものです。
- 確認のスクリプトのテストは `python3 -m unittest discover -s .github/ai-content-check` で動かします。

## 前回の版と比べる

```
# 前回公開した manifest.json を、先にファイルに保存しておく（このコマンドは通信しない）
python3 -m script.ai_content build --mode incremental --site _site --cache .build/cache --out .build/public --baseline .build/previous.json --report .build/report.json

# 初めて公開するとき（前回の版がないと確かめてから使う）
python3 -m script.ai_content build --site _site --out .build/public --initial --report .build/report.json
```

レポートは、公開するフォルダの外に書く JSON です。ID・分類・件数・警告だけを書き、本文は書きません。

| `baseline` | 意味 | 差分（`pages`・`sections`） |
|---|---|---|
| `compared` | 前回の版と比べた | 分類した結果 |
| `initial` | `--initial` を指定した。比較元のファイルがあるときは、エラーにする | すべて `added` |
| `unavailable` | 比較元が使えない。理由は `baseline_reason`（`not_given`・`missing`・`unreadable`・`invalid`） | `null`（全件の追加・削除とは扱わない） |

| 分類 | 意味 |
|---|---|
| `added`・`changed`・`unchanged` | 追加・変更・変更なし（変更なしは件数だけ） |
| `reordered` | 内容は同じで、前回もあったものどうしの順番だけが変わった。節はページの中で、ページは全体で比べる |
| `withdrawn` | 公開停止。教材の本番ビルドを止めたか、`ready: false` にした |
| `removed` | 公開停止のほかの理由で、なくなった |

- 比較元が使えなくても、公開物は同じ内容で作り、終了コードは 0 です。続けるかどうかは、`baseline` を見て決めます。
- 公開するページの HTML がないときは、削除とみなさず、エラーで止めます。
- `generator_changed` が `true` のときは、変換の決まりの変更で差が出ていることがあります。
- `conversion` は、変換したページと使い回したページの数です。公開した内容の差分とは別のものです。

## 公開と復旧

`jekyll-gh-pages.yml` が、次の順で実行します。公開の前に失敗したら、公開中のサイトは変わりません。

1. 教材をビルドしたあと、公開中の `manifest.json` を取得し、最後に配信を確認できた版の控えと比べる（`publish fetch`）
2. 変わったページだけを変換し、全体を検証する（`build`）
3. 検証を通ったファイルだけを `_site` に足して、公開する（`publish place`）。今あるファイルは上書きしない
4. 公開先から全ファイルを取得し、ビルドした `manifest.json` と SHA-256 が同じこと、教材の TOP が開けること、前の版からなくなったファイルと公開停止中の教材が 404 になることを確かめる（`publish check`）
5. 4 を通った版の `manifest.json` だけを、次の回の控えとして保存する

| 実行のしかた | 変換 | 公開 |
|---|---|---|
| main への push | 変わったページだけ | する |
| 手動（何も選ばない） | 変わったページだけ。全ページを作り直した結果とも比べる | しない |
| 手動（`force_full`） | キャッシュを使わず全ページ | しない |
| 手動（`deploy`） | 上の2つと同じ | 検証のあとにする |

手動の実行は、Actions の画面で `Deploy Jekyll with GitHub Pages dependencies preinstalled` を選び、main で動かします。

### 前の版と比べられないとき

公開中の版が 404・取得できない・形が正しくない、控えがない、控えと違う、のどれかなら「比較不能」とし、理由を summary に出します。公開は続けます。初めての公開も、404 なので比較不能です。全件の追加・削除とは扱いません。

- 前の公開が 4 で失敗していると、控えが公開中の版と違うので、比較不能になります。次に配信を確認できれば、その次の回から比べられます。
- 控えは Actions のキャッシュなので、しばらく公開しないと消えます。このときも比較不能になるだけです。
- 差分を使って同期する側は、比較不能のとき、差分を使わず、今の `manifest.json` の一覧から同期し直します。

### 失敗したとき

| 状態 | すること |
|---|---|
| 公開の前に失敗した | 公開中のサイトはそのまま。ログの規則名と ID を見て、直す PR を出す |
| キャッシュが原因で失敗した | 手動で `force_full` と `deploy` を選ぶ |
| 公開のあとの確認で失敗した | 新しい内容が、もう見えていることがある。差分を使う同期を止める。配信の遅れなら、失敗したジョブをやり直す。直らなければ、直す PR を出すか、手動で `force_full` と `deploy` を選ぶ |
| 除外するはずの内容が出た疑いがある | 下の「学習データの配信を止める」 |

古い実行をやり直して、前の版に戻すことはしません。そのあとに公開を止めた教材が、また公開されるためです。main が進んでいるときのやり直しは、ワークフローが止めます。戻すときは、今の公開停止の設定を残したまま、直す PR を main に入れます。

### 学習データの配信を止める

1. `jekyll-gh-pages.yml` の `PUBLISH_AI_CONTENT` を `'false'` にする PR を出し、マージする。教材のサイトの公開は続き、学習データだけがなくなる
2. 公開のあとの確認で、`llms.txt`・`ai/`・各教材の学習データと、前の版にあったファイルが 404 になったことを確かめる（`publish check --withdrawn`）
3. Actions の Caches で `ai-content-pages-main-` のキャッシュを、Artifacts で該当する実行の成果物を消す
4. 原因を直し、テストを足して、`PUBLISH_AI_CONTENT` を `'true'` に戻す PR を出す。PR の `ai-content-preview` で中身を確かめてから、マージする（マージすると公開される）

### 復旧の予行

- 失敗の模擬は `test_publish.py` にある（取得の失敗、転送、書き換え、配信の遅れ、古い版が残る、配信の停止など）。
- 本番の環境では、手動で `force_full` だけを選ぶと、公開せずに、全件の生成と検証を予行できる。

## 抽出の関数

出力（`export.py`）とキャッシュ（`cache.py`）は、次の関数を使います。

```python
from script.ai_content.discover import discover_public
from script.ai_content.extract import SiteIndex, extract_page, references

courses = discover_public('.', '_site')
index = SiteIndex('_site', courses)     # 1回の実行で1つ作り、使い回す
for course in courses:
    for page in course.pages:
        result = extract_page(index, page)
```

| 関数 | 返すもの | 使う所 |
|---|---|---|
| `extract_page(index, page)` | `sections`（節）、`objectives`・`exercises`・`checks`（学習目標・演習・完了チェックの出典）、`excluded`・`notes`（件数） | 出力 |
| `index.prepared(page).article_html` | 除外したあと、リンクを変換する前の HTML | 入力の指紋 |
| `references(index, page)` | リンク先の公開判定と正規化した URL、画像の URL とファイル | 入力の指紋 |

- `article_html` には、解答へのリンクの URL と文字が残っています。ハッシュの計算だけに使い、保存・表示しません。
- `Section.blocks` は、途中で分割しない単位（段落・リスト・表・コードなど）です。`Item.block_indexes` は、`section_id` の節の `blocks` の番号（0始まり）です。
- 節の ID は `ページのID#見出しのID` です。見出しに ID がなければ `_pos-番号`、最初の見出しより前は `_lead` とし、`source_url` はページまでにします。
- URL はサイト内のパスです。画像の内容のハッシュは、`Image.file`（`_site` からの相対パス）から計算します。

## 除外と変換の決まり

- 折りたたみ、`data-after`、`hidden`、操作画面（`data-sim`）などは、要素ごと除きます。CSS の class だけで隠しているものは、HTML から分からないので `extract.py` の `CSS_HIDDEN` に足します。
- 解答・講師用のページと、このリポジトリの完成版（`solutions`・`reference-app`）へのリンクは、URL も文字も除きます。文の途中にあるときは、文が欠けないように「該当資料」と置き換えます。メニュー・一覧・表のセルなどに単独で置いたリンクは、置き換えずに除きます。
- ページのほかにリンクを残すファイルは、`extract.py` の `PUBLIC_FILES` に書いた2つの SQL だけです。
- 公開していないページへのリンクは文字だけを残します。リンク先の節が除外したところにあれば、ページまでの URL にします。
- 学習目標・演習・完了チェックは、見出しの完全一致（`HEADINGS_OF`）、「演習1：」の形の見出し、問い・囲みの印から見つけます。見つからないときは推測せず、`notes` に件数を残します。
- 見出しから見つけた候補の出典は、その見出しの節だけを指します。下の小見出しの節は、`heading_path` でたどります。
- 見出しの直下に本文がなければ、代わりに、下の小見出しの節を1つ指します（`section_id`・`item_id` も、その節のものになります）。「課題」を優先し、なければ、本文のある最初の節にします。別の演習と、解答・ヒントの節は選びません。
- 指せる節がなければ、候補に含めず、`notes` の `exercise_without_body` などに件数を残します。`block_indexes` が空の候補は作りません。
- エラーと件数には、規則名とページの ID だけを出します。除外した内容は出しません。
