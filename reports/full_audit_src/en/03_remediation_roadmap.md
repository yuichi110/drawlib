# 3. Recommended Remediation Roadmap

Drawlib v0.3.15 enters this PNI501 v0.2.0 audit at **86/100 (Grade A)** with **zero `P0` critical/high blockers**—celebrating the complete in-tree closure of every major `v0.3.5` `P0`/`P1` milestone (`pillow>=13.0.0` clearing all 41 Pillow CVEs, non-root Docker `USER drawlib` `UID 10001`, `pkg.files` offline asset pre-validation, pre-baked Chromium + 83 asset packages, root `SECURITY.md` + Dependabot, and library-level `sys.exit(1)` cleanup). Building on that hardened baseline, this chapter specifies the **10 pre-sorted `v0.3.15` engineering actions (`0 P0`, `2 P1`, `8 P2`)** required to achieve a strictly acyclic `ARCH-02 PASS`, reduce builder cognitive complexity, and polish CLI/library hygiene, supply-chain pinning, container CVE hygiene, and branch coverage above `80%`.

```drawlib align=center code=hide file=ch03_remediation_roadmap.png caption="Figure 3.1 — Phased Engineering Remediation Timeline for Drawlib v0.3.15 (0 P0 · 2 P1 · 8 P2)"
from drawlib.canvas import save, setup
from drawlib.icons import phosphor
from drawlib.smartarts import KpiCards, Panel, Roadmap
from drawlib.styles import Colors, Styles

setup(width=166, height=88)

# 1. Top 3-Column Remediation Priority KPI Strip
kpis = KpiCards(
    style=Styles.Neutral,
    metric_style=Styles.DarkBold.patch(text_size=13.5),
    text_style=Styles.DarkBold.patch(text_size=10.5),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.28,
    spacing=3.5,
)
kpis.add(
    "0 P0",
    "Critical / High Clear",
    "v0.3.5 blockers resolved",
    style=Styles.SuccessNeutral,
    metric_style=Styles.SuccessBold.patch(text_size=13.5),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "2 P1",
    "Architecture & Complexity",
    "8->0 cyc · html/parallel",
    style=Styles.PrimaryNeutral,
    metric_style=Styles.PrimaryBold.patch(text_size=13.5),
    accent_style=Styles.PrimaryFlat,
)
kpis.add(
    "8 P2",
    "Polish & Hardening",
    "CLI, SHA, pip, >80% cov",
    style=Styles.Neutral,
    metric_style=Styles.DarkBold.patch(text_size=13.5),
    accent_style=Styles.SecondaryFlat,
)
kpis.draw(xy=(5.0, 66.5), width=156.0, height=16.5, columns=3, align="bottom_left")

# 2. Main Phased Execution Roadmap Panel
roadmap_panel = Panel(
    "Phased Remediation Execution Timeline (P1 -> P2-A -> P2-B)",
    "0 P0 · 2 P1 · 8 P2 Actions",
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
    text_style=Styles.DarkBold.patch(text_size=11.0),
    description_style=Styles.Dark.patch(text_size=9.6),
    spine_style=Styles.DarkBold,
    badge_style=Styles.SecondaryNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=10.0),
    icon_style=Styles.PrimaryBold,
    direction="vertical",
    curve_bend=0.0,
    card_shape="rounded_rect",
    spacing=2.2,
)
rm.add(
    "P1 — Eliminate 8 Static Import Cycles & Decompose Builder Hotspots",
    "Hoist parallel.py & base.py (8->0 cycles, ARCH-02 PASS); split html.py & cog=68/48 (#1–#2)",
    badge_text="P1",
    icon=phosphor.git_merge,
    style=Styles.PrimaryNeutral,
    badge_style=Styles.PrimaryFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=9.8),
    icon_style=Styles.PrimaryBold,
)
rm.add(
    "P2-A — Library Purity, CLI Ergonomics & Strict Typing Polish",
    "CLI --json & rules scope (#3); replace 34 print() (#4); dict[str,str] & env helper (#10)",
    badge_text="P2-A",
    icon=phosphor.sliders_horizontal,
    style=Styles.Neutral,
    badge_style=Styles.SecondaryNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=9.8),
    icon_style=Styles.DarkBold,
)
rm.add(
    "P2-B — Supply-Chain Hardening, Container Hygiene & >80% Branch Coverage",
    "Migrate build_html.sh (#5); SHA-pin Actions (#6); pip >=26.2 (#7); tests >80% (#8–#9)",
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

## 3.1 Remediation Strategy & Priority Horizons

> **Completed `v0.3.5` Milestones Verified in `v0.3.15`**: Every urgent blocker from the prior `v0.3.5` audit has been resolved and verified in-tree—including **`pillow>=13.0.0`** (`0` PyPI application CVEs in `uv.lock`), **non-root Docker `USER drawlib` (`UID 10001`)** (`0` `DS-0002` IaC misconfigurations), **`pkg.files` offline asset membership checks**, **pre-baked Chromium + 83 asset packages** in `.pni/dockerfiles/Dockerfile`, published **`SECURITY.md` + `.github/dependabot.yml`**, and complete removal of library-level **`sys.exit(1)`** calls.

With **zero `P0` blockers** remaining, the `v0.3.15` roadmap prioritizes **10 targeted engineering actions** across three clean execution waves:

1. **Wave `P1` — Architectural Acyclicity & Builder Complexity Decomposition (Actions `#1–#2`)**: Eliminate all `8` static import cycles (reaching `ARCH-02 PASS` with `0` cycles) and decompose the largest L6 compiler and orchestration routines (`compiler/html.py` at `1,989` LOC, `_execute_block_render_job` at cognitive complexity `68`, `format_project_manifest_toml` at `48`, plus `exporter_docx.py`/`compiler/jupyter.py`) into focused `<50` LOC units.
2. **Wave `P2-A` — Library Purity, CLI Ergonomics & Strict Typing (Actions `#3`, `#4`, `#10`)**: Add `--json` output to CLI inspection commands, scope `_ensure_overview_rules_cached()` away from read-only CLI invocations, replace `34` direct builder `print()` calls with quiet-aware logging or injected progress callbacks, tighten `dict[str, str]` typing in `manifest.py`, and centralize `15` `DRAWLIB_*` environment lookups.
3. **Wave `P2-B` — Supply-Chain Hardening, Container CVE Closure & Branch Coverage `>80%` (Actions `#5–#9`)**: Migrate the 109-LOC `docs_src/site/build_html.sh` script into typed Python `dcli`, pin GitHub Actions workflows to immutable 40-char commit SHAs, upgrade or strip container base-image `pip 25.0.1` (`6 -> 0` container app CVEs), and close remaining branch-coverage gaps in `parallel.py`, `commands/cache.py`, and `__main__.py`.

---

## 3.2 Action Plan Traceability Matrix (`P1 -> P2`)

The matrix below maps all **10 pre-sorted `v0.3.15` engineering actions (`2 P1` + `8 P2`)** to their exact target files, expected impacts, and PNI501 rule / CVE identifiers.

```drawlib align=center code=hide file=ch03_action_plan_matrix.png caption="Figure 3.2 — Action Plan Traceability Matrix Across All 10 Pre-Sorted Engineering Items (0 P0 · 2 P1 · 8 P2)"
from drawlib.canvas import save, setup
from drawlib.smartarts import Table
from drawlib.styles import Colors, Styles
from drawlib.text import text

setup(width=168, height=96)

text(
    (84.0, 91.2),
    "Action Plan Traceability Matrix — 10 Pre-Sorted Engineering Actions (0 P0 · 2 P1 · 8 P2)",
    style=Styles.DarkBold.patch(text_size=12.5),
)

table = Table(
    cell_style=Styles.White,
    text_style=Styles.Dark.patch(text_size=10.0),
    header_cell_style=Styles.PrimaryFlat,
    header_text_style=Styles.WhiteBold.patch(text_size=10.5),
    border_style=Styles.MutedThin,
    has_header=True,
)

# 1. Alternating neutral row fills
table.set_style_cell_evenodd(
    even_color=Colors.Light,
    even_text_style=Styles.Dark.patch(text_size=9.8),
    odd_color=Colors.White,
    odd_text_style=Styles.Dark.patch(text_size=9.8),
)

# 2. Priority column styling (rows 1-2 P1, rows 3-10 P2)
table.set_style_cell(
    background_color=Colors.PrimaryNeutral,
    text_style=Styles.PrimaryBold.patch(text_size=9.8),
    rows=[1, 2],
    columns=[0],
)
table.set_style_cell(
    background_color=Colors.Neutral,
    text_style=Styles.DarkBold.patch(text_size=9.8),
    rows=[3, 4, 5, 6, 7, 8, 9, 10],
    columns=[0],
)

# 3. Re-apply header row style AFTER set_style_cell_evenodd
table.set_style_cell_header(
    background_color=Colors.Primary,
    text_style=Styles.WhiteBold.patch(text_size=10.2),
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
    ["Priority · #", "Action Title", "Target Files", "Expected Impact", "Related Rules / CVEs"],
    [
        "[P1] · #1\narch",
        "Eliminate all 8 static import\ncycles (builder & diagrams)",
        "parallel.py, html.py,\njupyter.py, base.py",
        "Static cycles 8 -> 0;\nachieves ARCH-02 PASS",
        "common/architecture,\ncommon/maintainability",
    ],
    [
        "[P1] · #2\nquality",
        "Decompose top cognitive-\ncomplexity builder functions",
        "compiler/html.py,\nparallel.py, manifest.py",
        "Helpers <50 LOC; lifts\nSIG maintainability",
        "common/maintainability",
    ],
    [
        "[P2] · #3\nquality",
        "Add --json on CLI list cmds &\nscope rules cache pre-warm",
        "_cli/_drawlib.py,\ncache.py, rules.py",
        "clig.dev scriptability &\nread-only container safe",
        "common/cli_guidelines",
    ],
    [
        "[P2] · #4\nquality",
        "Replace 34 builder print()\nwith logger/progress hooks",
        "progress.py, parallel.py,\ncompiler/jupyter.py",
        "Keeps drawlib.tools\nstdout-clean embedded",
        "common/\nlibrary_guidelines",
    ],
    [
        "[P2] · #5\nmaint",
        "Migrate 109-LOC Bash script\nbuild_html.sh into dcli",
        "docs_src/site/build_html.sh,\ndcli/docs/builder.py",
        "Eliminates sole legacy\nshell script finding",
        "common/supply_chain",
    ],
    [
        "[P2] · #6\nsecurity",
        "Pin GitHub Actions steps to\nimmutable 40-char SHAs",
        "quality.yml, release.yml,\nut_template.yml",
        "Maximizes OpenSSF\nPinned-Dependencies",
        "common/supply_chain",
    ],
    [
        "[P2] · #7\nsecurity",
        "Upgrade or strip base-image\npip 25.0.1 in Dockerfiles",
        ".pni/dockerfiles/Dockerfile,\nDockerfile.test_pypi",
        "Container image app\nCVEs reduced 6 -> 0",
        "security_vulnerability,\nCVE-2026-8643/-13346",
    ],
    [
        "[P2] · #8\ntesting",
        "Close coverage gaps in CLI\ncache & parallel workers",
        "test_cli_css.py, __main__.py,\ntest_parallel_build.py",
        "Clears non-generated\n<65% line-cov modules",
        "python/testing",
    ],
    [
        "[P2] · #9\ntesting",
        "Increase branch coverage for\nparallel.py & CLI cache",
        "parallel.py, __main__.py,\n_cli/commands/cache.py",
        "Raises critical CLI &\nparallel branch cov >80%",
        "common/\nruntime_verification",
    ],
    [
        "[P2] · #10\ntyping",
        "Tighten dict/Any types &\ncentralize DRAWLIB_* env",
        "manifest.py, browser.py,\ncache.py, progress.py",
        "Higher typing precision\n& cleaner embeddability",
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

### Summary Table of All 10 Pre-Sorted Action Items

| # | Priority | Category | Action Title | Target Files | Related Rules / CVEs | Expected Impact |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **`P1`** | `architecture` | **Eliminate all 8 static import cycles in builder and diagram modules** | `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/doc_builder/compiler/html.py`, `src/drawlib/_builder/doc_builder/compiler/jupyter.py`, `src/drawlib/_builder/doc_builder/compiler/base.py` | `common/architecture`, `common/maintainability` | Reduces static/runtime circular dependencies `8 -> 0`; achieves strict `ARCH-02 PASS`. |
| **2** | **`P1`** | `code_quality` | **Decompose top cognitive-complexity builder functions** | `src/drawlib/_builder/doc_builder/compiler/html.py`, `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/_common/manifest.py` | `common/maintainability` | Improves SIG maintainability, lowers review risk, and boosts unit testability (`< 50` LOC helpers). |
| **3** | **`P2`** | `code_quality` | **Add `--json` output flag to CLI catalog inspection commands and scope rules cache pre-warming** | `src/drawlib/_cli/_drawlib.py`, `src/drawlib/_cli/commands/cache.py`, `src/drawlib/_cli/commands/rules.py` | `common/cli_guidelines` | Improves `clig.dev` scriptability and guarantees read-only container CLI safety. |
| **4** | **`P2`** | `code_quality` | **Replace direct stdout `print()` calls in programmatic builder modules with logger/progress callbacks** | `src/drawlib/_builder/_common/progress.py`, `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/doc_builder/compiler/jupyter.py` | `common/library_guidelines` | Keeps `drawlib.tools` stdout-clean when embedded inside services, notebooks, or external CLIs. |
| **5** | **`P2`** | `maintainability` | **Migrate oversized Bash script `docs_src/site/build_html.sh` into typed Python `dcli`** | `docs_src/site/build_html.sh`, `tools/dcli/docs/builder.py` | `common/supply_chain` | Eliminates the sole legacy-language shell script finding and improves cross-platform maintainability. |
| **6** | **`P2`** | `security` | **Pin GitHub Actions steps to immutable commit SHAs** | `.github/workflows/quality.yml`, `.github/workflows/release.yml`, `.github/workflows/ut_template.yml` | `common/supply_chain` | Eliminates mutable tag hijacking risk and maximizes OpenSSF Scorecard `Pinned-Dependencies`. |
| **7** | **`P2`** | `security` | **Upgrade or strip base-image `pip 25.0.1` in container Dockerfiles** | `.pni/dockerfiles/Dockerfile`, `tools/docker/Dockerfile.test_pypi` | `common/security_vulnerability`, `CVE-2026-8643`, `CVE-2026-13346` | Brings Trivy container image application CVEs from `6 -> 0`. |
| **8** | **`P2`** | `testing` | **Close remaining branch coverage gaps in CLI cache commands and parallel build workers** | `tests/drawlib/cli/test_cli_css.py`, `tests/drawlib/doc_builder/test_parallel_build.py`, `src/drawlib/__main__.py` | `python/testing` | Eliminates remaining non-generated `<65%` line-coverage modules. |
| **9** | **`P2`** | `testing` | **Increase branch coverage for `parallel.py` and CLI cache commands** | `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_cli/commands/cache.py`, `src/drawlib/__main__.py` | `common/runtime_verification` | Raises critical CLI and parallel orchestration branch coverage `>80%`. |
| **10** | **`P2`** | `typing` | **Tighten unparameterized `dict`/`Any` annotations and centralize builder env/logging** | `src/drawlib/_builder/_common/manifest.py`, `src/drawlib/_builder/_common/browser.py`, `src/drawlib/_builder/_common/cache.py`, `src/drawlib/_builder/_common/progress.py` | `python/typing`, `python/modern_stack` | Improves typing precision and programmatic embeddability without polluting stdout. |

---

## 3.3 Detailed Engineering Specifications by Priority Tier

### Phase `P1` — Architectural Acyclicity & Builder Complexity Decomposition (`2 Actions`)

#### Action #1 (`[P1]` · `architecture`): Eliminate all 8 static import cycles in builder and diagram modules
- **Target Files**: `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/doc_builder/compiler/html.py`, `src/drawlib/_builder/doc_builder/compiler/jupyter.py`, `src/drawlib/_builder/doc_builder/compiler/base.py`
- **Related Rules**: `common/architecture`, `common/maintainability`
- **Implementation Guidance**: Promote `parallel.py` above `src/drawlib/_builder/_common/` (e.g., to `src/drawlib/_builder/parallel.py`) so worker orchestration depends strictly downward on `_common` and compilers (breaking all `5` deferred worker cycles). Move shared `resolve_favicon_href` and `resolve_logo_hrefs` helpers into `compiler/base.py` (breaking the `compiler/html.py <-> compiler/jupyter.py` cycle), and extract a shared endpoint `Protocol` to decouple `_edge.py <-> _junction.py` inside `src/drawlib/_diagrams/{architecture,flow}`.
- **Expected Impact**: Reduces static/runtime circular dependencies from `8` to `0` across all `434` source modules and achieves strict `ARCH-02 PASS`.

#### Action #2 (`[P1]` · `code_quality`): Decompose top cognitive-complexity builder functions
- **Target Files**: `src/drawlib/_builder/doc_builder/compiler/html.py`, `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/_common/manifest.py`
- **Related Rules**: `common/maintainability`
- **Implementation Guidance**: Extract mode-specific compilation units (site, doc, catalog, bundled Jupyter) out of `compiler/html.py` (`1,989` LOC) into dedicated sibling modules. Split `_execute_block_render_job` (cognitive complexity `68`) in `parallel.py` and `format_project_manifest_toml` (cognitive complexity `48`) in `manifest.py`—alongside high-branch routines in `exporter_docx.py` and `compiler/jupyter.py`—into cohesive helper functions under `50` LOC.
- **Expected Impact**: Substantially improves SIG maintainability, lowers PR review risk across the top `risk_score = 1.00` hotspots, and simplifies isolated unit testing of parallel and manifest serialization paths.

---

### Phase `P2` — Library/CLI Ergonomics, Supply-Chain Hardening & Coverage Polish (`8 Actions`)

#### Action #3 (`[P2]` · `code_quality`): Add `--json` output flag to CLI catalog inspection commands and scope rules cache pre-warming
- **Target Files**: `src/drawlib/_cli/_drawlib.py`, `src/drawlib/_cli/commands/cache.py`, `src/drawlib/_cli/commands/rules.py`
- **Related Rules**: `common/cli_guidelines`
- **Implementation Guidance**: Restrict `_ensure_overview_rules_cached()` strictly to `rules` and `init` commands so read-only CLI commands never perform implicit disk writes, and add a machine-readable `--json` output flag on `list` commands (`cache list`, `rules list`, `styles`, `colors`).
- **Expected Impact**: Improves `clig.dev` scriptability for CI pipelines and guarantees read-only CLI safety inside immutable containers.

#### Action #4 (`[P2]` · `code_quality`): Replace direct stdout `print()` calls in programmatic builder modules with logger/progress callbacks
- **Target Files**: `src/drawlib/_builder/_common/progress.py`, `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_builder/doc_builder/compiler/jupyter.py`
- **Related Rules**: `common/library_guidelines`
- **Implementation Guidance**: Replace the `34` direct `print()` calls across programmatic builder modules with a quiet-aware structured logger or an injectable progress callback supplied exclusively by CLI entrypoints.
- **Expected Impact**: Keeps `drawlib.tools.build_*()` invocations stdout-clean when embedded inside web backends, Jupyter notebooks, or third-party automation tools.

#### Action #5 (`[P2]` · `maintainability`): Migrate oversized Bash script `docs_src/site/build_html.sh` into typed Python `dcli`
- **Target Files**: `docs_src/site/build_html.sh`, `tools/dcli/docs/builder.py`
- **Related Rules**: `common/supply_chain`
- **Implementation Guidance**: Move the 109-LOC multi-step HTML site build logic from `docs_src/site/build_html.sh` into typed Python inside `tools/dcli/docs/builder.py`, leaving `build_html.sh` as a minimal `<30` LOC wrapper delegating directly to `./dcli docs build site`.
- **Expected Impact**: Eliminates the sole legacy-language shell script finding and unifies cross-platform build maintenance.

#### Action #6 (`[P2]` · `security`): Pin GitHub Actions steps to immutable commit SHAs
- **Target Files**: `.github/workflows/quality.yml`, `.github/workflows/release.yml`, `.github/workflows/ut_template.yml`
- **Related Rules**: `common/supply_chain`
- **Implementation Guidance**: Replace floating major version tags (`@v7`, etc.) across `.github/workflows/*.yml` with full 40-character immutable commit SHAs accompanied by inline version comments; rely on existing `.github/dependabot.yml` `github-actions` rules for weekly automated SHA bumps.
- **Expected Impact**: Eliminates mutable action tag hijacking risk and maximizes the OpenSSF Scorecard `Pinned-Dependencies` score.

#### Action #7 (`[P2]` · `security`): Upgrade or strip base-image `pip 25.0.1` in container Dockerfiles
- **Target Files**: `.pni/dockerfiles/Dockerfile`, `tools/docker/Dockerfile.test_pypi`
- **Related Rules & Advisories**: `common/security_vulnerability`, `CVE-2026-8643`, `CVE-2026-13346`
- **Implementation Guidance**: Upgrade system `pip` to `>=26.2.0` (or strip unused system `pip` / refresh to newer `uv`/Python slim base image digests) across `.pni/dockerfiles/Dockerfile` and `tools/docker/Dockerfile.test_pypi`.
- **Expected Impact**: Eliminates all `6` Trivy container-image application CVEs (`6 -> 0`) and reduces Debian bookworm harness OS CVE exposure.

#### Action #8 (`[P2]` · `testing`): Close remaining branch coverage gaps in CLI cache commands and parallel build workers
- **Target Files**: `tests/drawlib/cli/test_cli_css.py`, `tests/drawlib/doc_builder/test_parallel_build.py`, `src/drawlib/__main__.py`
- **Related Rules**: `python/testing`
- **Implementation Guidance**: Add mocked unit tests exercising `cache download`/`cache clear` flag combinations, worker-pool exception fallback paths in `parallel.py`, and direct `python -m drawlib` module execution.
- **Expected Impact**: Eliminates the remaining non-generated modules falling below `65%` line coverage.

#### Action #9 (`[P2]` · `testing`): Increase branch coverage for `parallel.py` and CLI cache commands
- **Target Files**: `src/drawlib/_builder/_common/parallel.py`, `src/drawlib/_cli/commands/cache.py`, `src/drawlib/__main__.py`
- **Related Rules**: `common/runtime_verification`
- **Implementation Guidance**: Expand targeted branch tests for `ProcessPoolExecutor` exception handling, worker count / `DRAWLIB_*` environment overrides in `parallel.py`, mocked cache download/clear error branches in `commands/cache.py`, and `src/drawlib/__main__.py` entrypoint dispatch.
- **Expected Impact**: Lifts branch coverage on critical CLI and parallel orchestration code paths above `80%`.

#### Action #10 (`[P2]` · `typing`): Tighten unparameterized `dict`/`Any` annotations and centralize builder env/logging
- **Target Files**: `src/drawlib/_builder/_common/manifest.py`, `src/drawlib/_builder/_common/browser.py`, `src/drawlib/_builder/_common/cache.py`, `src/drawlib/_builder/_common/progress.py`
- **Related Rules**: `python/typing`, `python/modern_stack`
- **Implementation Guidance**: Parameterize remaining unparameterized `dict`/`Any` annotations (`dict[str, str]`, etc.) in `manifest.py`, centralize the `15` scattered `DRAWLIB_*` environment variable lookups into a typed settings helper, and align diagnostic emission with structured logging / progress callbacks.
- **Expected Impact**: Strengthens static typing precision and improves programmatic embeddability across builder subsystems.
