# 4. 監査パイプライン（DAG）・標準適合・検出事項

本章では、以降の技術詳細ディープダイブに先立ち、**Drawlib v0.3.15**（`wf-0c8d30b2`、**86/100・Grade A**）の監査透明性と再現性を確立します。**実行済み 8 ステージのワークフロー DAG**（全 `18` アクション / `12` 論理ステージ中スキップ `0` 件）、**検査範囲と実行ツール**、**7 軸決定的ベースライン基準点（`±10 pt`）**、**8 監査ステップ別スコア**（`88`〜`96`）、**全 17 ルール適合マトリクス**（`0 FAIL · 4 WARN · 12 PASS · 1 N/A`）、**462 件の検出内訳・AI トリアージ記録・`.pni/pni.toml` 免除設定 5 件**、および**機械可読な監査証跡アーティファクト一覧**を網羅します。

```drawlib align=center code=hide file=ch04_executed_audit_dag_ja.png caption="実行済み full_audit パイプライン DAG（wf-0c8d30b2: 18 アクション / 12 論理ステージ・スキップ 0）と検査範囲"
from drawlib.canvas import save, setup
from drawlib.graph import LayerGraph
from drawlib.icons import phosphor
from drawlib.lines import lines
from drawlib.shapes import rectangle
from drawlib.styles import Colors, Styles
from drawlib.text import text

setup(width=206, height=108)

# 1. Header Title & Mode Legend
text(
    (5.5, 103.5),
    "実行済み full_audit パイプライン DAG（wf-0c8d30b2・スキップ 0）",
    style=Styles.DarkBold.patch(halign="left", text_size=11.8),
)

legend_items = [
    (135.0, "ASK", Styles.Neutral, Styles.DarkBold),
    (152.5, "HYBRID", Styles.PrimaryNeutral, Styles.PrimaryBold),
    (172.5, "AI", Styles.SecondaryNeutral, Styles.DarkBold),
    (189.5, "FOCAL", Styles.PrimaryFlat, Styles.WhiteBold),
]
for lx, label, box_style, txt_style in legend_items:
    rectangle((lx, 103.5), width=14.5, height=4.6, style=box_style.patch(shape_r=1.0))
    text((lx, 103.5), label, style=txt_style.patch(text_size=9.5))

# 2. Compute 8-Node LR Pipeline DAG with LayerGraph
g = LayerGraph(
    direction="LR",
    rank_sep=6.6,
    node_sep=4.8,
    edge_routing="orthogonal",
    default_node_width=27.0,
    default_node_height=19.0,
)

nodes_spec = [
    ("confirm_plan", "ASK · 完了", "計画承認", "en,ja PDF+HTML\n計画承認 (act-01)", Styles.Neutral, False),
    ("repo_and_deps", "HYBRID · 96", "構造・依存監査", "434 src · 155 test\n13依存 (act-02,03)", Styles.PrimaryNeutral, False),
    ("ast_and_quality", "HYBRID · 88", "AST・品質解析", "91.2k LOC · 0シンク\nTree-sitter (04,05)", Styles.PrimaryNeutral, False),
    ("runtime_verification", "HYBRID · 96", "実行環境検証", "Docker オフライン\n1,480合格 · 86.8%", Styles.PrimaryNeutral, False),
    ("security_audit", "HYBRID · 94", "セキュリティ監査", "Trivy 0.69.3 fs+img\nCRIT/HI 0 · 秘密 0", Styles.PrimaryNeutral, False),
    ("arch_and_domains", "AI · 完了", "構造・領域評価", "6層 · 3フロー\nLib/CLI/Sup/Test", Styles.SecondaryNeutral, False),
    ("output_score", "AI · 総合評価", "スコア・SARIF", "86/100 (Grade A)\n17ルール · 462検出", Styles.PrimaryFlat, True),
    ("create_report", "AI · 実行中", "レポート生成", "日英バイリンガル\nPDF+HTML 出力", Styles.SecondaryNeutral, False),
]

for nid, _, _, _, _, _ in nodes_spec:
    g.node(nid)

g.tier("plan", ["confirm_plan"], layer=0)
g.tier("repo", ["repo_and_deps"], layer=1)
g.tier("verify", ["ast_and_quality", "runtime_verification", "security_audit"], layer=2)
g.tier("domains", ["arch_and_domains"], layer=3)
g.tier("score", ["output_score"], layer=4)
g.tier("report", ["create_report"], layer=5)
g.cluster("parallel_verify", ["ast_and_quality", "runtime_verification", "security_audit"], padding=2.4, header_height=3.8)

edges = [
    ("confirm_plan", "repo_and_deps"),
    ("repo_and_deps", "ast_and_quality"),
    ("repo_and_deps", "runtime_verification"),
    ("repo_and_deps", "security_audit"),
    ("ast_and_quality", "arch_and_domains"),
    ("runtime_verification", "arch_and_domains"),
    ("security_audit", "arch_and_domains"),
    ("arch_and_domains", "output_score"),
    ("output_score", "create_report"),
]
for src, dst in edges:
    g.edge(src, dst)

layout = g.get_layout(width=206.0, height=74.0, margin=5.5)
y_shift = 22.0

# 3. Draw Parallel Verification Cluster Boundary
cbox = layout["parallel_verify"]
cbox_x, cbox_y = cbox.xy
rectangle(
    (cbox_x, cbox_y + y_shift),
    width=cbox.width,
    height=cbox.height,
    style=Styles.MutedDashed.patch(shape_r=2.0, shape_fill_color=Colors.Light),
)
text(
    (cbox_x, cbox.top + y_shift - 2.0),
    "並列自動検証フェーズ",
    style=Styles.MutedBold.patch(text_size=9.5),
)

# 4. Draw Orthogonal DAG Edges
edge_style = Styles.DarkBold.patch(line_width=1.4, line_arrow_head_scale=13)
for edge in layout.edges:
    shifted_pts = [(px, py + y_shift) for px, py in edge.points]
    lines(shifted_pts, arrow_head="->", style=edge_style)

# 5. Draw Stage Nodes
for nid, badge, title, detail, card_style, is_focal in nodes_spec:
    nl = layout[nid]
    cx, cy = nl.xy[0], nl.xy[1] + y_shift
    rectangle(
        (cx, cy),
        width=nl.width,
        height=nl.height,
        style=card_style.patch(shape_r=1.8),
    )
    if is_focal:
        badge_style = Styles.WhiteBold.patch(text_size=9.5)
        title_style = Styles.WhiteBold.patch(text_size=10.2)
        detail_style = Styles.White.patch(text_size=9.5)
    else:
        badge_style = Styles.PrimaryBold.patch(text_size=9.5) if "HYBRID" in badge else Styles.MutedBold.patch(text_size=9.5)
        title_style = Styles.DarkBold.patch(text_size=10.2)
        detail_style = Styles.Dark.patch(text_size=9.5)

    text((cx, cy + 6.2), badge, style=badge_style)
    text((cx, cy + 1.5), title, style=title_style)
    text((cx, cy - 4.4), detail, style=detail_style)

# 6. Bottom Inspection Scope, Exclusions & Tools Strip
rectangle(
    (103.0, 11.2),
    width=195.0,
    height=15.6,
    style=Styles.White.patch(shape_line_color=Colors.Gray3, shape_line_width=1.0, shape_r=1.6),
)
rectangle(
    (103.0, 16.8),
    width=195.0,
    height=4.4,
    style=Styles.Neutral.patch(shape_line_color=Colors.Gray3, shape_line_width=0.8, shape_r=1.0),
)
phosphor.magnifying_glass((9.2, 16.8), width=3.0, style=Styles.PrimaryBold)
text(
    (12.2, 16.8),
    "検査範囲・除外パス・実行済み決定的ツール（Git: main@28aff03e · Python >=3.11 · pydantic / typer / pytest）",
    style=Styles.DarkBold.patch(halign="left", text_size=9.6),
)
text(
    (8.0, 11.4),
    "対象: src/drawlib (434), tests/drawlib (155), README.md",
    style=Styles.Dark.patch(halign="left", text_size=9.5),
)
text(
    (8.0, 6.4),
    "除外: **/*_generated.py, docs/**, docs_src/**, reports/**, output_tests/**",
    style=Styles.Muted.patch(halign="left", text_size=9.5),
)
text(
    (108.0, 11.4),
    "静的解析: project_inspect (Python) · tree-sitter AST (+111 DSL)",
    style=Styles.Dark.patch(halign="left", text_size=9.5),
)
text(
    (108.0, 6.4),
    "実行・SCA: Docker --network=none (Py 3.12) · Trivy 0.69.3 (fs+img)",
    style=Styles.Muted.patch(halign="left", text_size=9.5),
)

save()
```

---

## 4.1 実行済み監査パイプライン（DAG）・検査範囲・ツール

PNI501 v0.2.0 の `full_audit` ワークフロー（`wf-0c8d30b2`）は、**全 18 アクション・12 論理ステージをスキップ `0` 件ですべて完走**しました。静的リポジトリ検査、Tree-sitter による AST および付随 DSL 解析、完全オフライン（`--network=none`）Docker コンテナ実行テスト、Trivy 0.69.3 によるファイルシステム＋ビルド済みイメージのスキャンをすべて完了したうえで、AI 総合評価とベースライン基準スコアリングを実施しています。

| 順序 | 論理ステージ（`DAG ノード`） | 実行モード・状態 | 対応アクション | ルール数 | 検証済みステージ成果 |
| :---: | :--- | :---: | :--- | :---: | :--- |
| **1** | `confirm_plan` | **`ASK` · `完了`** | `act-01` | `0` | Python ライブラリ＆CLI 監査計画、既存 `.pni/pni.toml` 免除 5 件、日英（`en,ja`）PDF＋HTML 出力を承認。 |
| **2** | `repo_and_deps` | **`HYBRID` · `完了`** | `act-02, act-03` | `5` | ソース `434` / テスト `155`、SemVer `>=` 実行時依存 `13` 件、OpenSSF ガバナンス（`LICENSE`, `SECURITY.md`, Dependabot）確認、ステップスコア **`96/100 (S)`**。 |
| **3** | `ast_and_quality` | **`HYBRID` · `完了`** | `act-04, act-05` | `8` | `91,212` LOC（`2,089` 関数）＋付随 DSL `111` ファイルを Tree-sitter 解析。型付与 `100.0%`、境界違反 `0`、未免除シンク `0`、ステップスコア **`88/100 (A)`**。 |
| **4** | `runtime_verification` | **`HYBRID` · `完了`** | `act-06, act-07` | `2` | Docker `--network=none`（Python 3.12）：ビルド `138.75s` 合格、`1,480/1,485` 合格（失敗 `0`・環境スキップ `5`）、行 `86.8%` / 分岐 `75.8%` カバレッジ、スモーク `1.79s`、スコア **`96/100 (S)`**。 |
| **5** | `security_audit` | **`HYBRID` · `完了`** | `act-08, act-09` | `2` | Trivy `0.69.3`（`fs`＋解決済み `.pni/dockerfiles/Dockerfile` イメージ）：CRIT/HIGH `0` 件、Drawlib 依存 CVE `0` 件、設定不備 `0` 件、秘密漏洩 `0` 件、スコア **`94/100 (S)`**。 |
| **6** | `arch_and_domains` | **`AI` · `完了`** | `act-10..act-16` | `10` | 根拠付きアーキテクチャ記録（`6` 層・`3` 実行フロー）＋4 領域監査：ライブラリ衛生（`94`）、CLI ガイドライン（`93`）、サプライチェーン（`95`）、テスト健全性（`95`）。 |
| **7** | `output_score` | **`AI` · `総合評価`** | `act-17` | `0` | 基準点アンカー 7 軸スコア＆SARIF 生成：総合 **`86/100 (Grade A)`**、全 `17` ルール（`0 FAIL`, `4 WARN`, `12 PASS`, `1 N/A`）、`462` 検出、`10` 件の AI 再分類。 |
| **8** | `create_report` | **`AI` · `実行中`** | `act-18` | `0` | 日英バイリンガル（`en`, `ja`）Drawlib A4 PDF＋HTML レポートの生成と視覚グリッド検証。 |

### 検査範囲・除外パス・実行済みツール

- **検査対象パス**: ルート `.` ・ ソース `['src/drawlib']` ・ テスト `['tests/drawlib']` ・ ドキュメント `['README.md']`
- **除外パス**: `['**/*_generated.py', 'docs/**', 'docs_src/**', 'reports/**', 'output_tests/**']`
- **言語・フレームワーク・リビジョン**: 主要言語 `python`（`>=3.11`） ・ フレームワーク `['pydantic', 'typer', 'pytest']` ・ Git リビジョン `main@28aff03e`
- **実行済み決定的ツール**:
  1. `project_inspect (python)` — PEP 621 メタデータ、依存衛生、CI ワークフロー権限、ガバナンス整備、Git 履歴の検証。
  2. `tree-sitter AST (python + 付随 DSL 111 ファイル)` — 型注釈、docstring、SIG 複雑度、インポート循環、付随 DSL SAST（`dockerfile=3`, `css=19`, `yaml=9`, `json=77`, `toml=1`, `xml=2`）。
  3. `container runtime harness (docker: .pni/dockerfiles/Dockerfile, Python 3.12, --network=none)` — クリーンルームビルド、`pytest` + `pytest-cov`、CLI/ライブラリ疎通スモーク検証（非 root `USER pni`, `UID 10001`）。
  4. `Trivy 0.69.3 (docker: fs + resolved image)` — SCA 脆弱性スキャン、Dockerfile IaC 検査、秘密情報検出。

---

## 4.2 決定的ベースライン基準点（`±10 pt`）と監査ステップ別スコア

PNI501 v0.2.0 では、定性的な AI スコア調整幅をすべて決定的アナライザのベースラインから **`±10` 点以内**に厳格に制限し、実測データとの乖離を防止しています。総合スコアは決定的ベースライン **`82`** から **`+4`** 点調整された **`86/100 (Grade A)`** となり、実行済み **8 監査ステップ中 7 ステップが Grade S（`>= 90`）**を達成しています。

```drawlib align=center code=hide file=ch04_baseline_and_step_scores_ja.png caption="7 軸決定的ベースライン vs. 最終スコア（±10 pt 基準）と実行済み監査ステップ別スコア（低スコア順）"
from drawlib.canvas import save, setup
from drawlib.charts.bar import BarChart
from drawlib.icons import phosphor
from drawlib.smartarts import Panel, Table
from drawlib.styles import Colors, Styles
from drawlib.text import text

setup(width=180, height=96)

# 1. Left Zone: 7-Axis Baseline vs Final Score Table
text(
    (45.0, 91.8),
    "7 軸ベースライン vs. 最終スコア（±10 pt 基準）",
    style=Styles.DarkBold.patch(text_size=11.0),
)

axis_table = Table(
    cell_style=Styles.White,
    text_style=Styles.Dark.patch(text_size=10.0),
    header_cell_style=Styles.PrimaryFlat,
    header_text_style=Styles.WhiteBold.patch(text_size=10.2),
    border_style=Styles.MutedThin,
    has_header=True,
)

axis_table.set_style_cell_evenodd(
    even_color=Colors.Light,
    even_text_style=Styles.Dark.patch(text_size=10.0),
    odd_color=Colors.White,
    odd_text_style=Styles.Dark.patch(text_size=10.0),
)

# Highlight positive vs negative AI deltas in column 2
axis_table.set_style_cell(
    background_color=Colors.SuccessNeutral,
    text_style=Styles.SuccessBold.patch(text_size=10.0),
    rows=[1, 2, 3, 6],
    columns=[2],
)
axis_table.set_style_cell(
    background_color=Colors.WarningNeutral,
    text_style=Styles.DarkBold.patch(text_size=10.0),
    rows=[4, 5, 7],
    columns=[2],
)

# Highlight Overall summary row (row 8)
axis_table.set_style_cell(
    background_color=Colors.PrimaryNeutral,
    text_style=Styles.PrimaryBold.patch(text_size=10.2),
    rows=[8],
    columns=[0, 1, 2, 3],
)

# Re-apply header row style AFTER set_style_cell_evenodd
axis_table.set_style_cell_header(
    background_color=Colors.Primary,
    text_style=Styles.WhiteBold.patch(text_size=10.2),
)

axis_table.set_style_border(
    top=Styles.Dark.patch(line_width=1.3),
    top2=Styles.Dark.patch(line_width=1.0),
    bottom=Styles.Dark.patch(line_width=1.3),
    left=Styles.MutedThin,
    left2=Styles.MutedThin,
    right=Styles.MutedThin,
    between_columns=Styles.MutedThin,
    between_rows=Styles.MutedThin,
)

axis_rows = [
    ["健全性評価軸", "基準", "AI Δ", "最終"],
    ["アーキテクチャ", "70", "+10", "80"],
    ["コード品質", "40", "+10", "50"],
    ["型安全性", "80", "+10", "90"],
    ["テスト品質", "100", "-4", "96"],
    ["依存関係管理", "100", "-4", "96"],
    ["セキュリティ", "85", "+9", "94"],
    ["ドキュメント", "100", "-2", "98"],
    ["総合スコア", "82", "+4", "86 (A)"],
]

axis_table.draw_flexible(
    xy=(4.0, 88.4),
    column_widths=[36.0, 14.0, 14.0, 18.0],
    row_heights=[7.2] + [8.4] * 7 + [9.0],
    data=axis_rows,
    align="top_left",
)

text(
    (45.0, 8.2),
    "すべての軸で AI 調整幅は決定的ベースラインの ±10 点以内に制限",
    style=Styles.Muted.patch(text_size=9.5),
)

# 2. Right Zone: 8 Executed Audit Step Scores (Weakest at Top -> Strongest at Bottom)
right_panel = Panel(
    "監査ステップ別スコア",
    "低スコア順（7/8 が S）",
    style=Styles.White.patch(shape_line_color=Colors.Gray3, shape_line_width=1.0),
    header_style=Styles.PrimaryFlat,
    text_style=Styles.WhiteBold.patch(text_size=10.6),
    description_style=Styles.White.patch(text_size=9.5),
    icon=phosphor.chart_bar,
    icon_style=Styles.White,
    header_variant="filled",
    header_height=8.4,
)
right_panel.draw((90.0, 5.0), width=86.0, height=86.8, align="bottom_left")

step_chart = BarChart(
    axis_line_style=Styles.Muted,
    categories=[
        "Python AST 解析",
        "CLI ガイドライン",
        "脆弱性監査",
        "ライブラリ衛生",
        "サプライチェーン",
        "テスト監査",
        "リポジトリ構造",
        "コンテナ実行検証",
    ],
    width=54.0,
    height=69.5,
    orientation="horizontal",
    bar_mode="group",
    bar_width_ratio=0.62,
    bar_r=0.8,
    axis_text_style=Styles.Dark.patch(text_size=9.8),
    grid_style=Styles.MutedThin,
    value_text_style=Styles.DarkBold.patch(text_size=10.0),
    value_format="{:.0f}",
)
step_chart.add_series(
    "ステップスコア",
    [88.0, 93.0, 94.0, 94.0, 95.0, 95.0, 96.0, 96.0],
    style=Styles.PrimaryFlat,
)
step_chart.configure_x_axis(min_value=0.0, max_value=112.0, tick_step=25.0)
step_chart.draw(xy=(117.5, 9.2), align="bottom_left")

save()
```

### 7 軸決定的ベースライン vs. 最終スコア（`±10 pt` アンカー比較表）

| 健全性評価軸 | 決定的ベースライン | AI Δ (`±10 pt`) | 最終スコア | 基準点に基づく評価根拠 |
| :--- | :---: | :---: | :---: | :--- |
| **アーキテクチャ** | `70` | **`+10`** | **`80`** | PEP 562 公開ファサード背後の `434` モジュールで層境界違反 `0` 件。一方、静的循環 `8` 件（`parallel.py` 遅延ワーカー `5` 件、`html<->jupyter` `1` 件、`_diagrams` `_edge<->_junction` `2` 件）が残るため `80` 点。 |
| **コード品質** | `40` | **`+10`** | **`50`** | 厳格な SIG 閾値により `442` 関数（`>50` LOC または認知複雑度 `>15`）と非 CLI `print()` `34` 件を検出。docstring `99.3%`・インポート衛生 `99.3%`・バグリスク `0`・Ruff+Ty クリーン・キーワード専用 API 免除 `353` 件を評価し `+10` 加点。 |
| **型安全性** | `80` | **`+10`** | **`90`** | 全 `2,089` 関数で `100.0%` 型付与、無指定 ignore `0` 件、`py.typed` 同梱、Ty＋Pydantic v2 適用。`Any`/未パラメータ化 `dict` `200` 件および未型付け定数属性 `162` 件により `90` 点。 |
| **テスト品質** | `100` | **`-4`** | **`96`** | `--network=none` Docker 実行で `1,480/1,485` 合格（失敗 `0`・環境スキップ `5`）、AST モジュール網羅率 `100.0%`、行 `86.8%` / 分岐 `75.8%`、`>=97%` ピクセル回帰検証を実装。`parallel.py`（`50.6%`）・`commands/cache.py`（`30.0%`）・`__main__.py`（`0.0%`）の分岐ギャップで `-4`。 |
| **依存関係管理** | `100` | **`-4`** | **`96`** | PEP 621＋`uv_build`、SemVer `>=` 下限指定の実行時依存 `13` 件（未固定 `0`・Drawlib CVE `0`）、Dependabot 有効、`python/lockfile_committed` 免除済み。`@v7` 浮動タグと `109` 行の `docs_src/site/build_html.sh` で `-4`。 |
| **セキュリティ** | `85` | **`+9`** | **`94`** | Trivy `0.69.3`（fs+img）で CRIT/HIGH `0` 件、Drawlib 依存 CVE `0` 件、設定不備 `0` 件（`DS-0026` 3 件免除）、秘密情報 `0` 件、未免除シンク `0` 件（`CWE-94` 8 件免除）、SHA-256＋zip-slip 検証、`SECURITY.md` 整備。ベースイメージ `pip@25.0.1` の 6 CVE のみで `94` 点。 |
| **ドキュメント** | `100` | **`-2`** | **`98`** | docstring `99.3%`（空 `0`）、日英 Diataxis 6 ポータル、組込み `_rules/`、CI 強制の 100% 日英 API/CLI 網羅テスト。SmartArt の未文書化 `@property` セッター `12` 件で `-2`。 |
| **総合スコア** | **`82`** | **`+4`** | **`86 (A)`** | テスト・セキュリティ・依存・型・ドキュメントの極めて高い完成度に対し、ビルダー／オーケストレータの SIG 複雑度（`code_quality=50`）が主たる改善余地。 |

### 実行済み監査ステップ別スコア（低スコア順）

| 順位 | 監査ステップ ID (`action_id`) | スコア・評価 | Pass / Warn / Fail | 対象ルール | 主要診断サマリ |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **1** | `python_ast_audit` (`act-05`) | **88/100 (A)** | `4 / 3 / 0` | `common/architecture`, `common/maintainability`, `common/security`, `common/security_vulnerability`, `python/code_quality`, `python/typing`, `python/modern_stack`, `python/frameworks/fastapi` | `434` モジュール（`91,212` LOC・`2,089` 関数）：型付与 `100.0%`、docstring `99.3%`、インポート衛生 `99.3%`、境界違反 `0`、未免除シンク `0`。静的循環 `8` 件（`parallel.py` 遅延 `5` 件）、SIG 複雑関数 `442` 件、`os.path` PTH ヒント `1,251` 件。 |
| **2** | `cli_guidelines_audit` (`act-14`) | **93/100 (S)** | `2 / 0 / 0` | `common/cli_guidelines`, `common/documentation` | Typer＋Rich CLI（`9` サブコマンド群）、`-h/--help`、`-v/--version`、排他詳細度フラグ、`no_args_is_help=True`、`1.79s` スモーク、日英 100% CLI リファレンス。`--json` 出力と `_ensure_overview_rules_cached()` の範囲限定が軽微な改善点。 |
| **3** | `security_vulnerability_audit` (`act-09`) | **94/100 (S)** | `1 / 1 / 0` | `common/security_vulnerability`, `common/supply_chain` | Trivy `0.69.3`（fs+img）：CRIT/HIGH `0` 件、Drawlib 依存 CVE `0` 件、設定不備 `0` 件（`DS-0026` 3 件免除）、秘密情報 `0` 件、未免除 SAST シンク `0` 件（`CWE-94` 8 件免除）。ベースイメージ `pip@25.0.1` のみに MED `5`＋LOW `1` 件。 |
| **4** | `library_hygiene_audit` (`act-13`) | **94/100 (S)** | `2 / 1 / 0` | `common/library_guidelines`, `common/documentation`, `common/maintainability` | PEP 562 遅延 `__getattr__`、公開 `36` モジュールの明示的 `__all__`、`py.typed`、SemVer `>=` 境界、インポート時ネットワーク I/O ゼロ。プログラム呼出し経路 `_builder/` の直接 `print()` `34` 件のみ軽微減点。 |
| **5** | `supply_chain_audit` (`act-15`) | **95/100 (S)** | `3 / 0 / 0` | `common/supply_chain`, `common/security`, `common/git_workflow` | `LICENSE`、`SECURITY.md`、`.github/dependabot.yml`（`uv`＋`github-actions`）、最小権限 CI ワークフロー `5` 本、秘密情報 `0` 件、SHA-256＋zip-slip 検証。`@v7` Actions のコミット SHA 固定化が推奨 polish 項目。 |
| **6** | `python_test_audit` (`act-16`) | **95/100 (S)** | `1 / 0 / 0` | `python/testing` | `155` テストファイル・`1,485` テスト、AST モジュール網羅率 `100.0%`、行 `86.8%` / 分岐 `75.8%`、autouse キャンバス初期化、`>=97%` ピクセル回帰フック、Jupyter ドライランテスト。`parallel.py`・`commands/cache.py`・`__main__.py` に局所的分岐ギャップ。 |
| **7** | `repo_structure_audit` (`act-03`) | **96/100 (S)** | `5 / 0 / 0` | `common/supply_chain`, `common/documentation`, `common/git_workflow`, `common/security`, `python/dependencies` | OpenSSF ガバナンス完備、PEP 621 / `uv_build`、SemVer `>=` 依存 `13` 件（未固定 `0`）、日英 Diataxis 6 ポータル、規約準拠の線形トランク履歴。軽微事項は `docs_src/site/build_html.sh`（`109` LOC）のみ。 |
| **8** | `container_runtime_audit` (`act-07`) | **96/100 (S)** | `2 / 0 / 0` | `common/runtime_verification`, `common/production_readiness` | 完全オフライン `--network=none` Python 3.12 コンテナ：ビルド合格（`138.75s`）、pytest `1,480/1,485` 合格（失敗 `0`・環境スキップ `5`、`722.24s`）、行 `86.8%` / 分岐 `75.8%`、非 root `USER pni`（`UID 10001`）、スモーク合格（`1.79s`）。 |

---

## 4.3 全 17 ルール適合マトリクス（`0 FAIL · 4 WARN · 12 PASS · 1 N/A`）

全 **17 評価ルール**において、Drawlib v0.3.15 は **`0 FAIL`**、**`4 WARN`**、**`12 PASS`**、**`1 NOT_APPLICABLE`** を達成しています（適用対象 `16` ルール中の厳格合格率 `75.0%`、重大不合格ゼロ率 `100.0%`）。

```drawlib align=center code=hide file=ch04_compliance_and_findings_ja.png caption="全 17 ルール適合マトリクス（0 FAIL · 4 WARN · 12 PASS · 1 N/A）、深刻度別検出数（計 462 件）と AI トリアージ／免除サマリ"
from drawlib.canvas import save, setup
from drawlib.charts.bar import BarChart
from drawlib.icons import phosphor
from drawlib.shapes import rectangle
from drawlib.smartarts import KpiCards, Panel, Table
from drawlib.styles import Colors, Styles
from drawlib.text import text

setup(width=184, height=108)

# 1. Left Zone: 17-Rule Compliance Matrix Table (WARN -> PASS -> N/A)
text(
    (57.5, 103.8),
    "全 17 ルール適合マトリクス（0 FAIL · 4 WARN · 12 PASS · 1 N/A）",
    style=Styles.DarkBold.patch(text_size=11.0),
)

rule_table = Table(
    cell_style=Styles.White,
    text_style=Styles.Dark.patch(text_size=9.5),
    header_cell_style=Styles.PrimaryFlat,
    header_text_style=Styles.WhiteBold.patch(text_size=10.0),
    border_style=Styles.MutedThin,
    has_header=True,
)

rule_table.set_style_cell_evenodd(
    even_color=Colors.Light,
    even_text_style=Styles.Dark.patch(text_size=9.5),
    odd_color=Colors.White,
    odd_text_style=Styles.Dark.patch(text_size=9.5),
)

# Status cells: rows 1..4 WARN, 5..16 PASS, 17 N/A
rule_table.set_style_cell(
    background_color=Colors.WarningNeutral,
    text_style=Styles.DarkBold.patch(text_size=9.5),
    rows=[1, 2, 3, 4],
    columns=[0],
)
rule_table.set_style_cell(
    background_color=Colors.SuccessNeutral,
    text_style=Styles.SuccessBold.patch(text_size=9.5),
    rows=[5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
    columns=[0],
)
rule_table.set_style_cell(
    background_color=Colors.Neutral,
    text_style=Styles.MutedBold.patch(text_size=9.5),
    rows=[17],
    columns=[0],
)

# Re-apply header row style AFTER set_style_cell_evenodd
rule_table.set_style_cell_header(
    background_color=Colors.Primary,
    text_style=Styles.WhiteBold.patch(text_size=10.0),
)

rule_table.set_style_border(
    top=Styles.Dark.patch(line_width=1.3),
    top2=Styles.Dark.patch(line_width=1.0),
    bottom=Styles.Dark.patch(line_width=1.3),
    left=Styles.MutedThin,
    left2=Styles.MutedThin,
    right=Styles.MutedThin,
    between_columns=Styles.MutedThin,
    between_rows=Styles.MutedThin,
)

rules_data = [
    ["判定", "評価ルール ID", "主要診断ゲート"],
    ["WARN", "common/architecture", "境界違反 0 · 静的循環 8 件"],
    ["WARN", "common/maintainability", "SIG 442 関数 · 非 CLI print 34"],
    ["WARN", "common/security_vulnerability", "CRIT/HI 0 · ベース pip 6 CVE"],
    ["WARN", "python/modern_stack", "Py>=3.11 · os.path PTH 1,251"],
    ["PASS", "common/cli_guidelines", "9 コマンド群 · -h/-v · 1.79s"],
    ["PASS", "common/documentation", "doc 99.3% · 日英 6 ポータル"],
    ["PASS", "common/git_workflow", "線形 main · v0.3.15 · 秘密 0"],
    ["PASS", "common/library_guidelines", "PEP 562 · 36 __all__ · py.typed"],
    ["PASS", "common/production_readiness", "UID 10001 · オフライン · 回帰 0"],
    ["PASS", "common/runtime_verification", "1,480/1,485 合格 · 行 86.8%"],
    ["PASS", "common/security", "SECURITY.md · SHA-256 · シンク 0"],
    ["PASS", "common/supply_chain", "Dependabot · 最小権限 CI 5 本"],
    ["PASS", "python/code_quality", "99.3% 品質 · Ruff+Ty クリーン"],
    ["PASS", "python/dependencies", "PEP 621 · >= 13 依存 · uv_build"],
    ["PASS", "python/testing", "155 ファイル · AST 100% · >=97%"],
    ["PASS", "python/typing", "100.0% 型付与 (2,089) · 無視 0"],
    ["N/A", "python/frameworks/fastapi", "FastAPI 未使用 (typer/pydantic)"],
]

rule_table.draw_flexible(
    xy=(4.0, 100.8),
    column_widths=[12.0, 44.5, 50.5],
    row_heights=[5.6] + [5.3] * 17,
    data=rules_data,
    align="top_left",
)

# 2. Right Zone Top: Findings Severity Distribution BarChart
sev_panel = Panel(
    "深刻度別検出数（計 462 件）",
    style=Styles.White.patch(shape_line_color=Colors.Gray3, shape_line_width=1.0),
    header_style=Styles.PrimaryFlat,
    text_style=Styles.WhiteBold.patch(text_size=10.6),
    icon=phosphor.funnel,
    icon_style=Styles.White,
    header_variant="filled",
    header_height=8.4,
)
sev_panel.draw((115.0, 39.2), width=65.0, height=61.6, align="bottom_left")

sev_chart = BarChart(
    axis_line_style=Styles.Muted,
    categories=["CRIT", "HIGH", "MED", "LOW", "INFO"],
    width=52.5,
    height=42.5,
    orientation="vertical",
    bar_mode="group",
    bar_width_ratio=0.58,
    bar_r=0.8,
    axis_text_style=Styles.Dark.patch(text_size=9.8),
    grid_style=Styles.MutedThin,
    value_text_style=Styles.DarkBold.patch(text_size=9.8),
    value_format="{:.0f}",
)
sev_chart.add_series("検出件数", [0.0, 0.0, 446.0, 14.0, 2.0], style=Styles.PrimaryFlat)
sev_chart.configure_y_axis(min_value=0.0, max_value=550.0, tick_step=100.0)
sev_chart.draw(xy=(124.0, 43.8), align="bottom_left")

# Clean callout explaining MED composition inside upper-right whitespace of chart
rectangle(
    (158.0, 86.8),
    width=38.0,
    height=5.2,
    style=Styles.PrimaryNeutral.patch(shape_r=1.0),
)
text(
    (158.0, 86.8),
    "MED: SIG 442 + 構造等 4",
    style=Styles.PrimaryBold.patch(text_size=9.5),
)

# 3. Right Zone Bottom: Triage & Waiver Summary KpiCards
summary_kpis = KpiCards(
    style=Styles.Neutral,
    metric_style=Styles.DarkBold.patch(text_size=13.5),
    text_style=Styles.DarkBold.patch(text_size=10.0),
    description_style=Styles.Dark.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.22,
    spacing=2.8,
)
summary_kpis.add(
    "10",
    "AI 再分類済み det-*",
    "parallel 循環 5 + pip CVE 5",
    style=Styles.PrimaryNeutral,
    metric_style=Styles.PrimaryBold.patch(text_size=13.5),
    accent_style=Styles.PrimaryFlat,
)
summary_kpis.add(
    "5",
    "有効免除（計 454 箇所）",
    "CWE-94(8) · DS-0026(3) · AST(443)",
    style=Styles.Neutral,
    metric_style=Styles.DarkBold.patch(text_size=13.5),
    accent_style=Styles.SecondaryFlat,
)
summary_kpis.draw(xy=(115.0, 5.1), width=65.0, height=31.2, columns=1, align="bottom_left")

save()
```

| # | 判定 | ルール ID | 監査元 | 要約評価 | 定量・診断エビデンス |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **1** | **`WARN`** | `common/architecture` | `python_ast_audit` | 層境界違反ゼロ。ビルダー・図表ヘルパに静的循環 8 件が残存。 | `L1 -> L4 -> Domains -> PEP 562 Facades` で境界違反 `0` 件、`TYPE_CHECKING` 循環 `40` 件（実行時影響なし）、静的循環 `8` 件（`parallel.py` 遅延ワーカー `5` 件、`html<->jupyter` `1` 件、`_diagrams` `_edge<->_junction` `2` 件）。 |
| **2** | **`WARN`** | `common/maintainability` | `python_ast_audit` | 公開ファサードは高凝集・グローバル状態ゼロ。ビルダー部に SIG 複雑度が集中。 | SIG 基準（`<=50` LOC または認知複雑度 `<=15`）超過が `442` 関数（`render_chapter=178`, `parse_block_info=157`, `_compile_jupyter_locales=156`, `_execute_block_render_job=68`, `format_project_manifest_toml=48`）。キーワード専用 API `353` 件は免除済み、非 CLI `print()` `34` 件。 |
| **3** | **`WARN`** | `common/security_vulnerability` | `security_vulnerability_audit` | CRIT/HIGH ゼロ・Drawlib 依存 CVE ゼロ。ベースイメージ `pip` の 6 CVE のみ残存。 | Trivy `0.69.3`（fs+img）：CRIT/HIGH `0` 件、Drawlib 実行時/開発依存 CVE `0` 件、設定不備 `0` 件（`DS-0026` 3 件免除）、秘密情報 `0` 件、未免除シンク `0` 件（`CWE-94` 8 件免除）、付随 DSL `111` 件クリーン。MED `5`＋LOW `1` はすべてベースイメージ `pip@25.0.1`（`26.2.0` で修正）。 |
| **4** | **`WARN`** | `python/modern_stack` | `python_ast_audit` | Python 3.11+ モダン構成（`Pydantic v2`, `Typer`, `uv`, `Ruff`, `Ty`）。`os.path` ヒント残存。 | `requires-python >=3.11`、PEP 562 遅延ファサード、未宣言依存 `0` 件。`os.path` PTH 近代化ヒント `1,251` 件、非 CLI `print()` `34` 件、散在 `os.environ` 参照 `15` 件が残存。 |
| **5** | **`PASS`** | `common/cli_guidelines` | `cli_guidelines_audit` | 9 サブコマンド群で高い `clig.dev` 準拠性と高速起動を実現。 | `-h/--help`、即時 `-v/--version`、排他詳細度フラグ（`--quiet/--verbose/--debug/--developer`）、`no_args_is_help=True`、`9` サブコマンド群、`1.79s` スモーク検証。 |
| **6** | **`PASS`** | `common/documentation` | `repo_structure_audit` | Standard Readme・Diataxis 基準を超過達成し、日英完全性を CI で自動保証。 | docstring `99.3%`（空 `0`）、`README.md`（`222` 行・`14` 見出し）、日英 Diataxis `6` ポータル（`site`, `api`, `architecture`, `quickstart`, `about-drawlib`, `jupyter`）、日英 100% API/CLI 網羅自動テスト。 |
| **7** | **`PASS`** | `common/git_workflow` | `repo_structure_audit` | Conventional Commits に準拠したクリーンなトランク履歴と秘密情報ゼロを維持。 | 線形 `main` トランク履歴、Conventional Commits、注釈付きリリースタグ（`v0.3.14`, `v0.3.15`）、`.gitignore` による `.env`/キャッシュ除外、秘密ファイル `0` 件。 |
| **8** | **`PASS`** | `common/library_guidelines` | `library_hygiene_audit` | PEP 562 遅延ロード、明示的 `__all__` 契約、SemVer 衛生が模範的。 | PEP 562 遅延 `__getattr__`、公開 `36` モジュールの明示的 `__all__`、PEP 561 `py.typed`、全 `13` 実行時依存への SemVer `>=` 境界、インポート時ネットワーク I/O ゼロ。 |
| **9** | **`PASS`** | `common/production_readiness` | `container_runtime_audit` | 非 root・オフライン実行耐性、高速起動、リグレッションゼロを実証。 | 非 root `USER pni`（`UID 10001`）、事前キャッシュ後の `--network=none` 完全オフライン実行、`1.79s` CLI 起動、実行 `1,480` テストで回帰 `0` 件、I/O タイムアウト未指定 `0` 件。 |
| **10** | **`PASS`** | `common/runtime_verification` | `container_runtime_audit` | ハーメティック Docker ビルド・オフライン pytest・高カバレッジ・スモークすべて合格。 | ビルド合格（`138.75s`）、オフライン pytest `1,480/1,485` 合格（失敗 `0`・環境スキップ `5`）、行 `86.8%`（`40,102/46,204`） / 分岐 `75.8%` カバレッジ、スモーク合格（`1.79s`）。 |
| **11** | **`PASS`** | `common/security` | `repo_structure_audit` | 信頼モデル明文化、署名/ハッシュ検証付きダウンロード、境界バリデーションを完備。 | Illustration-as-Code 信頼モデルを明記した `SECURITY.md`、秘密情報 `0` 件、未免除シンク `0` 件、リリースアセットの SHA-256＋zip-slip 検証、Pydantic v2 バリデーション。 |
| **12** | **`PASS`** | `common/supply_chain` | `repo_structure_audit` | OpenSSF ガバナンス整備、最小権限 CI、クリーンな依存ツリーを達成。 | `LICENSE`、`SECURITY.md`、`.github/dependabot.yml`、最小権限 CI ワークフロー `5` 本、未固定実行時依存 `0` 件、Drawlib CVE `0` 件。 |
| **13** | **`PASS`** | `python/code_quality` | `python_ast_audit` | 極めて高い docstring・インポート衛生とバグリスクゼロ、Ruff/Ty クリーンを達成。 | docstring `99.3%`、インポート衛生 `99.3%`、空 docstring `0` 件、バグリスク構文 `0` 件、共有ミュータブルグローバル `0` 件、Ruff＋Ty クリーン。 |
| **14** | **`PASS`** | `python/dependencies` | `repo_structure_audit` | PEP 621 / `uv_build` による最新パッケージ構成と開発・監査グループの分離。 | PEP 621 `pyproject.toml`、`uv_build`、SemVer `>=` 実行時依存 `13` 件、`[dependency-groups]` 分離、`python/lockfile_committed` 明示免除。 |
| **15** | **`PASS`** | `python/testing` | `python_test_audit` | 単体・ピクセル回帰・ドキュメント網羅・ノートブック実行検証を統合した高品質スイート。 | `155` テストファイル・`1,485` テスト、AST モジュール網羅率 `100.0%`、行 `86.8%` / 分岐 `75.8%`、ピクセル一致検証フック（`>=97%`）、Jupyter ドライランテスト。 |
| **16** | **`PASS`** | `python/typing` | `python_ast_audit` | 全関数の完全型注釈と Ty 静的型検査クリーンを達成。 | 関数型付与率 `100.0%`（`2,089/2,089`）、無指定 `type: ignore` `0` 件、`py.typed` マーカー同梱、Ty クリーン。 |
| **17** | **`N/A`** | `python/frameworks/fastapi` | `python_ast_audit` | Drawlib のライブラリ／CLI プロファイルには FastAPI ルール非該当。 | 検出フレームワークは `['pydantic', 'typer', 'pytest']` であり、FastAPI の宣言・インポートは一切なし。 |

---

## 4.4 統合検出事項の内訳・AI トリアージ記録・有効な免除設定

全検出件数は **`462` 件**（決定的アナライザ `449` 件＋AI 定性評価 `13` 件）で、深刻度別には **`CRITICAL 0`、`HIGH 0`、`MEDIUM 446`、`LOW 14`、`INFO 2`** です。442 件の SIG 複雑度検出を羅列する代わりに、**(A) SIG 複雑度ホットスポットクラスタ（`442 MEDIUM`）**、**(B) 非 SIG 実行可能検出事項（`20` 件：`4 MEDIUM`, `14 LOW`, `2 INFO`）**、**(C) AI トリアージ記録（`det-*` 再分類 `10` 件＋誤検知メモ `1` 件）**、および **(D) 有効な `.pni/pni.toml` 設計免除（`5` 件・計 `454` 箇所）** に体系化して整理します。

### A. SIG ユニット規模・認知複雑度ホットスポットクラスタ（決定的 `MEDIUM` `442` 件）

| サブパッケージクラスタ | 件数 | 主なホットスポットファイルと最大複雑度／行数 | 主なリファクタリング方針 |
| :--- | :---: | :--- | :--- |
| `src/drawlib/_builder` | **`132`** | `compiler/html.py`（`16` 件、`1,989` LOC）、`image_builder.py`（`15`）、`manifest.py`（`8`；`format_project_manifest_toml` 認知=`48`）、`parallel.py`（`7`；`_execute_block_render_job` 認知=`68`）、`exporter_docx.py`（`7`；`render_chapter` 認知=`178`）、`compiler/jupyter.py`（`_compile_jupyter_locales` 認知=`156`）、`processor/options.py`（`parse_block_info` 認知=`157`） | プロジェクトモード別（site/doc/catalog）の HTML/Jupyter コンパイラ分割と、DOCX／フェンス属性のトークン別ハンドラテーブル化。 |
| `src/drawlib/_core` | **`76`** | `l4_canvas/_shapes/_container_builders.py`（`9`）、`_symbol_builders.py`（`9`） | 分岐の多い図形ファクトリから共通幾何パス生成ヘルパを抽出。 |
| `src/drawlib/_smartarts` | **`61`** | `_table.py`（`render` 認知=`74`）、`_tree.py`、`_mindmap.py`、`_geomap.py` | レイアウト座標計算と Matplotlib パッチ描画フェーズを分離。 |
| `src/drawlib/_charts` | **`49`** | `_common/_legend.py`、`bar_chart/_renderer.py`、`_common/_axis.py` | 軸目盛り算出と系列描画ロジックを小型ヘルパへ分割。 |
| `src/drawlib/_diagrams` | **`36`** | `architecture/`, `flow/`, `sequence/`, `er/` のレイアウト・エッジルータ | 共通エッジルーティングおよびノードアンカー計算を抽出。 |
| `src/drawlib/_slide` | **`24`** | `_slide/compiler.py`（`11`）、`_pptx_writer.py`、`_pptx_dom.py` | スライド DOM 正規化と OpenXML 図形シリアライズを分割。 |
| `src/drawlib/_cli` & `_graph` | **`42`** | `_cli`（`21`：`commands/build.py`, `commands/show.py`）、`_graph`（`21`：Sugiyama / グリッドソルバ） | CLI 引数正規化処理およびグラフ交差削減フェーズを分離。 |
| その他（`_preset_*`, `_templates`, `_anim`, `_http_server`） | **`22`** | `_preset_styles`（`9`）、`_templates`（`8`）、`_preset_colors`（`3`）、`_anim`（`1`）、`_http_server`（`1`） | テンプレートスキャフォールド生成（`_agent.py`, `_project.py`）を分割。 |
| **SIG 複雑度検出 合計** | **`442`** | **すべて `MEDIUM`（`common/maintainability`）、機能不具合ゼロ** | P1 優先施策として `_builder/` 最上位ホットスポットから段階分割。 |

### B. 非 SIG 実行可能検出事項（`20` 件：`4 MEDIUM · 14 LOW · 2 INFO`）

| # | 深刻度 | 対象箇所 (`file:line`) | ルールタグ | 検出元 | 診断エビデンスと推奨アクション |
| :---: | :---: | :--- | :--- | :---: | :--- |
| **1** | **`MEDIUM`** | `src/drawlib/_builder/_common/parallel.py:383` | `common/architecture` | AI | `_builder._common -> parallel -> processor/image_builder/_slide.compiler -> _common` を経由する遅延静的循環が `5` 件。`parallel.py` を `_common/` 上位へ移動またはコールバック注入へ変更。 |
| **2** | **`MEDIUM`** | `src/drawlib/_builder/doc_builder/compiler/html.py` | `common/architecture` | AI | `compiler/html.py` と `compiler/jupyter.py` 間の静的循環（`resolve_favicon_href`, `resolve_logo_hrefs`）。共通アセットヘルパを `compiler/base.py` へ移動。 |
| **3** | **`MEDIUM`** | `_builder._common -> parallel -> processor -> _common` | `common/architecture` | 決定的（再分類） | 決定的循環検出を `high -> medium` へ再分類（関数内遅延インポートのためロード時 `ImportError` なし。`_diagrams` の `_edge<->_junction` 2 件と併せ P1 で解消）。 |
| **4** | **`MEDIUM`** | `src/drawlib/_builder/doc_builder/compiler/html.py` | `common/maintainability` | AI | `1,989` LOC のコンパイラモノリスおよび主要ビルダー高複雑度群（`format_project_manifest_toml` 認知=`48`, `_execute_block_render_job` 認知=`68`）。モード別に分割。 |
| **5–10** | **`LOW` (×6)** | コンテナベースイメージ（`pip@25.0.1`） | `CVE-2026-8643`, `13346`, `6357`, `3219`, `1703`, `CVE-2025-8869` | 決定的（5 件再分類） | `6` CVE はすべて上流 `ghcr.io/astral-sh/uv:python3.12-bookworm-slim` のシステム `pip@25.0.1` 由来（Drawlib 依存ツリーは `0` 件）。`pip >= 26.2.0` 更新または未使用 `pip` 除去を実施。 |
| **11** | **`LOW`** | `.pni/dockerfiles/Dockerfile` | `CVE-2026-8643` | AI | 解決済みコンテナイメージ上のベース `pip@25.0.1` 集約所見。Dockerfile のベースダイジェスト更新または `pip` 更新・削除で解消。 |
| **12** | **`LOW`** | `docs_src/site/build_html.sh` | `common/supply_chain` | AI | 100 行超の Bash スクリプト（`109` LOC）。複数ステップのサイトビルド処理を `tools/dcli/docs/builder.py`（Python＋Typer）へ統合。 |
| **13** | **`LOW`** | `src/drawlib/_builder/_common/manifest.py:72` | `python/typing` | AI | 未パラメータ化 `dict` 注釈（`_resolve_localized_value`, `_parse_localized_str_or_map`, `_fmt_loc`）と `Any`/弱型 `200` 件。`dict[str, str]` 等へ厳密化。 |
| **14** | **`LOW`** | `src/drawlib/_builder/_common/parallel.py` | `common/runtime_verification` | AI | `parallel.py` の実測カバレッジが行 `61.1%` / 分岐 `50.6%`（`commands/cache.py` も `61.2%` / `30.0%`）。ワーカー例外フォールバックと環境変数解析テストを追加。 |
| **15** | **`LOW`** | `src/drawlib/_cli/commands/cache.py` | `python/testing` | AI | `commands/cache.py` が行 `61.2%` / 分岐 `30.0%`、`__main__.py`（`6` LOC）が `0.0%`。キャッシュフラグのモックテストと `python -m drawlib --version` 疎通テストを追加。 |
| **16** | **`LOW`** | `src/drawlib/_builder/_common/progress.py:138` | `python/modern_stack` | AI | 非 CLI `print()` `34` 件、散在 `os.environ` `15` 件、`os.path` PTH ヒント `1,251` 件。ロガー／コールバック経由化と `DRAWLIB_*` 環境変数読込の一元化を推奨。 |
| **17** | **`LOW`** | `src/drawlib/_builder/doc_builder/compiler/jupyter.py:250` | `common/library_guidelines` | AI | `drawlib.tools` からのプログラム呼出し経路で `print()` が標準出力へ直接出力。`quiet` 対応ロガーまたは任意の `progress_callback` 注入へ移行。 |
| **18** | **`LOW`** | `src/drawlib/_cli/_drawlib.py:129` | `common/cli_guidelines` | AI | `main_callback()` が `cache` 以外の全コマンドで `_ensure_overview_rules_cached()` を呼び出し、読取専用コマンドでも書込みが発生。`rules` / `init` 限定へスコープ縮小。 |
| **19** | **`INFO`** | `src/drawlib/_cli/commands/cache.py` | `common/cli_guidelines` | AI | 検査コマンド（`cache/styles/colors/rules list`）が Rich テーブル出力のみ。スクリプト／エージェント連携向けに `--json` オプション追加を推奨。 |
| **20** | **`INFO`** | `.github/workflows/quality.yml:20` | `common/supply_chain` | AI | 浮動メジャーバージョンタグ（`actions/checkout@v7`, `astral-sh/setup-uv@v7`, `actions/setup-python@v7`）。40 文字の完全コミット SHA 固定化（Dependabot で自動追随）を推奨。 |

### C. AI 誤検知・深刻度トリアージ記録（`det-*` 再分類 `10` 件＋インポート別名誤検知 `1` 件）

| 監査ステップ | 決定的検出 ID | トリアージ判定 | 根拠付き技術判断 |
| :--- | :--- | :---: | :--- |
| **`act-05`** (`python_ast_audit`) | `det-c049c75c`, `det-6fd1e2e0`, `det-cb51c1e4`, `det-ff1e113a`, `det-fe406c35`（`5` 件） | **`high -> medium`** | 5 件はいずれも `_builder/_common/parallel.py` 内の関数内遅延ワーカーインポート経由であり、トップレベル読込時の `ImportError` を引き起こさないため `medium` へ再分類（`parallel.py` の上位層抽出は P1 で追跡）。 |
| **`act-09`** (`security_vulnerability_audit`) | `det-13c60704`, `det-f749f183`, `det-88839930`, `det-dac9a878`, `det-dbf87858`（`5` 件） | **`medium -> low`** | `CVE-2026-8643`, `CVE-2026-13346`, `CVE-2026-6357`, `CVE-2025-8869`, `CVE-2026-3219` は上流 `ghcr.io/astral-sh/uv:python3.12-bookworm-slim` 同梱のシステム `pip@25.0.1` のみに起因し、`uv` 管理下の Drawlib 依存パッケージには含まれないため `low` へ再分類。 |
| **`act-05`** *(無害な誤検知)* | `unused_dependencies=['python_docx']` | **無害な誤検知** | PyPI パッケージ名（`python-docx`）とインポート名（`import docx`）の差異による誤検知。`_docx_xml.py` および `exporter_docx.py` で実行時に必須利用されている。 |

### D. 有効な設計免除設定（`.pni/pni.toml` `[[opt_out]]`、`5` 件・計 `454` 箇所）

| 免除 ID (`id`) | 一致箇所数 | 適用スコープ (`scope`) | 明文化されたエンジニアリング根拠 (`reason`) |
| :--- | :---: | :--- | :--- |
| **`CWE-94`** | `8` | `src/drawlib/_builder/**`, `src/drawlib/_core/l4_canvas/_image_code.py` | Drawlib は「Illustration as Code」設計上、ユーザ記述の Python 作図ブロック・`styles.py`・`utils.py` を意図的に実行する。非信頼 Markdown は `--network=none` 非 root コンテナで隔離実行する前提。 |
| **`DS-0026`** | `3` | `tools/docker/Dockerfile.*`, `.pni/dockerfiles/**` | バッチ CLI およびテスト用コンテナはコマンド終了と同時に終了するため、常駐デーモン向けの `HEALTHCHECK` 命令は非該当。 |
| **`python/lockfile_committed`** | `0` | `repo-wide` | Python `3.11–3.14` を広くサポートする純 Python ライブラリとして、CI でのクロスバージョン依存解決を優先し `uv.lock` を Git 除外（SCA 監査時はローカル生成）。 |
| **`ast/private_submodule_import`** | `90` | `src/drawlib/**` | PEP 562 公開ファサード（`drawlib/*.py`）と階層化内部パッケージが下向き DAG カプセル化を維持するため、先頭アンダースコア `_*` サブモジュールを意図的に再エクスポート。 |
| **`ast/excessive_parameters`** | `353` | `src/drawlib/**` | 宣言的スタイル・図表・チャート・レイアウト API は単一呼出しでの記述性と IDE 補完のため、Pydantic `@validate_call` 検証付きキーワード専用（`*`）引数を意図的に公開。 |

---

## 4.5 機械可読な監査証跡アーティファクト

本レポートのすべての数値・SARIF 位置情報・ワークフロー DAG 状態・根拠付きアーキテクチャグラフは、構造化アーティファクトとして永続化されています（生の JSON ペイロードを本文へ貼り付けるのではなく、再現・自動連携用の参照索引として管理します）。

| アーティファクトパス | スキーマ／形式 | 主な利用先と用途 |
| :--- | :--- | :--- |
| `reports/full_audit_score.json` | `ScoreResult` v2.0 (JSON) | 7 軸スコア・ベースライン・評価根拠・ルール適合・全検出事項・トリアージ記録・免除設定の完全構造化データ。 |
| `reports/full_audit_summary.json` | `ScoreSummary` (JSON) | CI ゲート／品質ポータルバッジ向けの軽量サマリ（総合スコア、グレード、深刻度件数、合格率）。 |
| `reports/full_audit_findings.sarif` | `SARIF 2.1.0` | GitHub Code Scanning、VS Code SARIF Viewer、および IDE インライン診断連携用フォーマット。 |
| `reports/full_audit_src/_facts/plan.json` | 事前計画（JSON） | 承認済み監査スコープ、除外パス、検出言語・フレームワーク、検証済みワークフロー DAG 定義。 |
| `reports/full_audit_src/_facts/facts.json` | 決定的ファクト集（JSON） | `project_inspect`、Tree-sitter AST＋DSL 解析、Docker 実行ハーネス、Trivy `0.69.3` の生出力バンドル。 |
| `reports/full_audit_src/_facts/architecture.json` | `ArchitectureRecord` (JSON) | 根拠付き 6 層アーキテクチャ定義、モジュール台帳、実行フロー、およびホットスポットリスク値。 |
