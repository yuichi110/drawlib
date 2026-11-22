# 3. 推奨改善ロードマップ

Drawlib v0.3.15 は本 PNI501 v0.2.0 総合診断において **総合スコア 86/100（Grade A）・`P0` 重大ブロッカー 0 件** を達成しました。前回の `v0.3.5` 診断で指摘された主要な `P0`/`P1` 課題（`pillow>=13.0.0` による 41 件の Pillow CVE 解消、非 root Docker `USER drawlib` `UID 10001` 化、`pkg.files` オフライン事前検証、Chromium＋83 アセットの事前同梱、ルート `SECURITY.md`・Dependabot 整備、ライブラリ内 `sys.exit(1)` の排除）はすべてリポジトリ内で完了・検証済みです。本章ではこの堅牢化された基盤のうえで、完全非循環の `ARCH-02 PASS` 達成、ビルダー認知複雑度の低減、CLI／ライブラリ純粋性・サプライチェーン固定化・コンテナ CVE ゼロ化・分岐カバレッジ `80%` 超を実現する **優先順位順の 10 アクション（`0 P0`・`2 P1`・`8 P2`）** を定義します。

```drawlib align=center code=hide file=ch03_remediation_roadmap_ja.png caption="図 3.1 — Drawlib v0.3.15 段階的改善タイムライン（0 P0・2 P1・8 P2）"
from drawlib.canvas import save, setup
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import KpiCards, Panel, Roadmap
from drawlib.styles import Colors, Styles

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=166, height=88)

# 1. Top 3-Column Remediation Priority KPI Strip
kpis = KpiCards(
    style=Styles.Neutral,
    metric_style=Styles.DarkBold.patch(text_size=13.5),
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.28,
    spacing=3.5,
)
kpis.add(
    "0 P0",
    "重大・高リスク解消済",
    "v0.3.5 全ブロッカー完了",
    style=Styles.SuccessNeutral,
    metric_style=Styles.SuccessBold.patch(text_size=13.5),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "2 P1",
    "循環解消 & 複雑度分割",
    "8->0 循環・html 分割",
    style=Styles.PrimaryNeutral,
    metric_style=Styles.PrimaryBold.patch(text_size=13.5),
    accent_style=Styles.PrimaryFlat,
)
kpis.add(
    "8 P2",
    "品質洗練 & 堅牢化",
    "CLI・SHA・pip・網羅>80%",
    style=Styles.Neutral,
    metric_style=Styles.DarkBold.patch(text_size=13.5),
    accent_style=Styles.SecondaryFlat,
)
kpis.draw(xy=(5.0, 66.5), width=156.0, height=16.5, columns=3, align="bottom_left")

# 2. Main Phased Execution Roadmap Panel
roadmap_panel = Panel(
    "段階的改善ロードマップ（P1 -> P2-A -> P2-B）",
    "0 P0 · 2 P1 · 8 P2 アクション",
    style=Styles.White.patch(shape_line_color=Colors.Gray3, shape_line_width=1.0),
    header_style=Styles.PrimaryFlat,
    text_style=Styles.WhiteBold.patch(text_size=11.5),
    description_style=Styles.White.patch(text_size=10.0),
    icon=phosphor.rocket_launch,
    icon_style=Styles.White,
    header_variant="filled",
    header_height=8.5,
)
roadmap_panel.draw((5.0, 5.0), width=156.0, height=58.0, align="bottom_left")
inner_xy, inner_w, inner_h = roadmap_panel.get_content_box(
    (5.0, 5.0),
    width=156.0,
    height=58.0,
    padding=(4.0, 2.2),
    align="bottom_left",
)

rm = Roadmap(
    style=Styles.Neutral,
    text_style=Styles.DarkBold.patch(text_size=10.5),
    description_style=Styles.Dark.patch(text_size=9.6),
    spine_style=Styles.DarkBold,
    badge_style=Styles.SecondaryNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=9.8),
    icon_style=Styles.PrimaryBold,
    direction="vertical",
    curve_bend=0.0,
    card_shape="rounded_rect",
    spacing=2.2,
)
rm.add(
    "P1 — 静的循環インポート 8 件の完全解消とビルダー複雑度分割",
    "parallel.py・compiler/base.py 再配置で 8->0 循環 (ARCH-02 PASS)；html.py・cog=68/48 関数を分割 (#1–#2)",
    badge_text="P1",
    icon=phosphor.git_merge,
    style=Styles.PrimaryNeutral,
    badge_style=Styles.PrimaryFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=9.8),
    icon_style=Styles.PrimaryBold,
)
rm.add(
    "P2-A — ライブラリ純粋性・CLI 操作性・型厳格化の洗練",
    "CLI --json 追加とキャッシュ前処理限定 (#3)；34 箇所の print() 置換 (#4)；dict[str,str]・環境変数集約 (#10)",
    badge_text="P2-A",
    icon=phosphor.sliders_horizontal,
    style=Styles.Neutral,
    badge_style=Styles.SecondaryNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=9.8),
    icon_style=Styles.DarkBold,
)
rm.add(
    "P2-B — サプライチェーン固定化・コンテナ CVE ゼロ化・分岐網羅 >80%",
    "build_html.sh の dcli 移行 (#5)；Actions SHA 固定 (#6)；pip >=26.2 化 (#7)；並列・cache テスト拡充 (#8–#9)",
    badge_text="P2-B",
    icon=phosphor.shield_check,
    style=Styles.Neutral,
    badge_style=Styles.SecondaryNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=9.8),
    icon_style=Styles.DarkBold,
)
rm.draw(xy=inner_xy, width=inner_w, height=inner_h, align="bottom_left")

save()
```

---

## 3.1 改善戦略と優先度フェーズ

> **`v0.3.15` で完了・検証済みの `v0.3.5` マイルストーン**: 前回診断の緊急ブロッカーはすべて完了しています――**`pillow>=13.0.0`**（`uv.lock` の PyPI アプリ CVE を 41 件から `0` 件へ解消）、**非 root Docker `USER drawlib`（`UID 10001`）**（`DS-0002` IaC 指摘ゼロ）、**`pkg.files` オフライン事前メンバー検証**、**`.pni/dockerfiles/Dockerfile` への Chromium＋83 アセット事前同梱**、**`SECURITY.md`・`.github/dependabot.yml` の整備**、およびライブラリ層 **`sys.exit(1)` の排除**。

**`P0` ブロッカーゼロ** の健全なベースラインのうえに、`v0.3.15` では以下の 3 段階・**10 件の優先アクション** を計画しています。

1. **フェーズ `P1` — アーキテクチャ完全非循環化とビルダー複雑度分割（アクション `#1–#2`）**: 残存する `8` 件の静的循環インポートを完全解消して `ARCH-02 PASS`（`0` 循環）を達成し、L6 コンパイラ・オーケストレーションの大型関数（`compiler/html.py` `1,989` LOC、`_execute_block_render_job` 認知複雑度 `68`、`format_project_manifest_toml` 認知複雑度 `48`、および `exporter_docx.py`/`compiler/jupyter.py`）を `50` LOC 未満の凝集ヘルパーへ分割します。
2. **フェーズ `P2-A` — ライブラリ純粋性・CLI 操作性・型厳格化（アクション `#3`, `#4`, `#10`）**: CLI 一覧系コマンドへの `--json` 出力追加と `_ensure_overview_rules_cached()` の実行範囲限定、ビルダー層 `34` 箇所の直接 `print()` のロガー／コールバック化、`manifest.py` の `dict[str, str]` 型厳格化、および `15` 箇所の `DRAWLIB_*` 環境変数参照の集約を行います。
3. **フェーズ `P2-B` — サプライチェーン堅牢化・コンテナ CVE 解消・分岐網羅率 `>80%`（アクション `#5–#9`）**: 109 LOC の `docs_src/site/build_html.sh` を型付き Python `dcli` へ移行し、GitHub Actions を不変な 40 文字コミット SHA へ固定、コンテナベースイメージ内 `pip 25.0.1` の更新／除去（コンテナ内アプリ CVE `6 -> 0`）、および `parallel.py`・`commands/cache.py`・`__main__.py` の分岐カバレッジを `80%` 超へ引き上げます。

---

## 3.2 アクションプラン・トレーサビリティマトリクス（`P1 -> P2`）

以下のマトリクスは、優先順位順に整列された **全 10 件の `v0.3.15` 改善アクション（`2 P1` + `8 P2`）** について、対象ファイル・期待効果・関連ルール／CVE を対応付けています。

```drawlib align=center code=hide file=ch03_action_plan_matrix_ja.png caption="図 3.2 — 優先順位順 全 10 改善アクション・トレーサビリティマトリクス（0 P0・2 P1・8 P2）"
from drawlib.canvas import save, setup
from drawlib.fonts import FontJapanese
from drawlib.smartarts import Table
from drawlib.styles import Colors, Styles
from drawlib.text import text

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=168, height=96)

text(
    (84.0, 91.2),
    "アクションプラン・トレーサビリティマトリクス — 優先順位順 10 件（0 P0・2 P1・8 P2）",
    style=Styles.DarkBold.patch(text_size=12.0),
)

table = Table(
    cell_style=Styles.White,
    text_style=Styles.Dark.patch(text_size=9.5),
    header_cell_style=Styles.PrimaryFlat,
    header_text_style=Styles.WhiteBold.patch(text_size=9.8),
    border_style=Styles.MutedThin,
    has_header=True,
)

# 1. Alternating neutral row fills
table.set_style_cell_evenodd(
    even_color=Colors.Light,
    even_text_style=Styles.Dark.patch(text_size=9.5),
    odd_color=Colors.White,
    odd_text_style=Styles.Dark.patch(text_size=9.5),
)

# 2. Priority column styling (rows 1-2 P1, rows 3-10 P2)
table.set_style_cell(
    background_color=Colors.PrimaryNeutral,
    text_style=Styles.PrimaryBold.patch(text_size=9.5),
    rows=[1, 2],
    columns=[0],
)
table.set_style_cell(
    background_color=Colors.Neutral,
    text_style=Styles.DarkBold.patch(text_size=9.5),
    rows=[3, 4, 5, 6, 7, 8, 9, 10],
    columns=[0],
)

# 3. Re-apply header row style AFTER set_style_cell_evenodd
table.set_style_cell_header(
    background_color=Colors.Primary,
    text_style=Styles.WhiteBold.patch(text_size=9.8),
)

table.set_style_border(
    top=Styles.Dark.patch(line_width=1.4),
    top2=Styles.Dark.patch(line_width=1.1),
    bottom=Styles.Dark.patch(line_width=1.4),
    left=Styles.MutedThin,
    left2=Styles.MutedThin,
    right=Styles.MutedThin,
    between_columns=Styles.MutedThin,
    between_rows=Styles.MutedThin,
)

matrix_data = [
    ["優先度 · #", "改善アクション", "対象ファイル", "期待効果", "関連ルール / CVE"],
    [
        "[P1] · #1\n構成",
        "ビルダー・図版層の静的循環\nインポート 8 件を完全解消",
        "parallel.py, html.py,\njupyter.py, base.py",
        "静的循環 8 -> 0 件;\nARCH-02 PASS 達成",
        "common/architecture,\ncommon/maintainability",
    ],
    [
        "[P1] · #2\n品質",
        "ビルダー上位の認知複雑度\n関数を小単位へ構造分割",
        "compiler/html.py,\nparallel.py, manifest.py",
        "関数 <50 LOC 化で\nSIG 保守性・試験性向上",
        "common/maintainability",
    ],
    [
        "[P2] · #3\n品質",
        "CLI 一覧へ --json 追加と\nルール事前書込の範囲限定",
        "_cli/_drawlib.py,\ncache.py, rules.py",
        "clig.dev 連携向上と\n読取専用コンテナ安全化",
        "common/cli_guidelines",
    ],
    [
        "[P2] · #4\n品質",
        "ビルダー内 34 件の print() を\nロガー／コールバックへ置換",
        "progress.py, parallel.py,\ncompiler/jupyter.py",
        "drawlib.tools 組込時の\nstdout 汚染を防止",
        "common/\nlibrary_guidelines",
    ],
    [
        "[P2] · #5\n保守",
        "109 LOC の build_html.sh を\n型付 Python dcli へ移行",
        "docs_src/site/build_html.sh,\ndcli/docs/builder.py",
        "唯一のレガシーシェル\n検出指摘を解消",
        "common/supply_chain",
    ],
    [
        "[P2] · #6\n保安",
        "GitHub Actions のステップを\n不変 40 文字 SHA へ固定",
        "quality.yml, release.yml,\nut_template.yml",
        "OpenSSF Scorecard\nPinned-Deps を最大化",
        "common/supply_chain",
    ],
    [
        "[P2] · #7\n保安",
        "コンテナ内ベース pip 25.0.1\nを更新または除去",
        ".pni/dockerfiles/Dockerfile,\nDockerfile.test_pypi",
        "コンテナイメージ内\nアプリ CVE を 6 -> 0 化",
        "security_vulnerability,\nCVE-2026-8643/-13346",
    ],
    [
        "[P2] · #8\n試験",
        "CLI cache と並列ワーカーの\n残存カバレッジ不足を解消",
        "test_cli_css.py, __main__.py,\ntest_parallel_build.py",
        "非生成モジュール <65%\n行網羅の残件を解消",
        "python/testing",
    ],
    [
        "[P2] · #9\n試験",
        "parallel.py・CLI cache の\n分岐カバレッジを集中的拡充",
        "parallel.py, __main__.py,\n_cli/commands/cache.py",
        "重要 CLI・並列経路の\n分岐網羅率を >80% へ",
        "common/\nruntime_verification",
    ],
    [
        "[P2] · #10\n型付",
        "未パラメータ化 dict/Any 厳格化\nと DRAWLIB_* 環境変数集約",
        "manifest.py, browser.py,\ncache.py, progress.py",
        "静的型精度の向上と\nライブラリ組込性強化",
        "python/typing,\npython/modern_stack",
    ],
]

table.draw_flexible(
    xy=(5.0, 86.3),
    column_widths=[15.0, 42.0, 34.0, 37.0, 30.0],
    row_heights=[7.3] + [7.4] * 10,
    data=matrix_data,
    align="top_left",
)

save()
```

### 全 10 件 優先順位順アクション一覧

| # | 優先度 | 分類 | アクション名 | 対象ファイル | 関連ルール / CVE | 期待効果 |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **`P1`** | `architecture` | **ビルダーおよびダイアグラムモジュールの静的循環インポート 8 件を解消** | `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/doc_builder/compiler/html.py`, `src/drawlib/_builder/doc_builder/compiler/jupyter.py`, `src/drawlib/_builder/doc_builder/compiler/base.py` | `common/architecture`, `common/maintainability` | 静的／実行時循環依存を `8 -> 0` に削減し、厳格な `ARCH-02 PASS` を達成。 |
| **2** | **`P1`** | `code_quality` | **ビルダー層の上位認知複雑度関数を分割** | `src/drawlib/_builder/doc_builder/compiler/html.py`, `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/_common/manifest.py` | `common/maintainability` | `50` LOC 未満の凝集ヘルパーへ分割し、SIG 保守性と単体テスト容易性を向上。 |
| **3** | **`P2`** | `code_quality` | **CLI カタログ一覧コマンドへの `--json` 追加とルール事前キャッシュの範囲限定** | `src/drawlib/_cli/_drawlib.py`, `src/drawlib/_cli/commands/cache.py`, `src/drawlib/_cli/commands/rules.py` | `common/cli_guidelines` | `clig.dev` 準拠のスクリプト連携性と読取専用コンテナでの安全性を確保。 |
| **4** | **`P2`** | `code_quality` | **プログラマティック・ビルダー層の直接 `print()` をロガー／進捗コールバックへ置換** | `src/drawlib/_builder/_common/progress.py`, `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/doc_builder/compiler/jupyter.py` | `common/library_guidelines` | サービス・ノートブック・外部 CLI 組み込み時に `drawlib.tools` の標準出力をクリーンに維持。 |
| **5** | **`P2`** | `maintainability` | **肥大化した Bash スクリプト `docs_src/site/build_html.sh` を型付き Python `dcli` へ移行** | `docs_src/site/build_html.sh`, `tools/dcli/docs/builder.py` | `common/supply_chain` | 唯一のレガシー言語シェルスクリプト指摘を解消し、クロスプラットフォーム保守性を改善。 |
| **6** | **`P2`** | `security` | **GitHub Actions の各ステップを不変なコミット SHA へ固定** | `.github/workflows/quality.yml`, `.github/workflows/release.yml`, `.github/workflows/ut_template.yml` | `common/supply_chain` | 可変タグ改ざんリスクを排除し、OpenSSF Scorecard `Pinned-Dependencies` を最大化。 |
| **7** | **`P2`** | `security` | **コンテナ Dockerfile 内のベースイメージ `pip 25.0.1` を更新または除去** | `.pni/dockerfiles/Dockerfile`, `tools/docker/Dockerfile.test_pypi` | `common/security_vulnerability`, `CVE-2026-8643`, `CVE-2026-13346` | Trivy コンテナイメージ内アプリ CVE を `6 -> 0` へ削減。 |
| **8** | **`P2`** | `testing` | **CLI cache コマンドと並列ビルドワーカーの残存分岐カバレッジ不足を解消** | `tests/drawlib/cli/test_cli_css.py`, `tests/drawlib/doc_builder/test_parallel_build.py`, `src/drawlib/__main__.py` | `python/testing` | 非生成モジュールにおける `<65%` 行カバレッジ残件を解消。 |
| **9** | **`P2`** | `testing` | **`parallel.py` および CLI cache コマンドの分岐カバレッジを強化** | `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_cli/commands/cache.py`, `src/drawlib/__main__.py` | `common/runtime_verification` | 重要 CLI および並列オーケストレーション経路の分岐カバレッジを `>80%` へ向上。 |
| **10** | **`P2`** | `typing` | **未パラメータ化 `dict`/`Any` 型注釈の厳格化とビルダー環境変数・ログ管理の集約** | `src/drawlib/_builder/_common/manifest.py`, `src/drawlib/_builder/_common/browser.py`, `src/drawlib/_builder/_common/cache.py`, `src/drawlib/_builder/_common/progress.py` | `python/typing`, `python/modern_stack` | 型検査精度とライブラリ組み込み時の制御性を向上。 |

---

## 3.3 優先度別の詳細実装仕様

### フェーズ `P1` — アーキテクチャ非循環化・ビルダー複雑度分割（`2 件`）

#### アクション #1（`[P1]`・`architecture`）: ビルダーおよびダイアグラムモジュールの静的循環インポート 8 件を解消
- **対象ファイル**: `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/doc_builder/compiler/html.py`, `src/drawlib/_builder/doc_builder/compiler/jupyter.py`, `src/drawlib/_builder/doc_builder/compiler/base.py`
- **関連ルール**: `common/architecture`, `common/maintainability`
- **実装方針**: `parallel.py` を `src/drawlib/_builder/_common/` の上位（例: `src/drawlib/_builder/parallel.py`）へ再配置し、ワーカー制御が `_common` および各コンパイラへ一方向に依存する構成へ改めることで `5` 件の遅延インポート循環を解消します。あわせて `resolve_favicon_href` と `resolve_logo_hrefs` を `compiler/base.py` へ移動して `compiler/html.py <-> compiler/jupyter.py` 間の循環を切り離し、`src/drawlib/_diagrams/{architecture,flow}` 内の `_edge.py <-> _junction.py` を共通接続エンドポイント `Protocol` で疎結合化します。
- **期待効果**: 全 `434` ソースモジュールの静的／実行時循環依存を `8` 件から `0` 件へ削減し、厳格な `ARCH-02 PASS` を達成します。

#### アクション #2（`[P1]`・`code_quality`）: ビルダー層の上位認知複雑度関数を分割
- **対象ファイル**: `src/drawlib/_builder/doc_builder/compiler/html.py`, `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/_common/manifest.py`
- **関連ルール**: `common/maintainability`
- **実装方針**: `compiler/html.py`（`1,989` LOC）からモード別コンパイル処理（site・doc・catalog・バンドル Jupyter）を独立モジュールへ抽出します。同時に `parallel.py` の `_execute_block_render_job`（認知複雑度 `68`）および `manifest.py` の `format_project_manifest_toml`（認知複雑度 `48`）、ならびに `exporter_docx.py`・`compiler/jupyter.py` の高分岐関数を `50` LOC 未満の凝集ヘルパー群へ分割します。
- **期待効果**: `risk_score = 1.00` 上位ホットスポットの SIG 保守性とレビュー容易性を大きく改善し、並列実行・マニフェスト直列化経路の単体テスト性を高めます。

---

### フェーズ `P2` — ライブラリ／CLI 洗練・サプライチェーン固定化・テスト網羅強化（`8 件`）

#### アクション #3（`[P2]`・`code_quality`）: CLI カタログ一覧コマンドへの `--json` 追加とルール事前キャッシュの範囲限定
- **対象ファイル**: `src/drawlib/_cli/_drawlib.py`, `src/drawlib/_cli/commands/cache.py`, `src/drawlib/_cli/commands/rules.py`
- **関連ルール**: `common/cli_guidelines`
- **実装方針**: `_ensure_overview_rules_cached()` の実行対象を `rules` および `init` コマンドに限定して読取専用 CLI 実行時の暗黙的ディスク書き込みを廃止し、`list` 系コマンド（`cache list`, `rules list`, `styles`, `colors`）へ機械可読な `--json` 出力オプションを追加します。
- **期待効果**: CI パイプライン向け `clig.dev` スクリプト連携性を高め、読取専用コンテナ環境での安全な CLI 動作を保証します。

#### アクション #4（`[P2]`・`code_quality`）: プログラマティック・ビルダー層の直接 `print()` をロガー／進捗コールバックへ置換
- **対象ファイル**: `src/drawlib/_builder/_common/progress.py`, `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/doc_builder/compiler/jupyter.py`
- **関連ルール**: `common/library_guidelines`
- **実装方針**: プログラマティック・ビルダー群に残る `34` 箇所の直接 `print()` 呼び出しを、`quiet` 対応の構造化ロガーまたは CLI エントリーポイントから注入される進捗コールバックへ抽象化します。
- **期待効果**: Web バックエンド・Jupyter ノートブック・外部 CLI から `drawlib.tools.build_*()` を呼び出しても標準出力を汚染しない純粋ライブラリ品質を確立します。

#### アクション #5（`[P2]`・`maintainability`）: 肥大化した Bash スクリプト `docs_src/site/build_html.sh` を型付き Python `dcli` へ移行
- **対象ファイル**: `docs_src/site/build_html.sh`, `tools/dcli/docs/builder.py`
- **関連ルール**: `common/supply_chain`
- **実装方針**: 109 LOC の多段階 HTML サイトビルド処理を `tools/dcli/docs/builder.py` の型付き Python 実装へ移管し、`docs_src/site/build_html.sh` は `./dcli docs build site` を呼び出す `30` LOC 未満の薄いラッパーのみとします。
- **期待効果**: 唯一のレガシー言語シェルスクリプト検出指摘を解消し、クロスプラットフォーム保守性を統一します。

#### アクション #6（`[P2]`・`security`）: GitHub Actions の各ステップを不変なコミット SHA へ固定
- **対象ファイル**: `.github/workflows/quality.yml`, `.github/workflows/release.yml`, `.github/workflows/ut_template.yml`
- **関連ルール**: `common/supply_chain`
- **実装方針**: `.github/workflows/*.yml` 内の浮動メジャーバージョンタグ（`@v7` 等）をすべて 40 文字の不変コミット SHA＋バージョンコメントへ固定し、既存の `.github/dependabot.yml`（`github-actions` ルール）による週次自動更新で鮮度を維持します。
- **期待効果**: 可変タグ乗っ取りリスクを根絶し、OpenSSF Scorecard の `Pinned-Dependencies` スコアを最大化します。

#### アクション #7（`[P2]`・`security`）: コンテナ Dockerfile 内のベースイメージ `pip 25.0.1` を更新または除去
- **対象ファイル**: `.pni/dockerfiles/Dockerfile`, `tools/docker/Dockerfile.test_pypi`
- **関連ルール・アドバイザリ**: `common/security_vulnerability`, `CVE-2026-8643`, `CVE-2026-13346`
- **実装方針**: `.pni/dockerfiles/Dockerfile` および `tools/docker/Dockerfile.test_pypi` でシステム `pip` を `>=26.2.0` へ更新（または未使用のシステム `pip` を除去・最新の `uv`/Python slim ベースダイジェストへ刷新）します。
- **期待効果**: Trivy コンテナイメージ内のアプリケーション CVE を `6` 件から `0` 件へ解消し、Debian bookworm ハーネスの OS CVE 件数も低減します。

#### アクション #8（`[P2]`・`testing`）: CLI cache コマンドと並列ビルドワーカーの残存分岐カバレッジ不足を解消
- **対象ファイル**: `tests/drawlib/cli/test_cli_css.py`, `tests/drawlib/doc_builder/test_parallel_build.py`, `src/drawlib/__main__.py`
- **関連ルール**: `python/testing`
- **実装方針**: `cache download`/`cache clear` の各種フラグ組合せに対するモックテスト、`parallel.py` 内のワーカープール例外フォールバック経路テスト、および `python -m drawlib` 直接起動の検証を追加します。
- **期待効果**: 非生成モジュールに残る行カバレッジ `65%` 未満の対象を解消します。

#### アクション #9（`[P2]`・`testing`）: `parallel.py` および CLI cache コマンドの分岐カバレッジを強化
- **対象ファイル**: `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_cli/commands/cache.py`, `src/drawlib/__main__.py`
- **関連ルール**: `common/runtime_verification`
- **実装方針**: `parallel.py` の `ProcessPoolExecutor` 例外処理・ワーカー数／`DRAWLIB_*` 環境変数上書き、`commands/cache.py` のダウンロード・削除エラー分岐、および `src/drawlib/__main__.py` ディスパッチ経路を対象とした分岐網羅テストを追加します。
- **期待効果**: 重要な CLI および並列ビルドオーケストレーション経路の分岐カバレッジを `80%` 超へ引き上げます。

#### アクション #10（`[P2]`・`typing`）: 未パラメータ化 `dict`/`Any` 型注釈の厳格化とビルダー環境変数・ログ管理の集約
- **対象ファイル**: `src/drawlib/_builder/_common/manifest.py`, `src/drawlib/_builder/_common/browser.py`, `src/drawlib/_builder/_common/cache.py`, `src/drawlib/_builder/_common/progress.py`
- **関連ルール**: `python/typing`, `python/modern_stack`
- **実装方針**: `manifest.py` の未パラメータ化 `dict`/`Any` 注釈を `dict[str, str]` 等へ厳格化し、ビルダー各所に分散する `15` 箇所の `DRAWLIB_*` 環境変数参照を型付き設定ヘルパーへ集約するとともに、診断出力を構造化ログ／コールバックへ統一します。
- **期待効果**: 静的型安全性を高め、プログラムからビルダーを呼び出す際の組み込み性と予測可能性を強化します。
