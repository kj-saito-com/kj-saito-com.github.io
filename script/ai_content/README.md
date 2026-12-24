# AI 向けの目次・Markdown・検索データ

- `discover.py`：Jekyll でビルドしたあとの `_site` と、公開用ワークフロー・トップページ・教材の設定を照らし合わせ、公開する教材とページの一覧を順番どおりに作ります。
- `extract.py`：公開するページの本文から、折りたたみや解答へのリンクなどを除き、節ごとの Markdown にします。
- `export.py`：抽出した本文から、出力するファイルの中身を組み立てます。
- `validate.py`：出力のデータの型・参照・リンク・ハッシュと、除外した文が出ていないことを確かめます。
- `__main__.py`：作って書き出す（`build`）、書き出したものを確かめる（`verify`）コマンドです。

ファイルを書き出すのは `build` だけです。リポジトリ直下で実行します（Python 3.9 以上）。

```
python3 -m pip install -r script/ai_content/requirements.txt

# テスト（ビルドした _site は要らない）
python3 -m unittest script.ai_content.tests.test_discover script.ai_content.tests.test_extract script.ai_content.tests.test_export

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

### ページ単位で使い回すとき（#389）

`convert_page(index, course, page)` は、1ページ分の結果を、JSON にできる値だけの辞書で返します。保存したものと新しく変換したものを混ぜて、`build_files(courses, results, source_commit)`（`results` は、ページの ID → 結果）に渡せます。そのあと、必ず `validate_files(index, courses, files)` を通します。

結果は、次の「抽出の関数」にある `article_html` と `references`、画像の内容のほかに、`course` の ID と題名、`page` の全項目でも変わります。入力の指紋には、これらも入れます。

`validate_files` は、図の中身のハッシュまでは確かめません（`verify` で作り直したときに確かめます）。

## 抽出の関数

出力（#388）とキャッシュ（#389）は、次の関数を使います。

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
