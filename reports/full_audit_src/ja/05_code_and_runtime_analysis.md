# 5. 詳細分析：コード品質・テスト・コンテナ実行検証

Drawlib v0.3.15 は、`434` のソースモジュール（`91,212` LOC・`317` クラス）にわたり **100.0%** の静的関数型アノテーション網羅率（`2,089 / 2,089` 関数）および **99.3%** の Google スタイル Docstring 規律を維持しつつ、行カバレッジ **86.8%**（分岐カバレッジ **75.8%**）のテストスイートを備えています。さらに `.pni/dockerfiles/Dockerfile` へヘッドレス Chromium（`libatomic1` + `chromium-headless-shell`）および全 `83` 個のキャッシュ済みアセットパッケージを事前組込したことで、完全オフライン `--network=none` コンテナ実行検証（`container_runtime_audit`: **96/100・Grade S**）において **実行テスト 100.0% 合格（`1,480 passed`・`0 failed`・`0 errors`・クリーン環境スキップ `5` 件）** を達成しました。

```drawlib align=center code=hide file=ch05_module_fitness_heatmap_ja.png caption="図 5.1 — サブシステム × 品質指標 適合度マトリクス（Drawlib v0.3.15）。均一な型安全性と _slide の 91.2% オフライン網羅率（PPTX 89.5%）、局所的なエクスポータ複雑度、parallel.py / cache.py の改善対象を可視化。"
from drawlib.canvas import save, setup
from drawlib.charts.heatmap import HeatmapChart
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import CardList, Panel
from drawlib.styles import Styles

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=184, height=90)

chart = HeatmapChart(
    styles=[
        Styles.DangerFlat,
        Styles.WarningNeutral,
        Styles.Neutral,
        Styles.PrimaryNeutral,
    ],
    x_categories=[
        "型安全性",
        "Docstring\n整備率",
        "Import\n健全性",
        "複雑度\n健全性",
        "オフライン\n行網羅率",
    ],
    min_value=0.0,
    max_value=100.0,
    axis_line_style=Styles.Muted,
    axis_text_style=Styles.DarkBold.patch(text_size=9.8),
    value_text_style=Styles.DarkBold.patch(text_size=9.5),
    width=98.0,
    height=64.0,
    cell_gap=0.7,
    cell_r=0.6,
    value_format="{:.1f}%",
    title="サブシステム × 品質指標 適合度マトリクス (v0.3.15, 0–100%)",
    title_style=Styles.DarkBold.patch(text_size=11.8),
)

chart.add_row("_core/l1..l4", [100.0, 100.0, 100.0, 89.0, 94.3])
chart.add_row("_diagrams & _graph", [100.0, 100.0, 96.0, 82.0, 95.9])
chart.add_row("_charts & _smartarts", [100.0, 96.5, 100.0, 68.0, 92.7])
chart.add_row("_slide (PPTX 89.5%)", [100.0, 100.0, 100.0, 92.0, 91.2])
chart.add_row("compiler/html.py", [100.0, 100.0, 92.0, 64.0, 95.1])
chart.add_row("exporter_docx.py", [100.0, 100.0, 100.0, 22.0, 82.5])
chart.add_row("parallel.py", [100.0, 100.0, 58.0, 46.0, 61.1])
chart.add_row("_cli/commands/cache.py", [100.0, 100.0, 100.0, 86.0, 61.2])

chart.set_cell(
    "複雑度\n健全性",
    "exporter_docx.py",
    22.0,
    label="22.0%\ncog=178",
    style=Styles.DangerFlat,
)
chart.set_cell(
    "Import\n健全性",
    "parallel.py",
    58.0,
    label="58.0%\n5循環",
    style=Styles.WarningNeutral,
)
chart.set_cell(
    "オフライン\n行網羅率",
    "parallel.py",
    61.1,
    label="61.1%\n分岐50.6%",
    style=Styles.WarningNeutral,
)
chart.set_cell(
    "オフライン\n行網羅率",
    "_cli/commands/cache.py",
    61.2,
    label="61.2%\n分岐30.0%",
    style=Styles.WarningNeutral,
)

chart.draw(xy=(24.0, 18.0))
chart.draw_colorbar(
    xy=(40.0, 5.5),
    text_style=Styles.Dark.patch(text_size=9.8),
    length=64.0,
    thickness=2.2,
    value_format="{:.0f}%",
    label="正規化品質適合度スコア (%)",
)

panel = Panel(
    "主要な診断ハイライト",
    style=Styles.Neutral,
    header_style=Styles.SecondaryNeutral,
    text_style=Styles.DarkBold.patch(text_size=11.0),
    icon=phosphor.gauge,
    icon_style=Styles.DarkBold,
    header_variant="filled",
    header_height=8.8,
)
panel.draw((126.0, 6.0), width=53.0, height=76.0, align="bottom_left")
in_xy, in_w, in_h = panel.get_content_box((126.0, 6.0), width=53.0, height=76.0, padding=(2.6, 2.8))

cards = CardList(
    style=Styles.White,
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Dark.patch(text_size=9.5),
    badge_shape="rounded_rect",
    badge_style=Styles.PrimaryNeutral,
    badge_text_style=Styles.PrimaryBold.patch(text_size=9.8),
    spacing=2.6,
)
cards.add(
    "オフライン全件合格",
    "1,480/1,480 実行テスト合格\n_slide が 11.1% -> 91.2% へ躍進",
    badge_text="OK",
)
cards.add(
    "エクスポータ複雑度",
    "render_chapter=178 および\n_compile_jupyter=156 に集中",
    badge_text="C1",
    badge_style=Styles.DangerFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=9.8),
)
cards.add(
    "parallel / cache 領域",
    "parallel.py 61.1%・5循環依存\ncache.py 61.2% (分岐 30.0%)",
    badge_text="R1",
    badge_style=Styles.WarningFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=9.8),
)
cards.draw(in_xy, width=in_w, height=in_h)

save()
```

---

## 5.1 静的 AST コード品質・型安全性・保守性

PNI の決定論的 Python AST 監査（`python_ast_audit`: **88/100・Grade A**）は、自動生成アイコンラッパー（`**/*_generated.py`）を除く全 `434` ソースモジュール（`91,212` LOC・`317` クラス・`2,089` 関数／メソッド）を精査しました。コア層（`_core/l1_core`〜`_core/l4_canvas`）およびドメインパッケージ（`_charts`・`_diagrams`・`_smartarts`・`_graph`・`_icons`・`_slide`・`_anim`）全体で極めて高い静的規律を維持している一方、多形式ドキュメント／Jupyter エクスポータの拡張に伴い、保守性改善対象がビルダー群へ局所化しています。

| 静的品質・保守性メトリクス | 実測値 | ルール基準 / 目標 | 判定・工学的解釈 |
| :--- | :---: | :---: | :--- |
| **関数型アノテーション網羅率** | **`100.0%`** (`2,089/2,089`) | `>= 95.0%` (`python/typing`) | **PASS** — `src/drawlib/py.typed`（PEP 561）、無制限 `# type: ignore` `0` 件、`ty` エラー `0` 件、実行時 Pydantic `@validate_call` 検証を完備。軽微な整理対象として `Any`/未パラメータ化 `dict` `200` 件および定数クラス属性未注釈 `162` 件あり。 |
| **Docstring 網羅率** | **`99.3%`** | `>= 90.0%` (`python/code_quality`) | **PASS** — 空 Docstring `0` 件。欠落は `_mindmap.py`・`_tree.py`・`_bulletpoints.py` の `@property` セッター `12` 箇所のみ。 |
| **Import 健全性・依存整合性** | **`99.3%`** | `>= 95.0%` (`python/modern_stack`) | **PASS** — ワイルドカード import `0` 件、未宣言依存 `0` 件、Python `>=3.11` 構文不整合 `0` 件。`unused_dependencies=['python_docx']` は `import docx` とのパッケージ名差異による無害なエイリアス。 |
| **静的モジュールテスト網羅率** | **`100.0%`** (`155` ファイル) | `>= 90.0%` (`python/testing`) | **PASS** — `1,341` 個の AST テスト関数（pytest 収集 `1,485` 件）が `src/drawlib/` をミラー構成で網羅し、アサーション欠如テストは `0` 件。 |
| **グローバル状態・バグリスク記法** | **`0` / `0`** | `0` (`common/maintainability`) | **PASS** — キャンバス状態は `_core/l4_canvas/_base.py` にカプセル化され、共有可変グローバル状態 `0` 件・バグリスク記法 `0` 件。 |
| **静的循環インポート** | **`8` 件（層違反 `0`）** | `0` (`common/architecture`) | **WARN** — `40` 件の型参照循環は `if TYPE_CHECKING:` 内に隔離済み。残る `8` 件は `_builder/_common/parallel.py` 内の遅延ワーカー import `5` 件、`compiler/html.py <-> compiler/jupyter.py` の遅延循環 `1` 件、`_diagrams/{architecture,flow}` の `_edge <-> _junction` 兄弟循環 `2` 件。 |
| **高複雑度関数 (`> SIG`)** | **`442`** | `<= 50` LOC / 認知複雑度 `<= 15` (`SIG`) | **WARN** — Markdown/OpenXML/Jupyter コンパイラ（`exporter_docx.py`・`options.py`・`compiler/jupyter.py`・`merger.py`・`parallel.py`・`manifest.py`）に集中。 |
| **多引数シグネチャ (`> 6` 引数)** | **`0` 未免除（`353` 免除）** | 位置引数 `<= 6` (`SIG`) | **WAIVED (`.pni/pni.toml`)** — 宣言的キーワード専用（`*`）スタイル・タイポグラフィ・レイアウト API `353` 件を `ast/excessive_parameters` で明示免除。 |
| **12-Factor / PRR 運用衛生** | **I/O タイムアウト欠落 `0`** | `common/production_readiness` | **PASS / INFO** — I/O タイムアウト欠落は `0` 件。一方、散在する `os.environ` 参照 `15` 件、非 CLI モジュールの `print()` 呼出 `34` 件（`progress.py`・`parallel.py`・`compiler/jupyter.py`・`exporter_jupyter.py`・`processor.py`・`viewer.py`）、旧来 `os.path`（`PTH`）近代化ヒント `1,251` 件が残存。 |

### 認知複雑度ホットスポット上位 10 関数 (`common/maintainability`)

基礎ジオメトリ・アイコン・キャンバスプリミティブが簡潔に保たれる一方、多形式ドキュメントコンパイル（`DOCX`・`HTML`・`Jupyter` および並列フェンスワーカー）では `markdown-it-py` トークンストリーム走査と各種出力形式の生成処理において深い分岐が蓄積しています。

| # | ファイル & 行番号 | 関数 / メソッド | 行数 | 分岐数 | 認知複雑度 | 主責務と分割リファクタリング方針 |
| :-: | :--- | :--- | :---: | :---: | :---: | :--- |
| 1 | `src/drawlib/_builder/doc_builder/exporter_docx.py:583` | `render_chapter` | `284` | `56` | **`178`** | 見出し・コールアウト・箇条書き・コードフェンス・画像・表を単一ループで出力するトークン走査処理。トークン種別ディスパッチテーブルへ分割。 |
| 2 | `src/drawlib/_builder/doc_builder/processor/options.py:95` | `parse_block_info` | `104` | `45` | **`157`** | ```` ```drawlib ```` フェンス属性（`file`・`width`・`align`・`code`・`caption` 等）の解析。キー別バリデータ関数へ抽出。 |
| 3 | `src/drawlib/_builder/doc_builder/compiler/jupyter.py:457` | `_compile_jupyter_locales` | `421` | `46` | **`156`** | 多言語 `.ipynb` コンパイル・アセット同梱・ドライラン検証・ランディングページ生成を一括統括。ロケール別パイプライン段階へ分割。 |
| 4 | `src/drawlib/_builder/doc_builder/exporter_docx.py:315` | `_render_inline` | `128` | `36` | **`102`** | インライン装飾（`strong`・`em`・`code_inline`・`link`・数式／HTML スパン）の状態遷移機械。スパン種別ハンドラへ抽出。 |
| 5 | `src/drawlib/_builder/doc_builder/merger.py:150` | `build_merged_html` | `288` | `41` | **`88`** | 複数章 HTML 結合・見出しレベルシフト・アンカー書換・目次合成。独立した AST 変換パスへ分離。 |
| 6 | `src/drawlib/_smartarts/_table.py:490` | `_draw_border_lines` | `96` | `32` | **`74`** | 外枠（`top`/`bottom`/`left`/`right`）・見出し罫線（`top2`/`left2`）・内部グリッド線の解決。外周ヘルパと内部グリッドヘルパへ分離。 |
| 7 | `src/drawlib/_builder/_common/parallel.py:380` | `_execute_block_render_job` | `110` | `20` | **`68`** | スタイル注入・キャッシュ照合・エラーラップを伴う並列描画ワーカー実行部。プロトコルコールバックでジョブディスパッチを疎結合化。 |
| 8 | `src/drawlib/_builder/doc_builder/exporter_docx.py:444` | `_emit_table` | `100` | `20` | **`57`** | Markdown テーブルを列揃え・セル網掛け付き OpenXML `<w:tbl>` 構造へ変換。 |
| 9 | `src/drawlib/_builder/doc_builder/exporter_docx.py:903` | `export_chapters_to_docx` | `227` | `26` | **`52`** | 表紙生成・目次フィールド挿入・章連結・決定論的 OPC ZIP タイムスタンプ正規化を統括。 |
| 10 | `src/drawlib/_builder/_common/manifest.py:832` | `format_project_manifest_toml` | `172` | `19` | **`48`** | 正規化済み `drawlib.toml`（`[project]`・`[i18n]`・`[seo]`）を決定論的キー順序で直列化。セクション別フォーマッタへ分割。 |

### ライブラリと CLI の境界衛生 (`library_hygiene_audit`: **94/100・Grade S**、`cli_guidelines_audit`: **93/100・Grade S**)

`src/drawlib/__init__.py` は 20 サブモジュールに対する明示的 `__all__` と **PEP 562 遅延 `__getattr__` + `__dir__` ローディング**を実装しており、`import drawlib` は Matplotlib や Playwright の重い初期化やネットワーク副作用なしにミリ秒単位で完了します。`P2` として以下の軽微な境界結合 3 点の整理が推奨されます。
1. **ライブラリ層からの `sys.exit(1)` 直接呼出**: `src/drawlib/_core/l1_core/_settings.py`（`124`・`319`・`326`・`335` 行）および `src/drawlib/_builder/doc_builder/processor/viewer.py`（`193`・`197`・`249` 行）が直接 `sys.exit(1)` を呼び出しているため、`ValueError` または型付き `DrawlibError` を送出し `src/drawlib/_cli/_drawlib.py` のみで終了コードへ変換する設計が望まれます。
2. **非 CLI 層の `print()` 出力と副作用**: 内部ビルダー群に散在する `34` 件の `print()` 呼出（`progress.py`・`parallel.py`・`compiler/jupyter.py`・`exporter_jupyter.py`・`processor.py`・`viewer.py`）は構造化 `logging` または注入型レポータへ移行すべきであり、`src/drawlib/_cli/_drawlib.py:129` の `main_callback()` が非 `cache` コマンド実行毎に行う `_ensure_overview_rules_cached()` のディスク書込も見直し余地があります。
3. **サブプロセスタイムアウトと環境変数参照の集約**: `src/drawlib/_builder/_common/browser.py:306` の `install_headless_chromium()` は `subprocess.run(...)` に明示的 `timeout=300` を付与すべきであり、`_builder/_common/{browser.py,cache.py,office.py,parallel.py}`・`exporter_pdf.py`・`viewer.py`・`rules_builder.py`・`_core/l3_external/_download.py` に分散する `15` 件の `os.environ` 参照を型付き設定ヘルパへ集約すると 12-Factor 整合性が高まります。

---

## 5.2 クリーンルームコンテナ検証と実測カバレッジ

静的テスト分析（`python_test_audit`: **95/100・Grade S**）は、`155` テストファイル・`1,341` AST テスト関数（パラメタライズ込み `1,485` pytest 項目）による **100.0% の静的モジュールミラー網羅率**と **アサーション欠如テスト 0 件**を確認しました。`tests/conftest.py` の `autouse` フィクスチャがテスト毎にキャンバス状態を初期化し、`pytest_runtest_call` フックが描画出力を `*_answers/*.png` ベースラインとピクセル単位で自動検証します。

PNI は `.pni/dockerfiles/Dockerfile`（`ghcr.io/astral-sh/uv:python3.12-bookworm-slim` + `pytest-cov`、非特権 `USER pni` UID `10001`、`libatomic1`・ヘッドレス Chromium シェル・全 `83` アセットパッケージを事前組込）上で外部通信を完全遮断（`--network=none`）し、**4 段階のコンテナ実行検証**（`container_runtime_audit`: **96/100・Grade S**、`status="passed"`）を実施しました。

```drawlib align=center code=hide file=ch05_runtime_coverage_breakdown_ja.png caption="図 5.2 — 完全オフライン（--network=none）コンテナ実行検証 KPI（RV-01〜RV-04、実行 1,480/1,480 全件合格）と非自動生成モジュールの低カバレッジ下位 7 件。"
from drawlib.canvas import save, setup
from drawlib.charts.bar import BarChart
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import KpiCards, Panel
from drawlib.styles import Styles

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=176, height=86)

left_panel = Panel(
    "クリーンルーム検証 (--network=none)",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral,
    text_style=Styles.DarkBold.patch(text_size=10.5),
    icon=phosphor.cube,
    icon_style=Styles.PrimaryBold,
    header_variant="filled",
    header_height=8.8,
)
left_panel.draw((5.0, 6.0), width=64.0, height=74.0, align="bottom_left")
l_xy, l_w, l_h = left_panel.get_content_box((5.0, 6.0), width=64.0, height=74.0, padding=(2.6, 2.8))

kpis = KpiCards(
    style=Styles.White,
    metric_style=Styles.PrimaryBold.patch(text_size=12.4),
    text_style=Styles.DarkBold.patch(text_size=9.8),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.31,
    spacing=2.5,
)
kpis.add(
    "PASS",
    "RV-01 ビルド (138.75s)",
    "Py 3.12 + Chromium + 83資産",
    metric_style=Styles.SuccessBold.patch(text_size=12.4),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "100%",
    "RV-02 実行 (1,480/1,480)",
    "失敗0・エラー0・環境skip 5",
    metric_style=Styles.SuccessBold.patch(text_size=12.4),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "86.8%",
    "RV-03 行網羅 (分岐75.8%)",
    "40,102 / 46,204 ステートメント",
    metric_style=Styles.PrimaryBold.patch(text_size=12.4),
    accent_style=Styles.PrimaryFlat,
)
kpis.add(
    "PASS",
    "RV-04 スモーク (1.79s)",
    "drawlib --help & import 正常",
    metric_style=Styles.SuccessBold.patch(text_size=12.4),
    accent_style=Styles.SuccessFlat,
)
kpis.draw(l_xy, width=l_w, height=l_h, columns=1)

bar = BarChart(
    axis_line_style=Styles.Muted,
    categories=[
        "__main__.py",
        "_icons/__init__.py",
        "font_icons/__init__.py",
        "png_icons/__init__.py",
        "parallel.py",
        "commands/cache.py",
        "diagrams/__init__.py",
    ],
    width=78.0,
    height=59.0,
    orientation="horizontal",
    bar_mode="group",
    bar_width_ratio=0.72,
    bar_r=0.7,
    title="非自動生成モジュールの低カバレッジ下位 7 件 (%)",
    title_style=Styles.DarkBold.patch(text_size=11.4),
    axis_text_style=Styles.Dark.patch(text_size=9.8),
    grid_style=Styles.MutedThin,
    value_text_style=Styles.DarkBold.patch(text_size=9.5),
    value_format="{:.1f}%",
)
bar.add_series("行カバレッジ (%)", [0.0, 33.3, 37.5, 50.0, 61.1, 61.2, 61.5], style=Styles.PrimaryFlat)
bar.add_series("分岐カバレッジ (%)", [0.0, 0.0, 0.0, 0.0, 50.6, 30.0, 0.0], style=Styles.SecondaryNeutral)
bar.configure_x_axis(min_value=0.0, max_value=80.0, tick_step=20.0, unit="%")
bar.draw(xy=(91.0, 7.0))
bar.draw_legend(
    xy=(90.0, 70.0),
    text_style=Styles.Dark.patch(text_size=9.8),
    orientation="horizontal",
    item_gap=16.0,
)

save()
```

### サブシステム別・低カバレッジモジュール一覧 (`RV-03`: 行 `86.8%`・分岐 `75.8%`)

`src/drawlib/` の全 `46,204` 実行文のうち、`pytest-cov` は `40,102` 行の網羅（**`86.8%`**）および **`75.8%`** の分岐網羅を記録しました。主要サブシステムはいずれもオフライン実行下で高い網羅率を達成しています：`_diagrams & _graph`（**`95.9%`**・`9,394/9,792`）、`compiler/html.py`（**`95.1%`**・`716/753`）、`_core/l1..l4`（**`94.3%`**・`5,417/5,743`）、`_charts & _smartarts`（**`92.7%`**・`6,754/7,284`）、`cache.py`（**`92.3%`**・`298/323`）、`_slide`（**`91.2%`**・`1,479/1,621`。`_pptx_writer.py` は `11.1%` から **`89.5%`** へ、`_pptx_dom.py` は `58.6%` から **`85.7%`** へ劇的に向上）、`compiler/pdf.py`（**`90.5%`**・`95/105`）、`compiler/jupyter.py`（**`83.1%`**・`290/349`）、`exporter_docx.py`（**`82.5%`**・`514/623`）。

残る低カバレッジモジュールは、(1) 薄い CLI エントリ `__main__.py` と遅延 `__getattr__` ファサード、(2) 代表サンプル検証となる自動生成 `*_generated.py` アイコンラッパー（`51.6%`〜`52.7%`）、(3) 実質的な実行ロジックを持つ 2 モジュール（`_builder/_common/parallel.py`・`_cli/commands/cache.py`）の 3 群に整理されます。

| モジュールパス（行カバレッジ昇順） | 行カバレッジ | 分岐カバレッジ | 網羅 / 総文数 | 主な未網羅行と根本原因 |
| :--- | :---: | :---: | :---: | :--- |
| `src/drawlib/__main__.py` | **`0.0%`** | `0.0%` | `0 / 6` | `12–23` 行：`python -m drawlib` エントリラッパー（CLI テストは `CliRunner` で Typer アプリを直接起動）。 |
| `src/drawlib/_icons/__init__.py` | **`33.3%`** | `0.0%` | `7 / 21` | `99–109` 行：内部アイコンパッケージルートの遅延 `__getattr__` フォールバックおよび `AttributeError` 経路。 |
| `src/drawlib/_icons/font_icons/__init__.py` | **`37.5%`** | `0.0%` | `6 / 16` | `24–38` 行：遅延属性解決および `dir()` イントロスペクション補助経路。 |
| `src/drawlib/_icons/png_icons/__init__.py` | **`50.0%`** | `0.0%` | `6 / 12` | `57–66` 行：遅延 PNG アイコンスイートローダのエラー／フォールバック分岐。 |
| `src/drawlib/_icons/font_icons/phosphor/_generated.py` | **`51.6%`** | `N/A` | `1,580 / 3,064` | 自動生成 Phosphor グリフラッパー（視覚回帰テストで代表サブセットを検証）。 |
| `src/drawlib/_icons/png_icons/aws/_generated.py` | **`51.6%`** | `N/A` | `342 / 663` | 自動生成 AWS アーキテクチャアイコンラッパー（`azure/_generated.py` `52.1%` `263/505`、`gcp/_generated.py` `52.7%` `266/505`）。 |
| `src/drawlib/_builder/_common/parallel.py` | **`61.1%`** | `50.6%` | `317 / 519` | `57, 125–133+` 行：マルチプロセスワーカープールのフォールバック、エラー伝搬、逐次／並列切替分岐。 |
| `src/drawlib/_cli/commands/cache.py` | **`61.2%`** | `30.0%` | `41 / 67` | `40–43, 58–64+` 行：`drawlib cache` のダウンロード／削除エラーハンドリングと対話確認分岐。 |
| `src/drawlib/diagrams/__init__.py` | **`61.5%`** | `0.0%` | `8 / 13` | `39–43` 行：`drawlib.diagrams` 公開ファサードの遅延 `__getattr__` / `AttributeError` ガード。 |

---

## 5.3 完全オフライン検証の進展（v0.3.5 -> v0.3.15）とクリーンルームスキップ一覧

`github.com` や `cdn.playwright.dev` への外部通信が暗黙に成功してしまう通常の GitHub Actions ランナーとは異なり、`--network=none` の完全オフラインコンテナ内で `pytest` を実行すると隠れたネットワーク依存が即座に露呈します。v0.3.5 から v0.3.15 にかけて **前回特定された 2 件のオフライン不具合がいずれも完全解消** され、`722.24s` の実行で **`1,480 passed`・`0 failed`・`0 errors`** に到達しました。

1. **オフラインアイコン参照ガード（`解決済み`）**: `src/drawlib/_release_assets.py` の `find_package_for_resource_path()` および `find_package_for_icon_path()` がパッケージ返却前に `normalized in pkg.files` の存在確認を行い、`src/drawlib/_icons/png_icons/_base.py` の `resolve_png_icon_path()` が `download_if_not_exist()` 呼出前に不正アイコン名を即座に拒否する実装へ改修されました。存在しないアイコンの異常系テストは `0` DNS 参照で全件オフライン合格します。
2. **ヘッドレス Chromium と全 83 アセットの事前組込（`解決済み`）**: `.pni/dockerfiles/Dockerfile` がビルド段階（`RV-01`: `138.75s`）で `libatomic1`、Playwright OS 依存ライブラリ（`playwright install-deps chromium`）、`chromium-headless-shell`（`playwright install --only-shell chromium`）、および全 `83` 個のフォント／アイコンキャッシュ（`drawlib cache download --all`）を事前配置したことで、`.pptx` DOM/OpenXML テスト・A4 PDF コンパイルテスト・日本語 `SourceCode` フォントテストがすべて **`0` 失敗**で完走しました。その結果、`_pptx_writer.py` は `11.1%` -> **`89.5%`**、`_pptx_dom.py` は `58.6%` -> **`85.7%`**、`compiler/pdf.py` は `52.2%` -> **`90.5%`** へと大幅に引き上がっています。

### クリーンルーム環境スキップテスト全件一覧 (`RV-02`: `1,480` 合格・`0` 失敗・`5` スキップ)

収集された `1,485` テストのうちスキップされた `5` 件はすべて、最小実行コンテナイメージにリポジトリ執筆専用ディレクトリ（`tools/release_assets/v0.3`・`.agents/rules/drawlib.md`・`docs_src/jupyter`）を意図的に同梱していないことに起因する正常な環境スキップです。

| # | 状態 | テストケース (`module::test_name`) | クリーンルーム未同梱パス | 検証メモ |
| :-: | :---: | :--- | :--- | :--- |
| 1 | `SKIP` | `test_release_assets::test_all_declared_files_exist_on_disk` | `tools/release_assets/v0.3` | 完全な Git チェックアウト上にのみ存在する未圧縮リリース資産の配置検証。 |
| 2 | `SKIP` | `test_release_assets::test_deterministic_zip_hashes_match_all_packages` | `tools/release_assets/v0.3` | リリース資産を再 ZIP 化し `_release_assets.py` の決定論的 SHA-256 と照合。 |
| 3 | `SKIP` | `test_cli_init_agent::test_repo_antigravity_rule_is_synced` | `.agents/rules/drawlib.md` | リポジトリ直下の `.agents/` ルールと組込 `drawlib rules` 出力の同期確認。 |
| 4 | `SKIP` | `test_jupyter_docs_dryrun::test_official_jupyter_docs_dry_run` | `docs_src/jupyter` | リポジトリ内バイリンガル Jupyter ハンドブックソースに対するエンドツーエンドドライラン。 |
| 5 | `SKIP` | `test_jupyter_docs_dryrun::test_official_jupyter_docs_build_outputs` | `docs_src/jupyter` | `docs_src/jupyter` のノートブックおよび HTML ランディングページ出力検証。 |
