# 1. エグゼクティブサマリー

Drawlib `v0.3.15` は、PNI501 `v0.2.0` のアンカー型フル監査メソドロジー（各評価軸 `±10 pt` 上限）のもと、**434 個の Python ソースモジュール（`91,212` LOC・`317` クラス・`2,089` 関数）** および **155 個のテストファイル（pytest 収集 `1,485` 件 / トップレベル AST テスト `1,341` 件）** 全体で、総合健全性スコア **86 / 100（Grade A）**（決定論的ベースライン `82` から AI 補正 `+4`）を達成しました。静的 AST 検証では **関数型カバレッジ 100.0%**、**Docstring・インポート衛生 99.3%**、L1–L7 層間の **境界違反 0 件**、および **バグリスク構文 0 件** を確認。さらに `--network=none` 隔離 Docker コンテナ実行で **1,480 / 1,485 テスト合格（失敗 `0`・エラー `0`・環境スキップ `5`、行カバレッジ `86.8%` / 分岐カバレッジ `75.8%`）**、Trivy `0.69.3` スキャンで **CRITICAL/HIGH 脆弱性 0 件・Drawlib 自身の依存ツリー CVE 0 件・IaC 設定不備 0 件・秘密情報漏洩 0 件** を実証しています。

```drawlib align=center code=hide file=ch01_exec_radar_kpis_ja.png caption="図 1.1 — 7 軸エンジニアリング健全性レーダー（最終評価 86 vs. 決定論的ベースライン 82）および主要診断 KPI"
from drawlib.canvas import save, setup
from drawlib.charts.radar import RadarChart
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import KpiCards, Panel
from drawlib.styles import Styles as _BaseStyles

Styles = _BaseStyles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=172, height=88)

# 左パネル: 7軸エンジニアリング健全性レーダー（最終評価 vs. 決定論的ベースライン）
radar_panel = Panel(
    "7軸 健全性レーダー",
    "最終評価 (86) vs. 基準値 (82)",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral.patch(shape_line_width=1.2),
    text_style=Styles.DarkBold.patch(text_size=11.0),
    description_style=Styles.Muted.patch(text_size=9.5),
    icon=phosphor.chart_polar,
    icon_style=Styles.PrimaryBold,
    header_variant="filled",
    header_height=8.5,
)
radar_panel.draw((5.0, 5.0), width=88.0, height=78.0, align="bottom_left")

radar = RadarChart(
    categories=[
        "アーキテクチャ (80)",
        "コード品質\n(50)",
        "型安全性 (90)",
        "テスト (96)",
        "依存関係\n(96)",
        "セキュリティ (94)",
        "ドキュメント\n(98)",
    ],
    axis_line_style=Styles.MutedDashed,
    axis_text_style=Styles.DarkBold.patch(text_size=9.8),
    grid_style=Styles.MutedThin,
    scale_text_style=Styles.Muted.patch(text_size=9.5),
    scale_format="{:.0f}",
    radius=17.8,
    min_value=0.0,
    max_value=100.0,
    levels=5,
    grid_shape="polygon",
)
radar.add_series(
    "v0.3.15 最終評価 (86)",
    [80, 50, 90, 96, 96, 94, 98],
    style=Styles.PrimaryFlat,
    fill_alpha=0.26,
    line_width=2.2,
    point_shape="circle",
    point_size=0.85,
)
radar.add_series(
    "決定論的基準値 (82)",
    [70, 40, 80, 100, 100, 85, 100],
    style=Styles.SecondaryBold,
    fill_alpha=0.06,
    line_width=1.6,
    line_style="dashed",
    point_shape="none",
)
radar.draw(xy=(49.0, 46.2), align="center")
radar.draw_legend(
    xy=(11.5, 9.2),
    text_style=Styles.Dark.patch(text_size=9.8),
    orientation="horizontal",
    item_gap=4.5,
)

# 右パネル: 主要診断 KPI
kpi_panel = Panel(
    "主要診断 KPI",
    "PNI501 v0.2.0 スコアカード",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral.patch(shape_line_width=1.2),
    text_style=Styles.DarkBold.patch(text_size=11.0),
    description_style=Styles.Muted.patch(text_size=9.5),
    icon=phosphor.gauge,
    icon_style=Styles.PrimaryBold,
    header_variant="filled",
    header_height=8.5,
)
kpi_panel.draw((97.0, 5.0), width=70.0, height=78.0, align="bottom_left")
k_xy, k_w, k_h = kpi_panel.get_content_box(
    (97.0, 5.0),
    width=70.0,
    height=78.0,
    padding=(3.0, 2.8),
)

kpis = KpiCards(
    style=Styles.White,
    metric_style=Styles.PrimaryBold.patch(text_size=13.0),
    text_style=Styles.DarkBold.patch(text_size=10.0),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    icon_style=Styles.PrimaryBold,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.32,
    spacing=2.4,
)
kpis.add(
    "86 / 100",
    "Grade A（基準 82・+4 Δ）",
    "文書 98・テスト 96・依存 96・安全 94",
    style=Styles.PrimaryNeutral,
    icon=phosphor.sparkle,
)
kpis.add(
    "12 / 16",
    "適用ルールの適合数",
    "12 PASS・4 WARN・0 FAIL・1 N/A",
    metric_style=Styles.DarkBold.patch(text_size=13.0),
    accent_style=Styles.SecondaryFlat,
    icon=phosphor.shield_check,
    icon_style=Styles.DarkBold,
)
kpis.add(
    "100%",
    "1,480/1,480 合格・86.8% Cov",
    "失敗 0・環境スキップ 5・分岐 75.8%",
    metric_style=Styles.SuccessBold.patch(text_size=13.0),
    accent_style=Styles.SuccessFlat,
    icon=phosphor.check_circle,
    icon_style=Styles.SuccessBold,
)
kpis.add(
    "0 CVEs",
    "Drawlib CVE 0・秘密情報 0",
    "CRIT/HIGH 0・IaC 0・基盤 pip 6 件",
    metric_style=Styles.SuccessBold.patch(text_size=13.0),
    accent_style=Styles.SuccessFlat,
    icon=phosphor.lock_key,
    icon_style=Styles.SuccessBold,
)
kpis.draw(k_xy, width=k_w, height=k_h, columns=1)

save()
```

---

## 1.1 エグゼクティブ総括と診断ハイライト

PNI501 `v0.2.0` ワークフロー `full_audit`（`wf-0c8d30b2`、Git `main@28aff03e`）は、Drawlib `v0.3.15` に対し **全 18 ステップ（論理 DAG 12 ステージ）** を実行しました（`.pni/pni.toml` の有効免除 `5` 件が `454` 箇所に適用され、決定論的検出 `10` 件が AI トリアージにより再分類）。

- **PNI501 `v0.2.0` アンカー評価と総合水準**: 各評価軸の AI 補正幅を `±10 pt` 以内に厳格制限するアンカー評価方式のもと、決定論的ベースライン **82** から `+4` 補正の **86 / 100（`Grade A`）** を記録しました。**適用ルール `12 / 16` 件が `PASS`**（`4 WARN`・`0 FAIL`・`1 NOT_APPLICABLE` [`python/frameworks/fastapi`]、全 `17` ルール中 `12` 件合格）。全 `462` 件の統合検出項目のうち **CRITICAL `0` 件・HIGH `0` 件** であり、内訳は MEDIUM `446` 件（SIG 関数規模・複雑度 `442` 件 + 循環インポート群 `4` 件）、LOW `14` 件（ベースイメージ `pip@25.0.1` CVE `6` 件 + 改善項目 `8` 件）、INFO `2` 件です。
- **`v0.3.5` から `v0.3.15` への着実な品質向上**: コードベースが `424` モジュール（`85,323` LOC・`150` テスト）から **`434` モジュール（`91,212` LOC・`155` テスト / `1,485` pytest 項目）** へと拡大する中、`v0.3.5` で挙げた主要フォローアップ項目をすべて実装しました。具体的には、`SECURITY.md`（Illustration-as-Code 実行信頼モデルを明記）・`CODE_OF_CONDUCT.md`・週次 Dependabot（`uv` + `github-actions`）の整備、`.pni/dockerfiles/Dockerfile` へのヘッドレス Chromium（`libatomic1` 含む）および全 `83` 種のキャッシュアセット事前組み込みによるオフライン実行テスト合格率 **`99.5%` -> `100.0%`（`1,480 / 1,480` 実行合格・失敗 `0`）** と行カバレッジ **`86.3%` -> `86.8%`** の向上、さらに 6 つの日英バイリンガル Diataxis ポータルに対する 100% API/CLI 網羅性自動テストの確立です。`v0.3.5` の非アンカー `94`（`Grade S`）から `v0.3.15` の `86`（`Grade A`）への数値変動は品質低下ではなく、`v0.2.0` で導入された厳格な決定論的 SIG ベースライン（`コード品質` `40 -> 50`、`アーキテクチャ` `70 -> 80`）によるものであり、主要 5 検証軸（ドキュメント `98`・テスト `96`・依存関係 `96`・セキュリティ `94`・型安全性 `90`）はすべて `Grade S` 水準を維持・向上しています。
- **監査ステップ別スコア（低い順 -> 高い順）**: SIG 複雑度と `8` 件の静的循環インポートが集中する `python_ast_audit = 88/100（Grade A）` が唯一の A 評価であり、残る 7 ステップはいずれも **Grade S** を獲得しています（`cli_guidelines_audit = 93`、`security_vulnerability_audit = 94`、`library_hygiene_audit = 94`、`supply_chain_audit = 95`、`python_test_audit = 95`、`repo_structure_audit = 96`、`container_runtime_audit = 96`）。
- **最優先の改善レバー**: `Grade S`（`>=90`）との差分の大半は `コード品質`（`50 / 100`）に集中しています。`_builder/_common/parallel.py`・`compiler/html.py <-> compiler/jupyter.py`・`_diagrams/_edge <-> _junction` の `8` 件の静的循環インポート解消、ビルダーオーケストレーター上位関数（`compiler/html.py`・`parallel.py`・`manifest.py`・`exporter_docx.py`）の分割、およびベースイメージ `pip@25.0.1 -> >=26.2.0` の更新により、アンカー評価基準のもとでも `Grade S` へ復帰できます。

---

## 1.2 7評価軸 エンジニアリング健全性ブレークダウン

| 評価カテゴリ | ベースライン | AI 補正 (±10pt) | 最終スコア | 監査根拠・主要エビデンス |
| :--- | :---: | :---: | :---: | :--- |
| **ドキュメント** | `100` | `-2` | **98 / 100** | Google スタイル Docstring カバレッジ `99.3%`（空 Docstring `0` 件）、6 つの日英バイリンガル Diataxis ポータル（`site`, `api`, `architecture`, `quickstart`, `about-drawlib`, `jupyter`）、`src/drawlib/_rules/` の組み込み AI ルール、`SECURITY.md` + `CODE_OF_CONDUCT.md`、および EN/JA API & CLI 100% 網羅性自動テスト。未記載の `@property` セッター `12` 件により `-2`。 |
| **テスト** | `100` | `-4` | **96 / 100** | `--network=none` 隔離 Docker 実行で `1,480 / 1,485` テスト合格（失敗 `0`・エラー `0`・環境スキップ `5`）、行カバレッジ `86.8%`（`40,102 / 46,204`）・分岐カバレッジ `75.8%`・`155` テストファイル（トップレベル AST テスト `1,341` 件）による AST モジュール網羅率 `100.0%`、およびピクセル一致率 `>=97%` の視覚回帰検証。`parallel.py`（`61.1%` / `50.6%`）・`cli/cache.py`（`61.2%` / `30.0%`）・`__main__.py`（`0.0%`）の不足分により `-4`。 |
| **依存関係** | `100` | `-4` | **96 / 100** | PEP 621 `pyproject.toml`（`uv` / `uv_build`）上の全 `13` ランタイム依存を SemVer `>=` 下限固定（未固定 `0` 件・Drawlib 依存 CVE `0` 件）、週次 Dependabot（`uv` + `github-actions`）稼働、`python/lockfile_committed` は免除適用済み。GitHub Actions の浮動 `@v7` タグと `109` 行の `docs_src/site/build_html.sh` により `-4`。 |
| **セキュリティ** | `85` | `+9` | **94 / 100** | Trivy `0.69.3` のファイルシステムおよび解決済みコンテナイメージスキャンで CRITICAL `0`・HIGH `0`・Drawlib 依存 CVE `0`・IaC 不備 `0`（`DS-0026` 3 件免除）・秘密情報 `0`・未免除 SAST シンク `0`（`CWE-94` 8 件免除）を確認。`SECURITY.md`・SHA-256 アセット検証・最小権限 CI 5 ワークフローを完備。ベースイメージ内システム `pip@25.0.1` の CVE `6` 件（`26.2.0` で修正済み）により `94` 点で抑制。 |
| **型安全性** | `80` | `+10` | **90 / 100** | 全 `2,089` 関数で AST 型注釈カバレッジ `100.0%`、無限定 `# type: ignore` `0` 件、PEP 561 `py.typed` 同梱、`ty` 静的型検査エラー `0` 件。動的ファサードや `manifest.py` 等に `Any` や未パラメータ化 `dict` が `200` 箇所残存。 |
| **アーキテクチャ** | `70` | `+10` | **80 / 100** | `434` モジュール（`91,212` LOC）の L1–L7 層間（`l1_core -> l2_types -> l3_* -> l4_canvas -> domain -> builders -> PEP 562 facades`）で境界違反 `0` 件。一方、静的循環インポート `8` 件（`_builder/_common/parallel.py` の遅延ワーカーインポート `5` 件、`compiler/html.py <-> compiler/jupyter.py` `1` 件、`_diagrams` の `_edge <-> _junction` `2` 件）が検出対象。 |
| **コード品質** | `40` | `+10` | **50 / 100** | 厳格な決定論的 SIG 基準がビルダー／レンダラーオーケストレーター（`compiler/html.py`, `compiler/jupyter.py`, `exporter_docx.py`, `parallel.py`, `manifest.py`）の `>50` LOC または認知複雑度 `>15` の `442` 関数を減点。Docstring `99.3%`・インポート衛生 `99.3%`・バグリスク構文 `0` 件・Ruff+Ty クリーン・キーワード専用 API `353` 件の免除実績を踏まえ `+10` 補正。 |
| **総合健全性** | **`82`** | **`+4`** | **86 / 100 (A)** | PNI501 `v0.2.0` の各軸 `±10 pt` アンカー制約下における 7 軸加重総合評価（全 `18` ステップ / 論理 DAG `12` ステージ、適用ルール `12 / 16` 件 `PASS`・`4 WARN`・`0 FAIL`・`1 N/A`）。 |

---

## 1.3 検証済みの強みと優先リスク

```drawlib align=center code=hide file=ch01_strengths_vs_risks_ja.png caption="図 1.2 — 検証済みのエンジニアリング上の強み（S1–S4）と優先改善リスク（P1–P2）"
from drawlib.canvas import save, setup
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import CardList, Panel
from drawlib.styles import Styles as _BaseStyles

Styles = _BaseStyles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=176, height=84)

# 左パネル: 検証済みの強み
left_panel = Panel(
    "検証済みの強み",
    "ガバナンス・品質・実行基盤",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral.patch(shape_line_width=1.2),
    text_style=Styles.DarkBold.patch(text_size=11.0),
    description_style=Styles.Muted.patch(text_size=9.5),
    icon=phosphor.check_circle,
    icon_style=Styles.SuccessBold,
    header_variant="filled",
    header_height=8.5,
)
left_panel.draw((5.0, 5.0), width=81.0, height=74.0, align="bottom_left")
l_xy, l_w, l_h = left_panel.get_content_box(
    (5.0, 5.0),
    width=81.0,
    height=74.0,
    padding=(3.0, 2.8),
)

strengths_list = CardList(
    style=Styles.White,
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Dark.patch(text_size=9.5),
    badge_shape="rounded_rect",
    badge_style=Styles.SuccessNeutral,
    badge_text_style=Styles.SuccessBold.patch(text_size=10.0),
    icon_style=Styles.SuccessBold,
    direction="vertical",
    spacing=2.2,
)
strengths_list.add(
    "OpenSSF ガバナンスと最小権限 CI",
    "SECURITY.md・Dependabot・最小権限 5 ワークフロー",
    badge_text="S1",
    icon=phosphor.shield_check,
)
strengths_list.add(
    "100% 型安全と日英 API 完全一致",
    "2,089 関数型注釈・99.3% Docstring・EN/JA 100%",
    badge_text="S2",
    icon=phosphor.code,
)
strengths_list.add(
    "隔離オフライン自動検証基盤",
    "Docker 1,480/1,480 合格・行 86.8% / 分岐 75.8%",
    badge_text="S3",
    icon=phosphor.check_circle,
)
strengths_list.add(
    "Drawlib CVE 0・秘密情報 0",
    "CRIT/HIGH 0・IaC 不備 0・SHA-256 アセット検証",
    badge_text="S4",
    icon=phosphor.lock_key,
)
strengths_list.draw(l_xy, width=l_w, height=l_h)

# 右パネル: 優先リスクと改善対象
right_panel = Panel(
    "優先リスクと改善対象",
    "P1 構造改善 2 件・P2 1 件",
    style=Styles.Neutral,
    header_style=Styles.SecondaryNeutral.patch(shape_line_width=1.2),
    text_style=Styles.DarkBold.patch(text_size=11.0),
    description_style=Styles.Muted.patch(text_size=9.5),
    icon=phosphor.warning,
    icon_style=Styles.WarningBold,
    header_variant="filled",
    header_height=8.5,
)
right_panel.draw((90.0, 5.0), width=81.0, height=74.0, align="bottom_left")
r_xy, r_w, r_h = right_panel.get_content_box(
    (90.0, 5.0),
    width=81.0,
    height=74.0,
    padding=(3.0, 2.8),
)

risks_list = CardList(
    style=Styles.White,
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Dark.patch(text_size=9.5),
    badge_shape="rounded_rect",
    badge_style=Styles.WarningNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=10.0),
    icon_style=Styles.WarningBold,
    direction="vertical",
    spacing=2.6,
)
risks_list.add(
    "静的循環インポート 8 件",
    "parallel.py の遅延ワーカー 5 件・html<->jupyter 1 件\nおよび _diagrams _edge<->_junction 2 件の循環依存",
    badge_text="P1",
    icon=phosphor.arrows_clockwise,
    badge_style=Styles.DangerNeutral,
    badge_text_style=Styles.DangerBold.patch(text_size=10.0),
    icon_style=Styles.DangerBold,
)
risks_list.add(
    "SIG 複雑度超過 442 関数",
    "html.py・parallel.py・manifest.py・docx 等の\n>50 LOC / 認知複雑度 >15 関数が品質基準値を圧迫",
    badge_text="P1",
    icon=phosphor.wrench,
    badge_style=Styles.DangerNeutral,
    badge_text_style=Styles.DangerBold.patch(text_size=10.0),
    icon_style=Styles.DangerBold,
)
risks_list.add(
    "基盤 pip CVE と分岐カバレッジ",
    "コンテナ内 pip@25.0.1 の CVE 6 件（26.2.0 で修正）\nparallel.py (50.6%)・cli/cache.py (30.0%) 分岐不足",
    badge_text="P2",
    icon=phosphor.package,
    badge_style=Styles.WarningNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=10.0),
    icon_style=Styles.WarningBold,
)
risks_list.draw(r_xy, width=r_w, height=r_h)

save()
```

- **アンカー評価下での `Grade S` 復帰ロードマップ**: Drawlib `v0.3.15` はすでに `FAIL` ルール `0` 件・`CRITICAL`/`HIGH` 脆弱性 `0` 件・Drawlib 依存 CVE `0` 件・オフラインテスト `100%` 実行合格という堅牢な基盤を備えています。第 3〜6 章で詳述する `P1` 構造改善 2 件（`parallel.py` 昇格と `compiler/base.py` 分離、および上位オーケストレーター関数の分割）と、`P2` 仕上げ項目（ベースイメージ `pip` の `26.2.0` 更新、GitHub Actions の SHA 固定、`parallel.py`・`cli/cache.py` の分岐テスト強化）を実行することで、残る `WARN` ルール 4 件を解消し、`Grade S` 水準へ到達できます。
