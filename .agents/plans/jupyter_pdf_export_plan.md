# 実装プラン：`jupyter` プロジェクトの顧客レポート向け PDF 出力機能 (`drawlib build pdf`)

## 1. 目的と要件

`drawlib` の `jupyter` プロジェクト（`type = "jupyter"`）から、顧客へのレポート共有・アーカイブ用途の **印刷対応ベクター PDF** を生成できるようにする。

### 確定仕様
1. **出力粒度（1 プロジェクト = ロケール別 1 冊の結合 PDF）**:
   - `drawlib build pdf jupyter_src/ [-o report.pdf]` により、既存の `doc` / `slide` プロジェクトと同様にロケール別 PDF（`<base>_<lang>.pdf`、既定で `default_lang` パスを返却）を出力する。
   - 単一 `.md` ファイル（`drawlib build pdf jupyter_src/ja/01_sample.md -o out.pdf`）を指定した場合も、`drawlib.toml` の `type == "jupyter"` を検出して Jupyter 用の実行・レンダリングパイプラインで PDF 化する。
2. **並び順と改ページ**:
   - `jupyter_src/<lang>/` 配下の `.md` を **ASCII 昇順**（`collect_locale_doc_files(..., markdown_only=True)` と同一順）で結合する。
   - `page_break=True`（既定）で **各 Markdown ファイル（ノートブック）間に改ページ** を挿入する（`--no-page-break` で抑止可能）。
   - ノートブック間の相対リンク（`.md` / `.html` / `.ipynb`）は PDF 内アンカーリンク（`#chapter-<n>-<slug>`）へ書き換える。
3. **1 ページ目：プロジェクトタイトル ＋ 自動目次（Agenda）**:
   - 1 ページ目にプロジェクトタイトル（優先順: `--title` → `[project].title` → 先頭ノートの `# H1` → `"Drawlib Notebooks"`、およびローカライズ済み `description` があれば併記）と、全ノートの `# H1` を ASCII 昇順で並べた目次（ローカライズ見出し: `目次` / `Table of Contents` 等）を配置し、改ページ後に 1 つ目のノートブックを開始する。
   - `jupyter` プロジェクトのディレクトリビルドでは既定で自動生成する（`generate_index=None` → `jupyter` は `True`、`doc` / 単一ファイルは従来通り `False`）。`--no-generate-index` で抑止可能。
4. **コードセル・実行結果（カットなし）**:
   - `In [n]:` コードセルと `Out [n]:` 出力（`stdout`・最終式評価値・`show()` / `save()` 描画図解）をそのまま出力する。
   - コードセル実行有無は `drawlib.toml` の `[jupyter].execute` に従う（`execute = false` の場合は `cell=markdown` 図解とコードセルのみ安全に出力）。
   - Web 専用 UI（サイドバー・トップバー・`Open in Colab` / `Download .ipynb` / `Dry-Run Verified` ツールバー）は PDF では出力しない。
5. **折りたたみ（`<details>`）の選択的展開**:
   - **`drawlib` ブロックの `code=fold`**: 展開せず PDF には出力しない（図解のみ表示。`code=show` は従来通りコードを表示）。
   - **Jupyter ノートブック本文内の折りたたみ項目（Markdown に記述された `<details>...</details>`）**: 静的 PDF でも内容を読めるよう自動で `open` 属性を付与して展開表示する（`<pre>` / `<code>` 内や `drawlib-code-details` / `drawlib-code-fold` は対象外）。
6. **PDF 描画品質の担保**:
   - PDF 向け HTML では `loading="lazy"` を付与せず全画像を Base64 Data URI 埋め込み（`cell=markdown` 図解、`cell=code` の `cell_out.figures`、Markdown 内のローカル画像）とし、`page.set_content()` で確実に全ページ描画する。
   - `cell=markdown` のアニメーション図解は `--static-frame`（既定 `"last"`）で静止画フレームを抽出する。
   - 既存の `jupyter_src/style.css` にも確実に適用されるよう、`targets/pdf.css` ＋ Jupyter PDF 向け印刷スタイル（`display: block` ページネーション、長いコードの折り返し、`overflow: visible`、図表の `break-inside: avoid`・A4 高さ上限、`<details>` カード装飾）を後方合成し、`targets/jupyter.css` にも `@media print` を整備する。

---

## 2. 実装ファイル一覧

1. **`src/drawlib/_builder/doc_builder/exporter_jupyter.py`**
   - `expand_markdown_details_tags(html_fragment: str) -> str`: コードブロックを保護しつつ、`drawlib-code-details` / `drawlib-code-fold` 以外の `<details>` に `open` 属性を付与。
   - `_render_drawlib_markdown_figure_html(..., for_pdf: bool = False)`: PDF 時は `loading="lazy"` 除去・Base64 Data URI 埋め込み・`code=fold` 非出力。
   - `render_notebook_body_html(..., include_toolbar: bool = True, for_pdf: bool = False, source_dir: str | None = None, project_root: str | None = None)`: PDF 時のツールバー抑止、ローカル画像インライン化、`cell_out.figures` の Base64 埋め込み、Markdown `<details>` 展開を実装。
2. **`src/drawlib/_builder/doc_builder/compiler/jupyter.py`**
   - `_render_markdown_mode_drawlib_segments(..., static_frame: Literal["first", "last"] | int | None = None)`: アニメーション図解の静止画フレーム抽出に対応。
   - `build_jupyter_pdf(...)`（プロジェクトディレクトリ向け：全ロケール結合 PDF）と `build_single_jupyter_pdf(...)`（単一 `.md` 向け）を実装。
   - Page 1 タイトル＋自動目次 HTML 生成、章間改ページ、内部リンク書き換え、マルチコア並列プリレンダリング＋キャッシュ共有、Jupyter PDF 用 CSS 合成を実装。
3. **`src/drawlib/_builder/doc_builder/compiler/pdf.py`**
   - `build_pdf(..., generate_index: bool | None = None)`: `manifest.project.type == "jupyter"` のエラーガードを解除し `build_jupyter_pdf()` へ委譲。
   - `_compile_single_file_pdf(...)`: `manifest.project.type == "jupyter"` を検出して `build_single_jupyter_pdf()` へ委譲。
4. **`src/drawlib/_cli/commands/build.py`**
   - `cmd_build_pdf`: `generate_index: bool | None = None` へ更新し、ヘルプ文言に `jupyter` を追加。
   - `_format_multi_locale_build_summary`: `"jupyter"` をマルチロケール PDF サマリー対象に追加。
5. **`src/drawlib/_templates/`**
   - `css/targets/jupyter.css`: `@media print` および `.jupyter-pdf-document` / `.jupyter-pdf-cover` / `.pdf-toc` / 展開 `<details>` 用スタイルを追加。
   - `project/jupyter/build_pdf.sh.template` 新設、`project/jupyter/build.sh.template` に `build_pdf.sh` 呼び出しを追加、`project/jupyter/docs/{en,ja}/README.md` と `_project.py` の説明を更新。
6. **テスト・ドキュメント・ドッグフーディング**
   - `tests/drawlib/doc_builder/test_jupyter_builder.py`, `test_jupyter_docs_dryrun.py`, `tests/drawlib/cli/test_cli_init.py` を更新・拡充。
   - `src/drawlib/_rules/`（`project_jupyter.md`, `project_overview.md`, `cli.md`）、`docs_src/api/{en,ja}/{27_tools.md,28_cli.md}`、`docs_src/site/{en,ja}/09_doc_builder_and_cli/{project_jupyter.md,jupyter_google_drive.md,cli_reference.md}` を日英パリティで更新。
   - `docs_src/jupyter/build_pdf.sh` 追加・実 PDF 生成＆視覚検証（1ページ目表紙/目次、コードセル、図解出力、`<details>` 展開、`drawlib code=fold` 非展開）。

---

## 3. セキュリティ検証計画 (Security Verification Plan)

- **HTML エスケープ / XSS 防止**:
  - プロジェクトタイトル・説明文・目次見出し・各ノートブックタイトル・アンカー ID・`src` / `alt` 属性はすべて `html.escape(..., quote=True)` でエスケープし、HTML 属性値は必ず引用符で囲む。
  - `<details>` への `open` 付与処理は `<pre>` / `<code>` をマスクしたうえでタグ境界を厳密に処理し、属性インジェクションやマークアップ破壊を起こさないことを単体テストで検証する。
- **パス検証・パストラバーサル防止**:
  - Markdown 内のローカル画像インライン化は既存の `_resolve_confined_local_image()`（`os.path.realpath` + `os.path.commonpath` による `project_root` / `source_dir` 配下への閉じ込め）を使用する。
  - すべての Markdown ソースに対し `validate_markdown_links()` を実行し、`file://` やローカル絶対パスを拒否する。
  - 出力先パスがソースディレクトリと衝突しないことを検証する。
- **決定論的ビルドと実行境界**:
  - `export_html_to_pdf(..., timestamp=timestamp)` により既定で PDF タイムスタンプを正規化し、不要なメタデータ漏洩を防ぐ。
  - `execute = false` 指定時はコードセルを一切実行せず、安全な静的変換のみ行うことを単体テストで検証する。
