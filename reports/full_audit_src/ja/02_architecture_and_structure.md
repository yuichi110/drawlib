# 2. アーキテクチャとソースコード構造

Drawlib v0.3.15 は、**434 個の Python ソースファイル（`91,212` LOC・`317` クラス・`2,089` 関数・`155` テストファイル）** にわたり、**厳格な階層型コア＋ドメイン可視化サブシステム＋マルチターゲット文書コンパイルパイプライン（PEP 562 遅延公開ファサード配下）** を実装しています。コア層（`L1-L2` 〜 `L4`）およびドメイン可視化層（`L5`）は **境界違反ゼロ** の単方向依存を維持しており、PNI501 v0.2.0 テレメトリが特定した残存 **8 件の静的循環インポート** と **8 件の最高リスク複雑度ホットスポット（`risk_score = 1.00`）** は、L6 マルチターゲットビルダー群（`compiler/html.py`, `image_builder.py`, `exporter_docx.py`, `exporter_jupyter.py`, `parallel.py`）、L5 スライドコンパイラ（`_slide/compiler.py`）、および L4 図形ビルダー（`_symbol_builders.py`, `_container_builders.py`）に局所化されています。

```drawlib align=center code=hide file=ch02_source_tree_inventory_ja.png caption="図 2.1 — 物理ソースディレクトリ階層とモジュール構成インベントリ（434 ファイル・91,212 LOC）"
from drawlib.canvas import save, setup
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import Panel, Table, TreeNode
from drawlib.styles import Colors, Styles

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=168, height=90)

# Left Panel: Hierarchical Source Tree
tree_panel = Panel(
    "ソースツリー",
    "src/drawlib/",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral.patch(shape_line_width=1.2),
    text_style=Styles.DarkBold.patch(text_size=11.5),
    description_style=Styles.Muted.patch(text_size=10.0),
    icon=phosphor.folder_open,
    icon_style=Styles.PrimaryBold,
    header_variant="filled",
    header_height=8.5,
)
tree_panel.draw((4.5, 5.0), width=56.5, height=80.0, align="bottom_left")

TreeNode.register_drawing_item(
    name="ch02_dir_ja",
    location="before",
    padding_width=4.0,
    function=phosphor.folder,
    style=Styles.Primary.patch(icon_color=Colors.Primary),
    args={"width": 2.7},
)
TreeNode.register_drawing_item(
    name="ch02_py_ja",
    location="before",
    padding_width=4.0,
    function=phosphor.file_py,
    style=Styles.Dark.patch(icon_color=Colors.Dark),
    args={"width": 2.7},
)

root = TreeNode(
    "src/drawlib/ (434 ファイル)",
    text_style=Styles.DarkBold.patch(text_size=9.8),
    line_style=Styles.Muted.patch(line_width=1.0),
    line_horizontal_margin=2.5,
    line_horizontal_length=2.5,
    line_vertical_margin=4.4,
    children=[
        TreeNode(
            "_core/ (58 ファイル)",
            text_style=Styles.DarkBold.patch(text_size=9.8),
            children=[
                TreeNode("l1_core (6) & l2_types (8)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
                TreeNode("l3_colors..external (21)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
                TreeNode("l4_canvas/ (22) + root (1)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
            ],
        ).set_drawing_item("ch02_dir_ja"),
        TreeNode("_builder/ (42 ファイル)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("_diagrams/ (56 ファイル)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("_preset_styles+colors (10)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("_smartarts/ (28 ファイル)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("_charts/ (46 ファイル)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("_slide/ + _templates/ (27)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("_cli/ + server + rules (31)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("_graph/ + _anim/ (22)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("_icons/ + _assets (76)", text_style=Styles.Dark.patch(text_size=9.8)).set_drawing_item("ch02_dir_ja"),
        TreeNode("*.py 公開ファサード (38)", text_style=Styles.DarkBold.patch(text_size=9.8)).set_drawing_item("ch02_py_ja"),
    ],
).set_drawing_item("ch02_dir_ja")
root.draw(xy=(7.5, 72.8))

# Right Panel: Reconciled Module Inventory Table
table_panel = Panel(
    "モジュール構成と責務",
    "434 ファイル · 91,212 LOC",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral.patch(shape_line_width=1.2),
    text_style=Styles.DarkBold.patch(text_size=11.5),
    description_style=Styles.Muted.patch(text_size=10.0),
    icon=phosphor.stack,
    icon_style=Styles.PrimaryBold,
    header_variant="filled",
    header_height=8.5,
)
table_panel.draw((64.0, 5.0), width=99.5, height=80.0, align="bottom_left")

inv_table = Table(
    cell_style=Styles.White,
    text_style=Styles.Dark.patch(text_size=9.5),
    header_cell_style=Styles.PrimaryFlat,
    header_text_style=Styles.WhiteBold.patch(text_size=9.8),
    border_style=Styles.MutedThin,
)
inv_table.set_style_cell_evenodd(
    even_color=Colors.Light,
    even_text_style=Styles.Dark.patch(text_size=9.5),
    odd_color=Colors.White,
    odd_text_style=Styles.Dark.patch(text_size=9.5),
)
inv_table.set_style_cell_header(
    background_color=Colors.Primary,
    text_style=Styles.WhiteBold.patch(text_size=9.8),
)
inv_table.set_style_cell(
    background_color=Styles.PrimaryNeutral.shape_fill_color or Colors.Light,
    text_style=Styles.DarkBold.patch(text_size=9.5),
    rows=[12],
)
inv_table.set_style_border(
    top=Styles.Dark.patch(line_width=1.2),
    top2=Styles.Dark.patch(line_width=1.0),
    bottom=Styles.Dark.patch(line_width=1.2),
    left=Styles.Dark.patch(line_width=1.0),
    right=Styles.Dark.patch(line_width=1.0),
    between_rows=Styles.MutedThin,
    between_columns=Styles.MutedThin,
)

inv_data = [
    ["パッケージ / 領域", "件数", "LOC", "主なアーキテクチャ責務"],
    ["_builder/", "42", "16,219", "設定・SQLite WAL・並列・各種コンパイラ"],
    ["_core/ (l1..l4)", "58", "13,641", "設定・型定義・L3 アセット・L4 キャンバス"],
    ["_diagrams/", "56", "13,147", "6 種ダイアグラム（構成・フロー・UML・ER）"],
    ["_preset_styles + _colors", "10", "12,997", "セマンティックトークン・Google/モノクロ配色"],
    ["_smartarts/", "28", "8,680", "18 種 SmartArt（表・ツリー・地図・KPI 等）"],
    ["_charts/", "46", "7,283", "10 種チャート（Box・HeatmapOverlay 等）"],
    ["drawlib/*.py ファサード", "38", "6,062", "PEP 562 遅延公開 API とサブファサード"],
    ["_slide/ + _templates/", "27", "5,764", "16:9 HTML/PDF/PPTX と 6 種テンプレート"],
    ["_cli/ + server + _rules", "31", "3,339", "9 種 Typer CLI・プレビュー検証・AI ルール"],
    ["_graph/ + _anim/", "22", "3,139", "5 種決定論的グラフ配置・WebP アニメ"],
    ["_icons/ + _assets", "76", "941", "34 アイコン群・SHA-256 zip マニフェスト"],
    ["合計 (src/drawlib/)", "434", "91,212", "100% 型付・L1〜L5 境界違反ゼロ"],
]
inv_table.draw_flexible(
    xy=(66.5, 73.8),
    column_widths=[27.0, 7.0, 11.0, 49.5],
    row_heights=[5.3] + [5.0] * 11 + [5.4],
    data=inv_data,
    align="top_left",
)

save()
```

---

## 2.1 システムプロファイルと物理モジュールインベントリ

Drawlib は **プログラマティック Python ライブラリ（`drawlib.*`）** と **ヘッドレスコンパイラ CLI（`drawlib`）** の二面を備え、Python `>=3.11`（`3.11〜3.14`、`uv` / `uv_build` PEP 621 管理）上で動作します。描画・出版基盤は、左下原点 `(0, 0)` のデカルト座標 2D ベクター／ラスター描画を担う **Matplotlib（`>=3.8`）・Pillow（`>=13.0.0`）・NumPy（`>=1.26`）** に、**Pydantic v2（`>=2.8`）**（`@validate_call` とイミュータブル `BaseModel` 設定）、**Typer（`>=0.12.0`）& Rich（`>=13.0.0`）**（9 コマンド CLI）、**markdown-it-py（`>=3.0`）・Jinja2（`>=3.1`）・Pygments（`>=2.18`）・MarkupSafe（`>=2.1`）**（Markdown/HTML/Jupyter コンパイル）、**Playwright（`>=1.49.0`）**（ヘッドレス Chromium による A4 PDF・スライド描画）、**python-docx（`>=1.2.0`）& python-pptx（`>=1.0.2`）**（Office OpenXML 出力）、および **標準ライブラリ `sqlite3`**（`.drawlib/cache.db` インクリメンタル SHA-256 キャッシュ）を組み合わせています。

| パッケージ / サブシステム | ファイル数 | LOC | 階層 | 主な責務 |
| :--- | :---: | :---: | :---: | :--- |
| `src/drawlib/_builder/` | 42 | 16,219 | **L6** | `drawlib.toml` 設定読込、SQLite WAL キャッシュ、並列事前描画、HTML/PDF/DOCX/Jupyter/MD/Image コンパイラ |
| `src/drawlib/_core/`（`l1..l4`） | 58 | 13,641 | **L1–L4** | `l1_core`（6）、`l2_types`（8）、`l3_*` サブシステム（21）、`l4_canvas`（22）、ルート（1） |
| `src/drawlib/_diagrams/` | 56 | 13,147 | **L5** | 6 種テクニカルダイアグラム（`Architecture`, `Flow`, `Sequence`, `Class`, `ER`, `State`） |
| `src/drawlib/_preset_styles` + `_preset_colors` | 10 | 12,997 | **L3** | セマンティック・スタイルトークンと `Default` / `Google` / `Monochrome` パレット |
| `src/drawlib/_smartarts/` | 28 | 8,680 | **L5** | 18 種 SmartArt（`Table`, `TreeNode`, `MindMapNode`, `Roadmap`, `KpiCards`, `GeoMap`, `Calendar` 等） |
| `src/drawlib/_charts/` | 46 | 7,283 | **L5** | `BoxChart` と `HeatmapOverlay` を含む 10 種定量チャート |
| `src/drawlib/*.py` ファサード（`charts/`, `diagrams/`） | 38 | 6,062 | **L7** | PEP 562 遅延ロード公開 API ファサード（`__init__.py`, `tools.py`, 各ドメイン公開窓口） |
| `src/drawlib/_slide/` + `_templates/` | 27 | 5,764 | **L5–L6** | 16:9 HTML/PDF/PPTX スライドコンパイラと Jupyter を含む 6 種プロジェクトテンプレート |
| `src/drawlib/_cli/` + `_http_server` + `_rules` | 31 | 3,339 | **L6–L7** | 9 種 Typer CLI モジュール、`--check` リンク検証付きプレビューサーバー、組込み AI ルール |
| `src/drawlib/_graph/` + `_anim/` | 22 | 3,139 | **L5** | 5 種決定論的グラフレイアウトソルバーおよびマルチフレーム WebP アニメーション |
| `src/drawlib/_icons/` + `_assets` | 76 | 941 | **L3 / L5** | 34 種アイコンスイート（アイコン／アセット管理 75 + `_cached_assets` 初期化 1）と SHA-256 zip マニフェスト |
| **合計（`src/drawlib/`）** | **434** | **91,212** | **L1–L7** | **`317` クラス · `2,089` 関数 · `155` テストファイル · `100%` 型付 · コア境界違反ゼロ** |

外部ランタイム連携は以下の 4 境界に明確にカプセル化されています。
1. **GitHub Releases アセット配布（`src/drawlib/_core/l3_external/_package.py`・`src/drawlib/_release_assets.py`）**: ネットワーク通信前に `pkg.files` でファイル存在を検証し、`yuichi110/drawlib` から 83 種のフォント・アイコン・GeoJSON 地図 `.zip` パッケージを SHA-256 検証＋アトミック展開で遅延取得します。
2. **Playwright ヘッドレス Chromium（`src/drawlib/_builder/_common/browser.py`）**: クロスプラットフォームの `fcntl`/`msvcrt` OS ロックでブラウザ準備・A4 PDF 改ページ出力・16:9 スライド DOM／ラスター書き出しを調停します。
3. **Google Fonts および Google Colaboratory**: 生成 HTML・Jupyter ノートブック向けの任意フォントリンクおよび Colab 起動リンクを提供します。
4. **PyPI / TestPyPI 配布**: `uv_build` による PEP 621 ビルドと `./dcli docker test` によるクリーンルーム検証を実施します。

---

## 2.2 多層アーキテクチャ、依存境界およびリスク・ホットスポット

Drawlib は全 `434` モジュールを **6 つの記録済みアーキテクチャ階層（`L1-L2`, `L3`, `L4`, `L5`, `L6`, `L7`）** に分離しています。
- **コア境界違反ゼロ**: 描画コア層（`L1-L2 -> L3 -> L4`）およびドメイン可視化ライブラリ（`L5`）は、PEP 562 遅延公開ファサード（`L7`）の背後で厳格な単方向依存を維持しています。`40` 件の型参照サイクルはすべて `if TYPE_CHECKING:` で保護されており実行時影響はゼロです。
- **局所化された 8 件の静的循環インポート（`ARCH-02` 改善対象）**: 静的／実行時の循環インポートは 2 領域に限定されています。L6 ビルダー制御の **6 件**（`src/drawlib/_builder/_common/parallel.py` 内のワーカー関数内遅延インポートによる上位ビルダー参照 5 件と、`compiler/html.py <-> compiler/jupyter.py` 間のアセット解決ヘルパー相互参照 1 件）、および `src/drawlib/_diagrams/{architecture,flow}` 内の軽微な兄弟サイクル **2 件**（`_edge.py <-> _junction.py`）です。`parallel.py` を `_builder/_common` の上位へ引き上げ、共通 favicon/logo 解決ヘルパーを `compiler/base.py` へ集約することで完全非循環グラフを達成できます。

```drawlib align=center code=hide file=ch02_layer_dependency_heatmap_ja.png caption="図 2.2 — 6 層アーキテクチャ依存関係と PNI リスク・ホットスポット分布（最高値 1.00 × 8 モジュール）"
from drawlib.canvas import save, setup
from drawlib.charts.heatmap import HeatmapOverlay
from drawlib.diagrams.class_diagram import ClassDiagram, ClassNode
from drawlib.fonts import FontJapanese
from drawlib.styles import Colors, Styles

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=168, height=96)

cd = ClassDiagram(
    node_style=Styles.Neutral.patch(text_size=9.5),
    header_style=Styles.PrimaryNeutral.patch(text_color=Colors.Dark, text_size=9.8),
    edge_style=Styles.DarkBold,
    edge_text_style=Styles.Dark.patch(text_size=9.5),
    title="6 層アーキテクチャ依存構造と PNI モジュールリスク・ヒートマップ",
    title_style=Styles.DarkBold.patch(text_size=12.5),
)

# Row 1: L7 Public Facades & CLI, L6 Compilers (Hotspot), L6 Exporters & Parallel (Hotspot)
l7_facades = cd.add(
    ClassNode(
        "L7: 公開ファサード & CLI",
        width=47.0,
        header_style=Styles.PrimaryFlat.patch(text_color=Colors.White, text_size=9.8),
    )
    .add_attribute("facades", "drawlib/*.py (38件)")
    .add_attribute("_cli", "9種Typer CLI / tools.py"),
    xy=(29.5, 78.0),
)
l6_compilers = cd.add(
    ClassNode(
        "L6: HTML・画像ビルダー",
        width=47.0,
        header_style=Styles.SecondaryNeutral.patch(text_color=Colors.Dark, text_size=9.8),
    )
    .add_attribute("compiler/html.py", "1,989 LOC · risk=1.00")
    .add_attribute("image_builder.py", "1,304 LOC · risk=1.00"),
    xy=(84.0, 78.0),
)
l6_exporters = cd.add(
    ClassNode(
        "L6: 出力器 & 並列処理",
        width=47.0,
        header_style=Styles.SecondaryNeutral.patch(text_color=Colors.Dark, text_size=9.8),
    )
    .add_attribute("docx / jupyter", "988/908 LOC · risk=1.00")
    .add_attribute("parallel.py", "851 LOC · risk=1.00 (5循環)"),
    xy=(138.5, 78.0),
)

# Row 2: L5 Visual Domains, L5/L6 Support, L5 Slide Compiler (Hotspot)
l5_domains = cd.add(
    ClassNode("L5: ドメイン可視化群", width=47.0)
    .add_attribute("描画群", "_diagrams (6), _charts (10)")
    .add_attribute("部品群", "_smartarts (18), _icons (34)"),
    xy=(29.5, 51.5),
)
l5_support = cd.add(
    ClassNode("L5/L6: グラフ・アニメ・配信", width=47.0)
    .add_attribute("配置/動画", "_graph (5), _anim (WebP)")
    .add_attribute("配信基盤", "_templates (6), _http_server"),
    xy=(84.0, 51.5),
)
l5_slide = cd.add(
    ClassNode(
        "L5: 16:9 スライドコンパイラ",
        width=47.0,
        header_style=Styles.SecondaryNeutral.patch(text_color=Colors.Dark, text_size=9.8),
    )
    .add_attribute("_slide/compiler.py", "957 LOC · risk=1.00")
    .add_attribute("出力形式", "HTML/PDF/.pptx (Chromium)"),
    xy=(138.5, 51.5),
)

# Row 3: L4 Canvas & Shape Builders (Hotspot), L3 Core Subsystems, L1-L2 Foundation
l4_canvas = cd.add(
    ClassNode("L4: キャンバス & 図形群", width=47.0)
    .add_attribute("_symbol_builders", "1,299 LOC · risk=1.00")
    .add_attribute("_container_builders", "982 LOC · risk=1.00"),
    xy=(29.5, 25.0),
)
l3_core = cd.add(
    ClassNode("L3: コア基盤 & アセット", width=47.0)
    .add_attribute("基盤群", "色・フォント・Dimage・数学")
    .add_attribute("_release_assets", "83種 SHA-256 アセット"),
    xy=(84.0, 25.0),
)
l1_l2 = cd.add(
    ClassNode("L1–L2: 基礎設定 & 型定義", width=47.0)
    .add_attribute("l1_core", "設定・ログ・パス解決")
    .add_attribute("l2_types", "Pydantic v2 厳格型モデル"),
    xy=(138.5, 25.0),
)

# Downward & Orchestration Dependency Edges
cd.connect(l7_facades, l6_compilers, "dependency", start_side="right", end_side="left")
cd.connect(l7_facades, l5_domains, "dependency", start_side="bottom", end_side="top")
cd.connect(l6_compilers, l6_exporters, "dependency", start_side="right", end_side="left")
cd.connect(l6_compilers, l5_support, "dependency", start_side="bottom", end_side="top")
cd.connect(l6_exporters, l5_slide, "dependency", start_side="bottom", end_side="top")
cd.connect(l5_slide, l5_support, "dependency", start_side="left", end_side="right")
cd.connect(l5_support, l5_domains, "dependency", start_side="left", end_side="right")
cd.connect(l5_domains, l4_canvas, "dependency", start_side="bottom", end_side="top")
cd.connect(l4_canvas, l3_core, "dependency", start_side="right", end_side="left")
cd.connect(l3_core, l1_l2, "dependency", start_side="right", end_side="left")

cd.draw(xy=(0.0, 0.0))

# Thermal Risk HeatmapOverlay (exact blueprint risk_score = 1.00 hotspots)
overlay = HeatmapOverlay(
    styles=[Styles.PrimaryNeutral, Styles.WarningFlat, Styles.DangerFlat],
    mode="smooth",
    blend_mode="max",
    min_value=0.0,
    max_value=1.0,
    max_alpha=0.40,
    show_contour_lines=False,
)
overlay.add_spot((84.0, 78.0), value=1.00, radius=18.5)    # compiler/html.py & image_builder.py
overlay.add_spot((138.5, 78.0), value=1.00, radius=18.5)   # exporter_docx, exporter_jupyter, parallel.py
overlay.add_spot((138.5, 51.5), value=1.00, radius=16.5)   # _slide/compiler.py
overlay.add_spot((29.5, 25.0), value=1.00, radius=17.0)    # _symbol_builders & _container_builders
overlay.draw(xy=(0.0, 0.0))
overlay.draw_colorbar(
    xy=(44.0, 5.8),
    text_style=Styles.Dark.patch(text_size=9.8),
    length=80.0,
    thickness=2.2,
    num_ticks=5,
    value_format="{:.2f}",
    label="PNI モジュールリスクスコア（最高値 1.00 × 8 件: L6 ビルダー・L5 スライド・L4 図形）",
)

save()
```

### アーキテクチャ階層契約（`L7 -> L1-L2`）

| 階層 | アーキテクチャ層 | 物理パス | 許可される依存先 |
| :---: | :--- | :--- | :--- |
| **L7** | **公開ファサード & CLI 配信層** | `src/drawlib/__init__.py`, `__main__.py`, `tools.py`, `charts/`, `diagrams/`, `_cli` | `L1–L6`、`typer`、`rich` |
| **L6** | **マルチターゲット文書ビルダー & アセット基盤** | `src/drawlib/_builder`, `_templates`, `_http_server`, `_rules` | `L1–L5`、`markdown-it-py`、`jinja2`、`playwright`、`python-docx` |
| **L5** | **ドメイン可視化コンポーネント群** | `src/drawlib/_icons`, `_smartarts`, `_charts`, `_diagrams`, `_graph`, `_anim`, `_slide` | `L1–L4`、`python-pptx` |
| **L4** | **キャンバス描画エンジン** | `src/drawlib/_core/l4_canvas` | `L1–L3`、`matplotlib` |
| **L3** | **コアサブシステム & アセットエンジン** | `src/drawlib/_core/l3_*`, `_preset_colors`, `_preset_styles`, `_release_assets.py` | `L1–L2`、`pillow>=13.0.0`、`numpy` |
| **L1–L2** | **コア基盤 & 型定義** | `src/drawlib/_core/l1_core`, `_core/l2_types` | Python 標準ライブラリおよび `pydantic` のみ |

### リスク・ホットスポット一覧（`risk_score = 1.00`）

| 順位 | モジュールパス | 階層 | LOC | リスク値 | 検出件数 | 該当ルール |
| :---: | :--- | :---: | :---: | :---: | :--- | :--- |
| **1** | `src/drawlib/_builder/doc_builder/compiler/html.py` | L6 | 1,989 | `1.00` | 中 18 件 | `common/architecture`, `common/maintainability` |
| **2** | `src/drawlib/_builder/image_builder.py` | L6 | 1,304 | `1.00` | 中 15 件 | `common/maintainability` |
| **3** | `src/drawlib/_core/l4_canvas/_shapes/_symbol_builders.py` | L4 | 1,299 | `1.00` | 中 9 件 | `common/maintainability` |
| **4** | `src/drawlib/_builder/doc_builder/exporter_docx.py` | L6 | 988 | `1.00` | 中 7 件 | `common/maintainability` |
| **5** | `src/drawlib/_core/l4_canvas/_shapes/_container_builders.py` | L4 | 982 | `1.00` | 中 9 件 | `common/maintainability` |
| **6** | `src/drawlib/_slide/compiler.py` | L5 | 957 | `1.00` | 中 11 件 | `common/maintainability` |
| **7** | `src/drawlib/_builder/doc_builder/exporter_jupyter.py` | L6 | 908 | `1.00` | 中 7 件 | `common/maintainability` |
| **8** | `src/drawlib/_builder/_common/parallel.py` | L6 | 851 | `1.00` | 中 8 件・低 1 件 | `common/architecture`, `common/maintainability`, `common/runtime_verification` |

---

## 2.3 実行フロー、状態管理および並行処理モデル

```drawlib align=center code=hide file=ch02_execution_flows_roadmap_ja.png caption="図 2.3 — 記録済みランタイム実行パイプラインと状態・永続化・ロック設計（v0.3.15）"
from drawlib.canvas import save, setup
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import CardList, Panel, Roadmap
from drawlib.styles import Styles

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=168, height=86)

# Left Panel: 3 Runtime Execution Flows Roadmap
flows_panel = Panel(
    "ランタイム実行フロー",
    "v0.3.15 の 3 主要ライフサイクル",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral.patch(shape_line_width=1.2),
    text_style=Styles.DarkBold.patch(text_size=11.5),
    description_style=Styles.Muted.patch(text_size=10.0),
    icon=phosphor.git_branch,
    icon_style=Styles.PrimaryBold,
    header_variant="filled",
    header_height=8.5,
)
flows_panel.draw((5.0, 5.0), width=97.0, height=76.0, align="bottom_left")
f_xy, f_w, f_h = flows_panel.get_content_box(
    (5.0, 5.0),
    width=97.0,
    height=76.0,
    padding=(3.0, 2.8),
)

rm = Roadmap(
    style=Styles.White,
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Dark.patch(text_size=9.6),
    spine_style=Styles.DarkBold,
    badge_style=Styles.SecondaryNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=10.0),
    icon_style=Styles.PrimaryBold,
    direction="vertical",
    curve_bend=0.0,
    card_shape="rounded_rect",
    spacing=2.6,
)
rm.add(
    "1. スタンドアロン Python 描画ライフサイクル",
    "PEP 562 遅延ロード -> setup() デカルト(0,0) -> Pydantic 検証描画;\nSHA-256 _release_assets.py -> save() PNG/WebP 出力 & clear()",
    badge_text="F1",
    icon=phosphor.code,
    badge_style=Styles.PrimaryFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=10.0),
)
rm.add(
    "2. マルチターゲット文書・スライド・Jupyter ビルド",
    "build.py -> drawlib.toml -> parallel.py + SQLite WAL キャッシュ;\nHTML/PDF/DOCX/PPTX/.ipynb（Chromium・Dry-Run 対応）",
    badge_text="F2",
    icon=phosphor.book_open,
)
rm.add(
    "3. AI マルチモーダル視覚検証 & ローカル確認ループ",
    "drawlib show -g: 10/5u グリッドと [Geometry Warning] 出力;\ndrawlib serve --check: 相対リンクと画像を自動検証",
    badge_text="F3",
    icon=phosphor.eye,
)
rm.draw(f_xy, width=f_w, height=f_h)

# Right Panel: State, Storage & Concurrency Architecture
state_panel = Panel(
    "状態・ストレージ",
    "WAL · ロック",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral.patch(shape_line_width=1.2),
    text_style=Styles.DarkBold.patch(text_size=11.5),
    description_style=Styles.Muted.patch(text_size=10.0),
    icon=phosphor.database,
    icon_style=Styles.PrimaryBold,
    header_variant="filled",
    header_height=8.5,
)
state_panel.draw((106.0, 5.0), width=57.0, height=76.0, align="bottom_left")
s_xy, s_w, s_h = state_panel.get_content_box(
    (106.0, 5.0),
    width=57.0,
    height=76.0,
    padding=(2.8, 2.6),
)

state_cards = CardList(
    style=Styles.White,
    text_style=Styles.DarkBold.patch(text_size=10.0),
    description_style=Styles.Dark.patch(text_size=9.5),
    badge_shape="rounded_rect",
    badge_style=Styles.PrimaryNeutral,
    badge_text_style=Styles.PrimaryBold.patch(text_size=9.8),
    direction="vertical",
    spacing=2.0,
)
state_cards.add(
    "アクティブキャンバス状態",
    "l4_canvas/_canvas.py 単独管理;\nsetup()/clear() と Styles 参照",
    badge_text="M1",
)
state_cards.add(
    "SQLite WAL キャッシュ",
    ".drawlib/cache.db に SHA-256 鍵\nPNG/WebP を保存・上限削除",
    badge_text="D1",
)
state_cards.add(
    "アトミック・アセット格納",
    "_cached_assets/（83 zip）;\n一時ファイル + os.replace() 保護",
    badge_text="D2",
)
state_cards.add(
    "並列処理 & ブラウザロック",
    "ProcessPoolExecutor 逐次代替;\nfcntl/msvcrt Chromium ロック",
    badge_text="C1",
)
state_cards.draw(s_xy, width=s_w, height=s_h)

save()
```

- **実行エントリーポイント**: ライブラリ利用者は `src/drawlib/__init__.py`・`src/drawlib/canvas.py`・`src/drawlib/tools.py` から呼び出し、CLI 自動化は `src/drawlib/__main__.py:main` -> `src/drawlib/_cli/_drawlib.py:app` および `src/drawlib/_cli/commands/build.py:build_app` を経由して 9 コマンド群（`init`, `build`, `show`, `serve`, `cache`, `css`, `styles`, `colors`, `rules`）を実行します。
- **状態管理・永続化モデル**:
  1. **アクティブキャンバスとテーマプロキシ**: `src/drawlib/_core/l4_canvas/_canvas.py` のプロセス内キャンバスシングルトンを `setup()` / `save()` / `clear()` で初期化・破棄し、`src/drawlib/_core/l3_styles` のアクティブ `Styles`/`Colors` プロキシと連動します。
  2. **コンテンツアドレス型 SQLite WAL キャッシュ**: `.drawlib/cache.db`（`src/drawlib/_builder/_common/cache.py` の `BuildImageCache` / `CliImageCache`）が SHA-256 ハッシュをキーに描画済み PNG/WebP バイナリを上限付きで保持します。
  3. **アトミックなローカルアセットキャッシュ**: `src/drawlib/_cached_assets/{fonts,fonticons,icons,maps,rules}` は一時ファイル書き込み＋`os.replace()` と OS ファイルロックにより安全に展開されます。
  4. **ヘッドレス Chromium 調停**: Playwright ブラウザ取得・起動は `src/drawlib/_builder/_common/browser.py` のクロスプラットフォーム `fcntl`/`msvcrt` ロックで保護されています。
- **エラー制御と並行モデル**: 公開描画・ビルダー API は Pydantic（`@validate_call` およびイミュータブル `BaseModel`）で入力を即時検証し、契約違反時には明示的な `ValueError` / `FileNotFoundError` / `RuntimeError`（`jupyter` プロジェクトへの非対応ターゲット指定時の `ValueError` ガードを含む）を送出します。複数図版ブロックの事前描画は `src/drawlib/_builder/_common/parallel.py` の `ProcessPoolExecutor` で並列化されつつ単一プロセス逐次フォールバックと SQLite WAL 並行アクセスを備え、アセット展開・ブラウザ準備の OS ロックと併せてマルチワーカー破損を防止しています。
