<div class="pni-cover-brand">
  <img src="../_assets/logo.png" alt="PNI 501" class="pni-cover-logo">
</div>

# PNI ソフトウェア健全性診断レポート

**対象システム: `drawlib`（`v0.3.15`）— 静的 AST・アーキテクチャ境界・オフラインコンテナ実行・サプライチェーンセキュリティ総合監査**

```drawlib align=center code=hide file=ch00_cover_scorecard_ja.png caption="Drawlib v0.3.15 — PNI501 v0.2.0 フル監査エグゼクティブ・スコアカード（実行 ID: wf-0c8d30b2）"
from drawlib.canvas import save, setup
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.shapes import rectangle
from drawlib.smartarts import KpiCards, Panel
from drawlib.styles import Styles as _BaseStyles
from drawlib.text import text
from drawlib.utils import draw_pni_logo

Styles = _BaseStyles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=160, height=64, dpi=180)

outer = Panel(
    "PNI501 ソフトウェア健全性スコアカード — drawlib v0.3.15",
    "実行 ID: wf-0c8d30b2 (PNI501 v0.2.0)",
    style=Styles.Neutral.patch(shape_r=2.5),
    header_style=Styles.PrimaryFlat,
    text_style=Styles.WhiteBold.patch(text_size=11.0),
    description_style=Styles.White.patch(text_size=9.5),
    icon=phosphor.shield_check,
    icon_style=Styles.White,
    dot_styles=(
        Styles.DangerFlat.patch(shape_line_width=0),
        Styles.WarningFlat.patch(shape_line_width=0),
        Styles.SuccessFlat.patch(shape_line_width=0),
    ),
    header_variant="window",
    header_height=8.8,
)
outer.draw((4.0, 3.0), width=152.0, height=58.0, align="bottom_left")
inner_xy, inner_w, inner_h = outer.get_content_box(
    (4.0, 3.0),
    width=152.0,
    height=58.0,
    padding=(3.8, 3.0),
    align="bottom_left",
)

# 左側ヒーロー・スコアカード（公式 PNI501 エンブレム付き）
badge_w = 50.0
badge_cx = inner_xy[0] + badge_w / 2.0
badge_cy = inner_xy[1] + inner_h / 2.0
rectangle(
    (badge_cx, badge_cy),
    width=badge_w,
    height=inner_h,
    style=Styles.PrimaryFlat.patch(shape_r=2.2),
)
draw_pni_logo((badge_cx, badge_cy + 14.2), width=8.6, dark=True)
text((badge_cx, badge_cy + 4.4), "86 / 100", style=Styles.WhiteBold.patch(text_size=21.0))
rectangle(
    (badge_cx, badge_cy - 3.0),
    width=28.0,
    height=5.6,
    style=Styles.White.patch(shape_r=2.8),
)
text((badge_cx, badge_cy - 3.0), "GRADE A", style=Styles.PrimaryBold.patch(text_size=11.0))
text(
    (badge_cx, badge_cy - 10.6),
    "基準 82 (+4 AI Δ)",
    style=Styles.White.patch(text_size=10.0),
)
text(
    (badge_cx, badge_cy - 16.4),
    "文書 98 | テスト 96 | 安全 94",
    style=Styles.WhiteBold.patch(text_size=9.5),
)

# 右側 2x2 主要 KPI グリッド
kpi_x = inner_xy[0] + badge_w + 4.0
kpi_w = inner_w - badge_w - 4.0
kpis = KpiCards(
    style=Styles.White,
    metric_style=Styles.PrimaryBold.patch(text_size=14.5),
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="top_bar",
    metric_layout="top_stack",
    spacing=2.8,
)
kpis.add(
    "Python 3.11+",
    "対象言語・コード規模",
    "434 ファイル | 91,212 LOC | 155 テスト",
)
kpis.add(
    "12 / 16",
    "適用ルール適合数",
    "12 PASS | 4 WARN | 0 FAIL | 1 N/A",
    accent_style=Styles.SecondaryFlat,
    metric_style=Styles.SecondaryBold.patch(text_size=14.5),
)
kpis.add(
    "100%",
    "オフライン合格・86.8% Cov",
    "1,480/1,480 合格 | 0 失敗 | 分岐 75.8%",
)
kpis.add(
    "0 App CVEs",
    "Drawlib 依存セキュリティ",
    "CRIT/HIGH 0 · 秘密情報 0 · 免除 5",
    accent_style=Styles.SuccessFlat,
    metric_style=Styles.SuccessBold.patch(text_size=14.5),
)
kpis.draw((kpi_x, inner_xy[1]), width=kpi_w, height=inner_h, columns=2, align="bottom_left")

save()
```

### 診断スコープと監査メタデータ

**`pni501` `v0.2.0`（`full_audit`）** による **`drawlib`（`v0.3.15`）** のエンドツーエンド技術診断です。決定論的 Python AST 解析、階層アーキテクチャ境界検証、`--network=none` 隔離 Docker コンテナ実行テスト、Trivy `0.69.3` ファイルシステム／イメージ脆弱性スキャン、および `.pni/pni.toml` ポリシー検証を統合しています。

| 項目 | 内容 |
| :--- | :--- |
| **対象システム・種別** | `drawlib`（`v0.3.15`, Python `>=3.11` [`3.11–3.14`], PEP 621 `uv` / `uv_build`, `py.typed`）— `library`（公開ファサード 38 ファイル / トップレベル遅延エクスポート 20 モジュール）+ `cli`（9 コマンド群・39+ コマンド） |
| **ワークフロー・ポリシー** | `full_audit`（`wf-0c8d30b2`, PNI501 `v0.2.0`, 全 `18` ステップ / 論理 DAG `12` ステージ, `.pni/pni.toml` 有効アーキテクチャ免除 `5` 件）— Git `main@28aff03e`・評価日 `2026-11-22` |
| **コードベース規模** | ソース `434` ファイル（`91,212` LOC・`317` クラス・`2,089` 関数）およびテスト `155` ファイル（pytest 収集 `1,485` 件 / トップレベル AST テスト `1,341` 件） |
| **総合健全性スコア** | **86 / 100（`Grade A`）**（決定論的ベースライン `82` -> AI 補正 `+4`、各軸 `±10 pt` 上限）— ドキュメント `98`・テスト `96`・依存関係 `96`・セキュリティ `94`・型安全性 `90`・アーキテクチャ `80`・コード品質 `50` |
| **ルール適合・検出件数** | 適用ルール `12 / 16` 件 `PASS`（`4 WARN`・`0 FAIL`・`1 N/A`、全体 `12 / 17`）— `0` CRIT・`0` HIGH・`446` MED・`14` LOW・`2` INFO（計 `462` 件。Drawlib 依存 CVE `0`・秘密情報 `0`・IaC 不備 `0`・免除 `5` 件が `454` 箇所に適合） |
