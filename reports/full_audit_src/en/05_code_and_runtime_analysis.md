# 5. Deep Dive: Code Quality, Testing & Runtime

Drawlib v0.3.15 pairs **100.0%** static function type-annotation coverage (`2,089 / 2,089` functions) and **99.3%** Google-style docstring discipline across `434` source modules (`91,212` LOC, `317` classes) with an **86.8%** line-covered (`75.8%` branch-covered) test suite—and with headless Chromium (`libatomic1` + `chromium-headless-shell`) and all `83` cached asset packages pre-baked into `.pni/dockerfiles/Dockerfile`, hermetic `--network=none` container runtime verification (`container_runtime_audit`: **96/100, Grade S**) achieves a **100.0% pass rate on all executed tests (`1,480 passed`, `0 failed`, `0 errors`, `5` clean environment skips)**.

```drawlib align=center code=hide file=ch05_module_fitness_heatmap.png caption="Figure 5.1 — Subsystem × Quality Dimension Fitness Matrix (Drawlib v0.3.15) highlighting uniform typing, 91.2% offline _slide coverage (PPTX 89.5%), localized exporter complexity, and parallel.py / cache.py targets."
from drawlib.canvas import save, setup
from drawlib.charts.heatmap import HeatmapChart
from drawlib.icons import phosphor
from drawlib.smartarts import CardList, Panel
from drawlib.styles import Styles

setup(width=184, height=90)

chart = HeatmapChart(
    styles=[
        Styles.DangerFlat,
        Styles.WarningNeutral,
        Styles.Neutral,
        Styles.PrimaryNeutral,
    ],
    x_categories=[
        "Type\nSafety",
        "Docstring\nHygiene",
        "Import\nHygiene",
        "Complexity\nHealth",
        "Offline\nLine Cov",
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
    title="Subsystem × Engineering Quality Fitness Matrix (v0.3.15, 0–100%)",
    title_style=Styles.DarkBold.patch(text_size=12.0),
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
    "Complexity\nHealth",
    "exporter_docx.py",
    22.0,
    label="22.0%\ncog=178",
    style=Styles.DangerFlat,
)
chart.set_cell(
    "Import\nHygiene",
    "parallel.py",
    58.0,
    label="58.0%\n5 cycles",
    style=Styles.WarningNeutral,
)
chart.set_cell(
    "Offline\nLine Cov",
    "parallel.py",
    61.1,
    label="61.1%\n50.6% br",
    style=Styles.WarningNeutral,
)
chart.set_cell(
    "Offline\nLine Cov",
    "_cli/commands/cache.py",
    61.2,
    label="61.2%\n30.0% br",
    style=Styles.WarningNeutral,
)

chart.draw(xy=(24.0, 18.0))
chart.draw_colorbar(
    xy=(40.0, 5.5),
    text_style=Styles.Dark.patch(text_size=9.8),
    length=64.0,
    thickness=2.2,
    value_format="{:.0f}%",
    label="Normalized Dimension Fitness Score (%)",
)

panel = Panel(
    "Key Diagnostic Outliers",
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
    text_style=Styles.DarkBold.patch(text_size=10.3),
    description_style=Styles.Dark.patch(text_size=9.6),
    badge_shape="rounded_rect",
    badge_style=Styles.PrimaryNeutral,
    badge_text_style=Styles.PrimaryBold.patch(text_size=9.8),
    spacing=2.6,
)
cards.add(
    "100% Offline Exec Pass",
    "1,480/1,480 executed pass;\n_slide jumped 11.1% -> 91.2%",
    badge_text="OK",
)
cards.add(
    "Exporter Complexity",
    "render_chapter=178 &\n_compile_jupyter=156",
    badge_text="C1",
    badge_style=Styles.DangerFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=9.8),
)
cards.add(
    "parallel.py & cache.py",
    "61.1% cov & 5 worker cycles;\ncache.py at 61.2% (30% br)",
    badge_text="R1",
    badge_style=Styles.WarningFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=9.8),
)
cards.draw(in_xy, width=in_w, height=in_h)

save()
```

---

## 5.1 Static AST Code Quality, Typing & Maintainability

PNI's deterministic Python AST audit (`python_ast_audit`: **88/100, Grade A**) inspected all `434` non-generated source modules (`91,212` LOC, `317` classes, and `2,089` functions/methods; `**/*_generated.py` icon wrappers excluded from human-authored AST lint). Across core layers (`_core/l1_core` through `_core/l4_canvas`) and domain packages (`_charts`, `_diagrams`, `_smartarts`, `_graph`, `_icons`, `_slide`, `_anim`), static hygiene remains highly disciplined while growth in multi-format document/Jupyter exporters concentrates maintainability work into a bounded set of builder modules:

| Static Quality & Maintainability Metric | Measured Value | Rule Threshold / Target | Status & Engineering Interpretation |
| :--- | :---: | :---: | :--- |
| **Function Type-Annotation Coverage** | **`100.0%`** (`2,089/2,089`) | `>= 95.0%` (`python/typing`) | **PASS** — `src/drawlib/py.typed` (PEP 561), `0` unscoped `# type: ignore`, `0` `ty` errors, runtime Pydantic `@validate_call`; `200` weak `Any`/unparameterized `dict` hints and `162` untyped constant class attrs remain as minor cleanup. |
| **Docstring Coverage** | **`99.3%`** | `>= 90.0%` (`python/code_quality`) | **PASS** — `0` empty docstrings; only `12` `@property` setters across `_mindmap.py`, `_tree.py`, and `_bulletpoints.py` omit one-liners. |
| **Import Hygiene & Dependency Parity** | **`99.3%`** | `>= 95.0%` (`python/modern_stack`) | **PASS** — `0` wildcard imports, `0` undeclared dependencies, `0` Python `>=3.11` version mismatches; `unused_dependencies=['python_docx']` is a benign PyPI-vs-import alias for `import docx`. |
| **Static Module Test Coverage** | **`100.0%`** (`155` files) | `>= 90.0%` (`python/testing`) | **PASS** — `1,341` AST test functions (`1,485` collected pytest items) mirroring `src/drawlib/` with `0` assertion-free tests. |
| **Global State & Bug-Risk Idioms** | **`0` / `0`** | `0` (`common/maintainability`) | **PASS** — Canvas lifecycle state is encapsulated inside `_core/l4_canvas/_base.py` with `0` mutable global leaks and `0` bug-risk idioms. |
| **Static Import Cycles** | **`8` static (`0` layer)** | `0` (`common/architecture`) | **WARN** — `40` type-only cycles are isolated under `if TYPE_CHECKING:`; `8` static cycles comprise `5` deferred worker imports in `_builder/_common/parallel.py`, `1` deferred `compiler/html.py <-> compiler/jupyter.py` cycle, and `2` sibling `_edge <-> _junction` cycles in `_diagrams/{architecture,flow}`. |
| **High-Complexity Functions (`> SIG`)** | **`442`** | `<= 50` LOC / `<= 15` cog (`SIG`) | **WARN** — Concentrated in Markdown/OpenXML/Jupyter compilers (`exporter_docx.py`, `options.py`, `compiler/jupyter.py`, `merger.py`, `parallel.py`, `manifest.py`). |
| **Wide Parameter Signatures (`> 6` args)** | **`0` unwaived (`353` waived)** | `<= 6` positional (`SIG`) | **WAIVED (`.pni/pni.toml`)** — `353` declarative keyword-only (`*`) styling, typography, and layout APIs waived via `ast/excessive_parameters`. |
| **12-Factor / PRR Operational Hygiene** | **`0` missing I/O timeouts** | `common/production_readiness` | **PASS / INFO** — `0` missing I/O timeouts; `15` scattered `os.environ` reads, `34` non-CLI `print()` calls (`progress.py`, `parallel.py`, `compiler/jupyter.py`, `exporter_jupyter.py`, `processor.py`, `viewer.py`), and `1,251` legacy `os.path` (`PTH`) modernization hints remain. |

### Top 10 Cognitive-Complexity Hotspots (`common/maintainability`)

While foundational geometry, icon, and canvas primitives stay compact, multi-format document compilation (`DOCX`, `HTML`, `Jupyter`, and parallel fence workers) accumulates deep nested branching when walking `markdown-it-py` token streams and emitting format-specific artifacts:

| # | File & Line | Function / Method | Lines | Branches | Cognitive Complexity | Primary Responsibility & Decomposition Strategy |
| :-: | :--- | :--- | :---: | :---: | :---: | :--- |
| 1 | `src/drawlib/_builder/doc_builder/exporter_docx.py:583` | `render_chapter` | `284` | `56` | **`178`** | Monolithic Markdown token-stream loop emitting headings, callouts, lists, code fences, images, and tables; split into a per-token dispatch table. |
| 2 | `src/drawlib/_builder/doc_builder/processor/options.py:95` | `parse_block_info` | `104` | `45` | **`157`** | Parses ```` ```drawlib ```` fence attributes (`file`, `width`, `align`, `code`, `caption`, etc.); extract per-key validator functions. |
| 3 | `src/drawlib/_builder/doc_builder/compiler/jupyter.py:457` | `_compile_jupyter_locales` | `421` | `46` | **`156`** | Orchestrates multilingual `.ipynb` compilation, asset bundling, dry-run validation, and landing-page synthesis; split into per-locale pipeline stages. |
| 4 | `src/drawlib/_builder/doc_builder/exporter_docx.py:315` | `_render_inline` | `128` | `36` | **`102`** | Inline formatting state machine (`strong`, `em`, `code_inline`, `link`, math/HTML spans); extract dedicated inline span emitters. |
| 5 | `src/drawlib/_builder/doc_builder/merger.py:150` | `build_merged_html` | `288` | `41` | **`88`** | Multi-chapter HTML concatenation, heading-level shifting, anchor rewriting, and TOC synthesis; separate into discrete AST passes. |
| 6 | `src/drawlib/_smartarts/_table.py:490` | `_draw_border_lines` | `96` | `32` | **`74`** | Resolves outer (`top`, `bottom`, `left`, `right`), header (`top2`, `left2`), and inner grid strokes; separate perimeter vs. inner-grid helpers. |
| 7 | `src/drawlib/_builder/_common/parallel.py:380` | `_execute_block_render_job` | `110` | `20` | **`68`** | Worker-side execution of parallel diagram/slide render jobs with style injection, caching, and error wrapping; decouple job dispatch via protocol callbacks. |
| 8 | `src/drawlib/_builder/doc_builder/exporter_docx.py:444` | `_emit_table` | `100` | `20` | **`57`** | Converts Markdown tables into OpenXML `<w:tbl>` structures with column alignments and cell shading. |
| 9 | `src/drawlib/_builder/doc_builder/exporter_docx.py:903` | `export_chapters_to_docx` | `227` | `26` | **`52`** | Orchestrates cover page, TOC field generation, chapter assembly, and deterministic OPC zip timestamp normalization. |
| 10 | `src/drawlib/_builder/_common/manifest.py:832` | `format_project_manifest_toml` | `172` | `19` | **`48`** | Serializes normalized `drawlib.toml` tables (`[project]`, `[i18n]`, `[seo]`) with deterministic key ordering; factor per-section formatters. |

### Library vs. CLI Boundary Hygiene (`library_hygiene_audit`: **94/100, Grade S**; `cli_guidelines_audit`: **93/100, Grade S**)

`src/drawlib/__init__.py` implements **PEP 562 lazy `__getattr__` + `__dir__` loading** with an explicit `__all__` across 20 submodules, ensuring `import drawlib` executes in milliseconds with zero heavy Matplotlib/Playwright initialization or network side effects. Three minor boundary couplings merit cleanup in `P2`:
1. **Library-Level `sys.exit(1)` Calls**: `src/drawlib/_core/l1_core/_settings.py` (lines `124`, `319`, `326`, `335`) and `src/drawlib/_builder/doc_builder/processor/viewer.py` (lines `193`, `197`, `249`) invoke `sys.exit(1)` directly instead of raising `ValueError` or a typed `DrawlibError` caught solely at `src/drawlib/_cli/_drawlib.py`.
2. **Non-CLI Stdout `print()` & Side Effects**: `34` direct `print()` calls across internal builder modules (`progress.py`, `parallel.py`, `compiler/jupyter.py`, `exporter_jupyter.py`, `processor.py`, `viewer.py`) should migrate to structured `logging` or injected reporter callbacks, and `main_callback()` at `src/drawlib/_cli/_drawlib.py:129` invokes `_ensure_overview_rules_cached()` on every non-`cache` CLI command.
3. **Subprocess Timeout & Environment Centralization**: `install_headless_chromium()` at `src/drawlib/_builder/_common/browser.py:306` invokes `subprocess.run(...)` without an explicit `timeout=300` guard, and `15` direct `os.environ` lookups across `_builder/_common/{browser.py,cache.py,office.py,parallel.py}`, `exporter_pdf.py`, `viewer.py`, `rules_builder.py`, and `_core/l3_external/_download.py` should be consolidated into a typed configuration helper.

---

## 5.2 Clean-Room Container Verification & Measured Coverage

Static test analysis (`python_test_audit`: **95/100, Grade S**) confirmed `155` test files and `1,341` AST test functions (`1,485` collected pytest items with parametrization) achieving **100.0% static module mirror coverage** and **zero assertion-free tests**—enforced by `tests/conftest.py`, which resets canvas state via an `autouse` fixture and intercepts `pytest_runtest_call` to verify rendered outputs pixel-for-pixel against `*_answers/*.png` baselines.

PNI executed **4 containerized runtime verification stages** (`container_runtime_audit`: **96/100, Grade S**, `status="passed"`) inside `.pni/dockerfiles/Dockerfile` (`ghcr.io/astral-sh/uv:python3.12-bookworm-slim` + `pytest-cov`, pre-baking `libatomic1`, headless Chromium shell, and all `83` Drawlib asset packages under non-root `USER pni`, `UID 10001`) with external networking completely disabled (`--network=none`) during test execution:

```drawlib align=center code=hide file=ch05_runtime_coverage_breakdown.png caption="Figure 5.2 — Hermetic container runtime verification KPIs (RV-01 through RV-04, 1,480/1,480 executed tests passing) and lowest-covered non-generated modules under --network=none."
from drawlib.canvas import save, setup
from drawlib.charts.bar import BarChart
from drawlib.icons import phosphor
from drawlib.smartarts import KpiCards, Panel
from drawlib.styles import Styles

setup(width=176, height=86)

left_panel = Panel(
    "Clean-Room Stages (--network=none)",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral,
    text_style=Styles.DarkBold.patch(text_size=10.8),
    icon=phosphor.cube,
    icon_style=Styles.PrimaryBold,
    header_variant="filled",
    header_height=8.8,
)
left_panel.draw((5.0, 6.0), width=64.0, height=74.0, align="bottom_left")
l_xy, l_w, l_h = left_panel.get_content_box((5.0, 6.0), width=64.0, height=74.0, padding=(2.6, 2.8))

kpis = KpiCards(
    style=Styles.White,
    metric_style=Styles.PrimaryBold.patch(text_size=12.6),
    text_style=Styles.DarkBold.patch(text_size=10.0),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.31,
    spacing=2.5,
)
kpis.add(
    "PASS",
    "RV-01 Harness Build (138.75s)",
    "Py 3.12 + Chromium + 83 assets",
    metric_style=Styles.SuccessBold.patch(text_size=12.6),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "100%",
    "RV-02 Offline (1,480/1,480)",
    "0 failed · 0 err · 5 env skips",
    metric_style=Styles.SuccessBold.patch(text_size=12.6),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "86.8%",
    "RV-03 Line Cov (75.8% Br)",
    "40,102 / 46,204 statements",
    metric_style=Styles.PrimaryBold.patch(text_size=12.6),
    accent_style=Styles.PrimaryFlat,
)
kpis.add(
    "PASS",
    "RV-04 Smoke Check (1.79s)",
    "drawlib --help & import drawlib",
    metric_style=Styles.SuccessBold.patch(text_size=12.6),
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
    title="Lowest-Covered Non-Generated Modules (%)",
    title_style=Styles.DarkBold.patch(text_size=11.6),
    axis_text_style=Styles.Dark.patch(text_size=9.8),
    grid_style=Styles.MutedThin,
    value_text_style=Styles.DarkBold.patch(text_size=9.5),
    value_format="{:.1f}%",
)
bar.add_series("Line Coverage (%)", [0.0, 33.3, 37.5, 50.0, 61.1, 61.2, 61.5], style=Styles.PrimaryFlat)
bar.add_series("Branch Coverage (%)", [0.0, 0.0, 0.0, 0.0, 50.6, 30.0, 0.0], style=Styles.SecondaryNeutral)
bar.configure_x_axis(min_value=0.0, max_value=80.0, tick_step=20.0, unit="%")
bar.draw(xy=(91.0, 7.0))
bar.draw_legend(
    xy=(94.0, 70.0),
    text_style=Styles.Dark.patch(text_size=9.8),
    orientation="horizontal",
    item_gap=5.0,
)

save()
```

### Subsystem & Lowest-Covered Modules Inventory (`RV-03`: `86.8%` Line, `75.8%` Branch)

Across all `46,204` executable statements in `src/drawlib/`, `pytest-cov` recorded `40,102` covered lines (**`86.8%`**) and **`75.8%`** branch coverage. Core and exporter subsystems now exhibit uniformly strong offline coverage—`_diagrams & _graph` (**`95.9%`**, `9,394/9,792`), `compiler/html.py` (**`95.1%`**, `716/753`), `_core/l1..l4` (**`94.3%`**, `5,417/5,743`), `_charts & _smartarts` (**`92.7%`**, `6,754/7,284`), `cache.py` (**`92.3%`**, `298/323`), `_slide` (**`91.2%`**, `1,479/1,621`, with `_pptx_writer.py` surging from `11.1%` to **`89.5%`** and `_pptx_dom.py` from `58.6%` to **`85.7%`**), `compiler/pdf.py` (**`90.5%`**, `95/105`), `compiler/jupyter.py` (**`83.1%`**, `290/349`), and `exporter_docx.py` (**`82.5%`**, `514/623`).

Remaining low-coverage modules fall cleanly into three buckets: (1) thin CLI/package `__main__.py` and lazy `__getattr__` facade modules, (2) auto-generated `*_generated.py` icon wrappers (`51.6%`–`52.7%`, sampled rather than exhaustively invoked), and (3) two substantive runtime modules (`_builder/_common/parallel.py` and `_cli/commands/cache.py`):

| Module Path (Sorted Ascending by Line Coverage) | Line Coverage | Branch Coverage | Covered / Total Stmts | Primary Uncovered Lines & Root Cause |
| :--- | :---: | :---: | :---: | :--- |
| `src/drawlib/__main__.py` | **`0.0%`** | `0.0%` | `0 / 6` | Lines `12–23`: `python -m drawlib` wrapper not invoked directly by CLI runner tests (`CliRunner` invokes the Typer app directly). |
| `src/drawlib/_icons/__init__.py` | **`33.3%`** | `0.0%` | `7 / 21` | Lines `99–109`: Lazy `__getattr__` fallback branches and `AttributeError` paths on the internal icon package root. |
| `src/drawlib/_icons/font_icons/__init__.py` | **`37.5%`** | `0.0%` | `6 / 16` | Lines `24–38`: Lazy attribute resolution and `dir()` introspection helpers. |
| `src/drawlib/_icons/png_icons/__init__.py` | **`50.0%`** | `0.0%` | `6 / 12` | Lines `57–66`: Lazy PNG icon suite loader error/fallback branches. |
| `src/drawlib/_icons/font_icons/phosphor/_generated.py` | **`51.6%`** | `N/A` | `1,580 / 3,064` | Auto-generated Phosphor glyph wrappers (representative subset exercised by visual tests). |
| `src/drawlib/_icons/png_icons/aws/_generated.py` | **`51.6%`** | `N/A` | `342 / 663` | Auto-generated AWS architecture icon wrappers (`azure/_generated.py` `52.1%` `263/505`, `gcp/_generated.py` `52.7%` `266/505`). |
| `src/drawlib/_builder/_common/parallel.py` | **`61.1%`** | `50.6%` | `317 / 519` | Lines `57, 125–133+`: Multiprocessing worker-pool fallback, signal/error propagation, and serial-vs-parallel worker paths. |
| `src/drawlib/_cli/commands/cache.py` | **`61.2%`** | `30.0%` | `41 / 67` | Lines `40–43, 58–64+`: CLI `drawlib cache` download/prune error-handling and interactive confirmation branches. |
| `src/drawlib/diagrams/__init__.py` | **`61.5%`** | `0.0%` | `8 / 13` | Lines `39–43`: Public lazy `__getattr__` / `AttributeError` guard on `drawlib.diagrams`. |

---

## 5.3 Air-Gapped Verification Progression (v0.3.5 -> v0.3.15) & Clean-Room Skip Inventory

Running `pytest` inside a fully air-gapped `--network=none` container eliminates false confidence from online GitHub Actions runners where outbound requests to `github.com` and `cdn.playwright.dev` succeed transparently. Between v0.3.5 and v0.3.15, **both previously identified air-gapped defects were completely closed**, lifting offline execution to **`1,480 passed`, `0 failed`, `0 errors`** in `722.24s`:

1. **Offline Icon Lookup Guard (`RESOLVED`)**: `find_package_for_resource_path()` and `find_package_for_icon_path()` in `src/drawlib/_release_assets.py` validate `normalized in pkg.files` prior to returning a package, and `resolve_png_icon_path()` in `src/drawlib/_icons/png_icons/_base.py` short-circuits missing names before calling `download_if_not_exist()`. All negative icon tests now pass offline with `0` DNS lookups.
2. **Pre-Baked Headless Chromium & Full Asset Cache (`RESOLVED`)**: `.pni/dockerfiles/Dockerfile` now pre-installs `libatomic1`, Playwright OS dependencies (`playwright install-deps chromium`), `chromium-headless-shell` (`playwright install --only-shell chromium`), and all `83` Drawlib font/icon asset packages (`drawlib cache download --all`) at image build time (`RV-01`: `138.75s`). As a direct result, all `.pptx` DOM/OpenXML tests, A4 PDF compilation tests, and Japanese `SourceCode` font tests execute offline with **`0` failures**, raising `_pptx_writer.py` from `11.1%` to **`89.5%`**, `_pptx_dom.py` from `58.6%` to **`85.7%`**, and `compiler/pdf.py` from `52.2%` to **`90.5%`**.

### Complete Clean-Room Skipped Test Inventory (`RV-02`: `1,480` Passed, `0` Failed, `5` Clean Skips)

All `5` skipped tests out of `1,485` collected items are intentional clean-room environment skips triggered because repository-only authoring directories (`tools/release_assets/v0.3`, `.agents/rules/drawlib.md`, and `docs_src/jupyter`) are deliberately omitted from the minimal runtime test container image:

| # | Status | Test Case (`module::test_name`) | Omitted Repo Path in Clean-Room Image | Verification Note |
| :-: | :---: | :--- | :--- | :--- |
| 1 | `SKIP` | `test_release_assets::test_all_declared_files_exist_on_disk` | `tools/release_assets/v0.3` | Validates raw uncompressed release-asset staging files present only in full git checkout. |
| 2 | `SKIP` | `test_release_assets::test_deterministic_zip_hashes_match_all_packages` | `tools/release_assets/v0.3` | Re-zips raw staging files to verify deterministic SHA-256 parity with `_release_assets.py`. |
| 3 | `SKIP` | `test_cli_init_agent::test_repo_antigravity_rule_is_synced` | `.agents/rules/drawlib.md` | Checks repo-local `.agents/` rule parity against embedded `drawlib rules` output. |
| 4 | `SKIP` | `test_jupyter_docs_dryrun::test_official_jupyter_docs_dry_run` | `docs_src/jupyter` | Executes end-to-end Jupyter dry-run against the repository's bilingual handbook source tree. |
| 5 | `SKIP` | `test_jupyter_docs_dryrun::test_official_jupyter_docs_build_outputs` | `docs_src/jupyter` | Verifies generated notebook and HTML landing-page artifacts for `docs_src/jupyter`. |
