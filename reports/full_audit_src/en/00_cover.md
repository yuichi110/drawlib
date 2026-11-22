<div class="pni-cover-brand">
  <img src="../_assets/logo.png" alt="PNI 501" class="pni-cover-logo">
</div>

# PNI Software Health Diagnostic Report

**Target System: `drawlib` (`v0.3.15`) — Static AST, Architectural Boundary, Hermetic Container Runtime & Supply-Chain Security Audit**

```drawlib align=center code=hide file=ch00_cover_scorecard.png caption="Drawlib v0.3.15 — PNI501 v0.2.0 Full Audit Executive Scorecard (Workflow Run wf-0c8d30b2)"
from drawlib.canvas import save, setup
from drawlib.icons import phosphor
from drawlib.shapes import rectangle
from drawlib.smartarts import KpiCards, Panel
from drawlib.styles import Styles
from drawlib.text import text
from drawlib.utils import draw_pni_logo

setup(width=160, height=64, dpi=180)

outer = Panel(
    "PNI501 Software Health Scorecard — drawlib v0.3.15",
    "Run: wf-0c8d30b2 (PNI501 v0.2.0)",
    style=Styles.Neutral.patch(shape_r=2.5),
    header_style=Styles.PrimaryFlat,
    text_style=Styles.WhiteBold.patch(text_size=11.5),
    description_style=Styles.White.patch(text_size=10.0),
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

# Left Hero Score Card with official PNI501 emblem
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
    "Baseline 82 (+4 AI Δ)",
    style=Styles.White.patch(text_size=10.0),
)
text(
    (badge_cx, badge_cy - 16.4),
    "Docs 98  |  Test 96  |  Sec 94",
    style=Styles.WhiteBold.patch(text_size=9.5),
)

# Right 2x2 Headline KPI Grid
kpi_x = inner_xy[0] + badge_w + 4.0
kpi_w = inner_w - badge_w - 4.0
kpis = KpiCards(
    style=Styles.White,
    metric_style=Styles.PrimaryBold.patch(text_size=15.0),
    text_style=Styles.DarkBold.patch(text_size=10.6),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="top_bar",
    metric_layout="top_stack",
    spacing=2.8,
)
kpis.add(
    "Python 3.11+",
    "Target Language & Scale",
    "434 modules | 91,212 LOC | 155 tests",
)
kpis.add(
    "12 / 16",
    "Applicable Rules Passed",
    "12 PASS | 4 WARN | 0 FAIL | 1 N/A",
    accent_style=Styles.SecondaryFlat,
    metric_style=Styles.SecondaryBold.patch(text_size=15.0),
)
kpis.add(
    "100%",
    "Offline Pass & 86.8% Cov",
    "1,480/1,480 exec | 0 fail | 75.8% br",
)
kpis.add(
    "0 App CVEs",
    "Drawlib Security Posture",
    "0 CRIT/HIGH · 0 Secrets · 5 Waivers",
    accent_style=Styles.SuccessFlat,
    metric_style=Styles.SuccessBold.patch(text_size=15.0),
)
kpis.draw((kpi_x, inner_xy[1]), width=kpi_w, height=inner_h, columns=2, align="bottom_left")

save()
```

### Diagnostic Scope & Audit Metadata

End-to-end engineering assessment of **`drawlib` (`v0.3.15`)** executed via **`pni501` `v0.2.0` (`full_audit`)**, combining deterministic Python AST verification, layered architecture analysis, hermetic `--network=none` Docker container testing, Trivy `0.69.3` filesystem & image security scanning, and `.pni/pni.toml` policy validation.

| Property | Value |
| :--- | :--- |
| **Target & Archetypes** | `drawlib` (`v0.3.15`, Python `>=3.11` [`3.11–3.14`], PEP 621 `uv` / `uv_build`, `py.typed`) — `library` (38 facade files / 20 top-level lazy exports) + `cli` (9 command modules, 39+ commands) |
| **Workflow & Policy** | `full_audit` (`wf-0c8d30b2`, PNI501 `v0.2.0`, `18` steps across `12` logical DAG stages, `.pni/pni.toml` with `5` active architectural waivers) — Git `main@28aff03e`, Evaluated `2026-11-22` |
| **Codebase Footprint** | `434` source files (`91,212` LOC, `317` classes, `2,089` functions) & `155` test files (`1,485` collected pytest items / `1,341` top-level AST tests) |
| **Overall Health Score** | **86 / 100 (`Grade A`)** (Deterministic Baseline `82` -> AI Delta `+4`, anchored within `±10 pt`/axis) — Docs `98`, Testing `96`, Deps `96`, Security `94`, Typing `90`, Arch `80`, Quality `50` |
| **Compliance & Findings** | `12 / 16` applicable rules `PASS` (`4 WARN`, `0 FAIL`, `1 N/A`; `12 / 17` total) — `0` CRIT, `0` HIGH, `446` MED, `14` LOW, `2` INFO (`462` total; `0` Drawlib CVEs, `0` secrets, `0` IaC misconfigs; `5` waivers matched `454` sites) |
