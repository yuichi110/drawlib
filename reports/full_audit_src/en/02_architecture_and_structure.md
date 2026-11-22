# 2. Architecture & Source Code Structure

Drawlib v0.3.15 implements a **Strict Layered Core + Domain Component Subsystems + Multi-Target Compilation Pipeline behind PEP 562 Public Facades** across **434 Python source files (`91,212` LOC, `317` classes, `2,089` functions, backed by `155` test files)**. Core layers (`L1-L2` through `L4`) and domain visual subsystems (`L5`) maintain **zero core boundary violations** and strictly downward dependencies, while PNI501 v0.2.0 telemetry localizes the remaining `8` static import cycles and `8` peak complexity hotspots (`risk_score = 1.00`) primarily to L6 multi-target builder orchestration (`compiler/html.py`, `image_builder.py`, `exporter_docx.py`, `exporter_jupyter.py`, `parallel.py`), the L5 slide compiler (`_slide/compiler.py`), and L4 primitive shape builders (`_symbol_builders.py`, `_container_builders.py`).

```drawlib align=center code=hide file=ch02_source_tree_inventory.png caption="Figure 2.1 — Physical Source Directory Hierarchy & Reconciled Module Inventory (434 Files, 91,212 LOC)"
from drawlib.canvas import save, setup
from drawlib.icons import phosphor
from drawlib.smartarts import Panel, Table, TreeNode
from drawlib.styles import Colors, Styles

setup(width=168, height=90)

# Left Panel: Hierarchical Source Tree
tree_panel = Panel(
    "Source Tree",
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
    name="ch02_dir",
    location="before",
    padding_width=4.0,
    function=phosphor.folder,
    style=Styles.Primary.patch(icon_color=Colors.Primary),
    args={"width": 2.7},
)
TreeNode.register_drawing_item(
    name="ch02_py",
    location="before",
    padding_width=4.0,
    function=phosphor.file_py,
    style=Styles.Dark.patch(icon_color=Colors.Dark),
    args={"width": 2.7},
)

root = TreeNode(
    "src/drawlib/ (434 files)",
    text_style=Styles.DarkBold.patch(text_size=10.0),
    line_style=Styles.Muted.patch(line_width=1.0),
    line_horizontal_margin=2.5,
    line_horizontal_length=2.5,
    line_vertical_margin=4.4,
    children=[
        TreeNode(
            "_core/ (58 files)",
            text_style=Styles.DarkBold.patch(text_size=10.0),
            children=[
                TreeNode("l1_core (6) & l2_types (8)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
                TreeNode("l3_colors..external (21)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
                TreeNode("l4_canvas/ (22) + root (1)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
            ],
        ).set_drawing_item("ch02_dir"),
        TreeNode("_builder/ (42 files)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("_diagrams/ (56 files)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("_preset_styles+colors (10)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("_smartarts/ (28 files)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("_charts/ (46 files)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("_slide/ + _templates/ (27)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("_cli/ + server + rules (31)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("_graph/ + _anim/ (22)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("_icons/ + _assets (76)", text_style=Styles.Dark.patch(text_size=10.0)).set_drawing_item("ch02_dir"),
        TreeNode("*.py Public Facades (38)", text_style=Styles.DarkBold.patch(text_size=10.0)).set_drawing_item("ch02_py"),
    ],
).set_drawing_item("ch02_dir")
root.draw(xy=(7.5, 72.8))

# Right Panel: Reconciled Module Inventory Table
table_panel = Panel(
    "Module Inventory & Roles",
    "434 Files · 91,212 LOC",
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
    text_style=Styles.Dark.patch(text_size=10.0),
    header_cell_style=Styles.PrimaryFlat,
    header_text_style=Styles.WhiteBold.patch(text_size=10.2),
    border_style=Styles.MutedThin,
)
inv_table.set_style_cell_evenodd(
    even_color=Colors.Light,
    even_text_style=Styles.Dark.patch(text_size=10.0),
    odd_color=Colors.White,
    odd_text_style=Styles.Dark.patch(text_size=10.0),
)
inv_table.set_style_cell_header(
    background_color=Colors.Primary,
    text_style=Styles.WhiteBold.patch(text_size=10.2),
)
inv_table.set_style_cell(
    background_color=Styles.PrimaryNeutral.shape_fill_color or Colors.Light,
    text_style=Styles.DarkBold.patch(text_size=10.0),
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
    ["Package / Subsystem", "Files", "LOC", "Primary Architectural Role"],
    ["_builder/", "42", "16,219", "Manifest, WAL cache, parallel & compilers"],
    ["_core/ (l1..l4)", "58", "13,641", "Settings, types, L3 assets & L4 Canvas"],
    ["_diagrams/", "56", "13,147", "6 diagram engines (Arch, Flow, UML, ER)"],
    ["_preset_styles + _colors", "10", "12,997", "Semantic tokens & Google/Mono palettes"],
    ["_smartarts/", "28", "8,680", "18 SmartArts (Table, Tree, GeoMap, KPI)"],
    ["_charts/", "46", "7,283", "10 charts (BoxChart & HeatmapOverlay)"],
    ["drawlib/*.py facades", "38", "6,062", "PEP 562 lazy public API & sub-facades"],
    ["_slide/ + _templates/", "27", "5,764", "16:9 HTML/PDF/PPTX & 6 templates"],
    ["_cli/ + server + _rules", "31", "3,339", "9 Typer CLI cmds, preview --check & rules"],
    ["_graph/ + _anim/", "22", "3,139", "5 deterministic graph solvers & WebP anim"],
    ["_icons/ + _assets", "76", "941", "34 icon suites & SHA-256 zip manifest"],
    ["Total (src/drawlib/)", "434", "91,212", "100% typed · 0 core boundary violations"],
]
inv_table.draw_flexible(
    xy=(66.5, 73.8),
    column_widths=[27.5, 7.5, 11.0, 48.5],
    row_heights=[5.3] + [5.0] * 11 + [5.4],
    data=inv_data,
    align="top_left",
)

save()
```

---

## 2.1 System Profile & Physical Module Inventory

Drawlib operates simultaneously as a **programmatic Python library** (`drawlib.*`) and a **headless compiler CLI** (`drawlib`), targeting Python `>=3.11` (`3.11–3.14` managed via `uv` / `uv_build` PEP 621). Its rendering and publishing stack pairs **Matplotlib (`>=3.8`), Pillow (`>=13.0.0`), and NumPy (`>=1.26`)** for bottom-left Cartesian `(0, 0)` 2D vector/raster drawing with **Pydantic v2 (`>=2.8`)** (`@validate_call` and immutable `BaseModel` configs), **Typer (`>=0.12.0`) & Rich (`>=13.0.0`)** (9-command CLI), **markdown-it-py (`>=3.0`), Jinja2 (`>=3.1`), Pygments (`>=2.18`), and MarkupSafe (`>=2.1`)** (multi-target Markdown/HTML/Jupyter compilation), **Playwright (`>=1.49.0`)** (headless Chromium A4 PDF and slide rasterization), **python-docx (`>=1.2.0`) & python-pptx (`>=1.0.2`)** (OpenXML Office export), and **stdlib `sqlite3`** (`.drawlib/cache.db` incremental SHA-256 build cache).

| Package / Subsystem | Files | LOC | Architectural Layer | Primary Responsibility |
| :--- | :---: | :---: | :---: | :--- |
| `src/drawlib/_builder/` | 42 | 16,219 | **L6** | `drawlib.toml` manifest, SQLite WAL cache, parallel prerender, HTML/PDF/DOCX/Jupyter/MD/Image compilers |
| `src/drawlib/_core/` (`l1..l4`) | 58 | 13,641 | **L1–L4** | `l1_core` (6), `l2_types` (8), `l3_*` subsystems (21), `l4_canvas` (22), package root (1) |
| `src/drawlib/_diagrams/` | 56 | 13,147 | **L5** | 6 technical diagram engines (`Architecture`, `Flow`, `Sequence`, `Class`, `ER`, `State`) |
| `src/drawlib/_preset_styles` + `_preset_colors` | 10 | 12,997 | **L3** | Semantic style tokens and `Default`, `Google`, and `Monochrome` palettes |
| `src/drawlib/_smartarts/` | 28 | 8,680 | **L5** | 18 SmartArts (`Table`, `TreeNode`, `MindMapNode`, `Roadmap`, `KpiCards`, `GeoMap`, `Calendar`, etc.) |
| `src/drawlib/_charts/` | 46 | 7,283 | **L5** | 10 quantitative charts including `BoxChart` and `HeatmapOverlay` |
| `src/drawlib/*.py` facades (`charts/`, `diagrams/`) | 38 | 6,062 | **L7** | PEP 562 lazy public API facades (`__init__.py`, `tools.py`, domain submodules) |
| `src/drawlib/_slide/` + `_templates/` | 27 | 5,764 | **L5–L6** | 16:9 HTML/PDF/PPTX slide deck compiler and 6 project templates (including Jupyter) |
| `src/drawlib/_cli/` + `_http_server` + `_rules` | 31 | 3,339 | **L6–L7** | 9 Typer CLI modules, local preview server with `--check` link validator, embedded AI rules |
| `src/drawlib/_graph/` + `_anim/` | 22 | 3,139 | **L5** | 5 deterministic graph layout solvers and multi-frame WebP animation engine |
| `src/drawlib/_icons/` + `_assets` | 76 | 941 | **L3 / L5** | 34 icon suites (`75` icon/release-asset modules + `1` `_cached_assets` init) & SHA-256 zip manifest |
| **Total (`src/drawlib/`)** | **434** | **91,212** | **L1–L7** | **`317` classes · `2,089` functions · `155` test files · `100%` typed · `0` core boundary violations** |

Four external integrations are cleanly encapsulated behind dedicated runtime boundaries:
1. **GitHub Releases Asset Distribution (`src/drawlib/_core/l3_external/_package.py` & `src/drawlib/_release_assets.py`)**: Validates requested filenames against `pkg.files` prior to network I/O and lazily downloads `83` font, icon, and GeoJSON map `.zip` packages from `yuichi110/drawlib` with SHA-256 manifest verification and atomic extraction.
2. **Playwright Headless Chromium (`src/drawlib/_builder/_common/browser.py`)**: Coordinates cross-platform `fcntl`/`msvcrt` file locks for browser setup, HTML-to-PDF A4 pagination, and 16:9 slide DOM/raster export.
3. **Google Fonts & Google Colaboratory**: Optional HTML stylesheet links and Colab launch buttons embedded in compiled sites and Jupyter notebooks.
4. **PyPI & TestPyPI Distribution**: PEP 621 wheel/sdist builds via `uv_build` and clean-room container testing via `./dcli docker test`.

---

## 2.2 Multi-Layer Architecture, Dependency Boundaries & Thermal Risk Hotspots

Drawlib organizes its `434` modules into **6 recorded architectural layer groups (`L1-L2`, `L3`, `L4`, `L5`, `L6`, `L7`)**:
- **Zero Core Boundary Violations**: Core rendering layers (`L1-L2 -> L3 -> L4`) and domain visual libraries (`L5`) maintain strictly downward dependencies behind PEP 562 lazy public facades (`L7`), with `40` type-checking-only annotations safely guarded behind `if TYPE_CHECKING:` (zero runtime impact).
- **8 Localized Static Import Cycles (`ARCH-02` Focus)**: All runtime/static circular imports are concentrated in two narrow zones: `6` cycles in L6 builder orchestration (`5` deferred in-function worker imports inside `src/drawlib/_builder/_common/parallel.py` reaching up into higher-level builders, plus `1` deferred `compiler/html.py <-> compiler/jupyter.py` asset helper handoff) and `2` minor sibling helper cycles inside `src/drawlib/_diagrams/{architecture,flow}` (`_edge.py <-> _junction.py`). Extracting `parallel.py` above `_builder/_common` and moving shared favicon/logo helpers to `compiler/base.py` yields a strictly acyclic dependency graph.

```drawlib align=center code=hide file=ch02_layer_dependency_heatmap.png caption="Figure 2.2 — 6-Layer Architecture Dependency Graph with PNI Thermal Risk Overlay (8 Peak Modules at risk_score = 1.00)"
from drawlib.canvas import save, setup
from drawlib.charts.heatmap import HeatmapOverlay
from drawlib.diagrams.class_diagram import ClassDiagram, ClassNode
from drawlib.styles import Colors, Styles

setup(width=168, height=96)

cd = ClassDiagram(
    node_style=Styles.Neutral.patch(text_size=10.0),
    header_style=Styles.PrimaryNeutral.patch(text_color=Colors.Dark, text_size=10.2),
    edge_style=Styles.DarkBold,
    edge_text_style=Styles.Dark.patch(text_size=10.0),
    title="6-Layer Architecture Dependency Graph & PNI Thermal Risk Overlay",
    title_style=Styles.DarkBold.patch(text_size=12.8),
)

# Row 1: L7 Public Facades & CLI, L6 Compilers (Hotspot), L6 Exporters & Parallel (Hotspot)
l7_facades = cd.add(
    ClassNode(
        "L7: Public Facades & CLI",
        width=47.0,
        header_style=Styles.PrimaryFlat.patch(text_color=Colors.White, text_size=10.2),
    )
    .add_attribute("facades", "drawlib/*.py (38 files)")
    .add_attribute("_cli", "9 Typer cmds, tools.py"),
    xy=(29.5, 78.0),
)
l6_compilers = cd.add(
    ClassNode(
        "L6: HTML & Image Builders",
        width=47.0,
        header_style=Styles.SecondaryNeutral.patch(text_color=Colors.Dark, text_size=10.2),
    )
    .add_attribute("compiler/html.py", "1,989 LOC · risk=1.00")
    .add_attribute("image_builder.py", "1,304 LOC · risk=1.00"),
    xy=(84.0, 78.0),
)
l6_exporters = cd.add(
    ClassNode(
        "L6: Exporters & Parallel",
        width=47.0,
        header_style=Styles.SecondaryNeutral.patch(text_color=Colors.Dark, text_size=10.2),
    )
    .add_attribute("docx & jupyter", "988/908 LOC · risk=1.00")
    .add_attribute("parallel.py", "851 LOC · risk=1.00 (5 cyc)"),
    xy=(138.5, 78.0),
)

# Row 2: L5 Visual Domains, L5 Graph/Anim & L6 Support, L5 Slide Compiler (Hotspot)
l5_domains = cd.add(
    ClassNode("L5: Visual Domains", width=47.0)
    .add_attribute("engines", "_diagrams (6), _charts (10)")
    .add_attribute("catalogs", "_smartarts (18), _icons (34)"),
    xy=(29.5, 51.5),
)
l5_support = cd.add(
    ClassNode("L5/L6: Graph, Anim & Server", width=47.0)
    .add_attribute("solvers", "_graph (5), _anim (WebP)")
    .add_attribute("delivery", "_templates (6), _http_server"),
    xy=(84.0, 51.5),
)
l5_slide = cd.add(
    ClassNode(
        "L5: 16:9 Slide Compiler",
        width=47.0,
        header_style=Styles.SecondaryNeutral.patch(text_color=Colors.Dark, text_size=10.2),
    )
    .add_attribute("_slide/compiler.py", "957 LOC · risk=1.00")
    .add_attribute("outputs", "HTML/PDF/.pptx (Chromium)"),
    xy=(138.5, 51.5),
)

# Row 3: L4 Canvas & Shape Builders (Hotspot), L3 Core Subsystems, L1-L2 Foundation
l4_canvas = cd.add(
    ClassNode("L4: Canvas & Shape Builders", width=47.0)
    .add_attribute("_symbol_builders", "1,299 LOC · risk=1.00")
    .add_attribute("_container_builders", "982 LOC · risk=1.00"),
    xy=(29.5, 25.0),
)
l3_core = cd.add(
    ClassNode("L3: Core Subsystems & Assets", width=47.0)
    .add_attribute("subsystems", "colors, fonts, Dimage, math")
    .add_attribute("_release_assets", "83 SHA-256 asset zips"),
    xy=(84.0, 25.0),
)
l1_l2 = cd.add(
    ClassNode("L1–L2: Foundation & Types", width=47.0)
    .add_attribute("l1_core", "settings, logging, paths")
    .add_attribute("l2_types", "Pydantic v2 strict models"),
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
    text_style=Styles.Dark.patch(text_size=10.0),
    length=80.0,
    thickness=2.2,
    num_ticks=5,
    value_format="{:.2f}",
    label="PNI Module Hotspot Risk Score (8 Peak Modules at 1.00: L6 Builders, L5 Slide & L4 Shapes)",
)

save()
```

### Architectural Layer Contract (`L7 -> L1-L2`)

| Layer | Architectural Group | Physical Paths | Allowed Dependencies |
| :---: | :--- | :--- | :--- |
| **L7** | **Public Facades & CLI Delivery** | `src/drawlib/__init__.py`, `__main__.py`, `tools.py`, `charts/`, `diagrams/`, `_cli` | `L1–L6`, `typer`, `rich` |
| **L6** | **Multi-Target Document Builder & Asset Pipeline** | `src/drawlib/_builder`, `_templates`, `_http_server`, `_rules` | `L1–L5`, `markdown-it-py`, `jinja2`, `playwright`, `python-docx` |
| **L5** | **Domain Visual Components** | `src/drawlib/_icons`, `_smartarts`, `_charts`, `_diagrams`, `_graph`, `_anim`, `_slide` | `L1–L4`, `python-pptx` |
| **L4** | **Canvas Rendering Engine** | `src/drawlib/_core/l4_canvas` | `L1–L3`, `matplotlib` |
| **L3** | **Core Subsystems & Asset Engine** | `src/drawlib/_core/l3_*`, `_preset_colors`, `_preset_styles`, `_release_assets.py` | `L1–L2`, `pillow>=13.0.0`, `numpy` |
| **L1–L2** | **Core Foundation & Types** | `src/drawlib/_core/l1_core`, `_core/l2_types` | Python `stdlib` & `pydantic` only |

### Pre-Sorted Module Risk Hotspots (`risk_score = 1.00`)

| Rank | Module Path | Layer | LOC | Risk Score | Findings | Triggered Rules |
| :---: | :--- | :---: | :---: | :---: | :--- | :--- |
| **1** | `src/drawlib/_builder/doc_builder/compiler/html.py` | L6 | 1,989 | `1.00` | 18 medium | `common/architecture`, `common/maintainability` |
| **2** | `src/drawlib/_builder/image_builder.py` | L6 | 1,304 | `1.00` | 15 medium | `common/maintainability` |
| **3** | `src/drawlib/_core/l4_canvas/_shapes/_symbol_builders.py` | L4 | 1,299 | `1.00` | 9 medium | `common/maintainability` |
| **4** | `src/drawlib/_builder/doc_builder/exporter_docx.py` | L6 | 988 | `1.00` | 7 medium | `common/maintainability` |
| **5** | `src/drawlib/_core/l4_canvas/_shapes/_container_builders.py` | L4 | 982 | `1.00` | 9 medium | `common/maintainability` |
| **6** | `src/drawlib/_slide/compiler.py` | L5 | 957 | `1.00` | 11 medium | `common/maintainability` |
| **7** | `src/drawlib/_builder/doc_builder/exporter_jupyter.py` | L6 | 908 | `1.00` | 7 medium | `common/maintainability` |
| **8** | `src/drawlib/_builder/_common/parallel.py` | L6 | 851 | `1.00` | 8 medium, 1 low | `common/architecture`, `common/maintainability`, `common/runtime_verification` |

---

## 2.3 Runtime Execution Flows, State & Concurrency Model

```drawlib align=center code=hide file=ch02_execution_flows_roadmap.png caption="Figure 2.3 — Recorded Runtime Execution Pipelines & Stateful/Persistent Storage Architecture (v0.3.15)"
from drawlib.canvas import save, setup
from drawlib.icons import phosphor
from drawlib.smartarts import CardList, Panel, Roadmap
from drawlib.styles import Styles

setup(width=168, height=86)

# Left Panel: 3 Runtime Execution Flows Roadmap
flows_panel = Panel(
    "Runtime Execution Flows",
    "3 Verified v0.3.15 Lifecycles",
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
    text_style=Styles.DarkBold.patch(text_size=10.5),
    description_style=Styles.Dark.patch(text_size=9.8),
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
    "1. Standalone Python Drawing Lifecycle",
    "PEP 562 lazy -> setup() Cartesian (0,0) -> Pydantic;\nSHA-256 _release_assets.py -> save() PNG/WebP & clear()",
    badge_text="F1",
    icon=phosphor.code,
    badge_style=Styles.PrimaryFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=10.0),
)
rm.add(
    "2. Multi-Target Doc / Slide / Jupyter Build Pipeline",
    "build.py -> drawlib.toml -> parallel.py + SQLite WAL;\nHTML/PDF/DOCX/PPTX/.ipynb (Chromium & Dry-Run)",
    badge_text="F2",
    icon=phosphor.book_open,
)
rm.add(
    "3. AI Multimodal Review & Local Preview Loop",
    "drawlib show -g overlays 10/5u grid + [Geometry Warning];\ndrawlib serve --check validates internal relative links & assets",
    badge_text="F3",
    icon=phosphor.eye,
)
rm.draw(f_xy, width=f_w, height=f_h)

# Right Panel: State, Storage & Concurrency Architecture
state_panel = Panel(
    "State & Storage",
    "WAL · Locks",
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
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Dark.patch(text_size=10.0),
    badge_shape="rounded_rect",
    badge_style=Styles.PrimaryNeutral,
    badge_text_style=Styles.PrimaryBold.patch(text_size=10.0),
    direction="vertical",
    spacing=2.0,
)
state_cards.add(
    "Active Canvas Singleton",
    "l4_canvas/_canvas.py; reset on\nsetup()/clear() + Styles proxy",
    badge_text="M1",
)
state_cards.add(
    "SQLite WAL Cache",
    ".drawlib/cache.db; SHA-256\nPNG/WebP blobs & eviction",
    badge_text="D1",
)
state_cards.add(
    "Atomic Asset Cache",
    "_cached_assets/ (83 zips);\ntemp + os.replace() + locks",
    badge_text="D2",
)
state_cards.add(
    "Parallel & Browser Locks",
    "ProcessPoolExecutor fallback;\nfcntl/msvcrt Chromium locks",
    badge_text="C1",
)
state_cards.draw(s_xy, width=s_w, height=s_h)

save()
```

- **Execution Entrypoints**: Programmatic callers enter through `src/drawlib/__init__.py`, `src/drawlib/canvas.py`, and `src/drawlib/tools.py`, while CLI automation enters through `src/drawlib/__main__.py:main` -> `src/drawlib/_cli/_drawlib.py:app` and `src/drawlib/_cli/commands/build.py:build_app` across 9 Typer command groups (`init`, `build`, `show`, `serve`, `cache`, `css`, `styles`, `colors`, `rules`).
- **State, Storage & Persistence**:
  1. **Active Canvas & Theme Proxies**: In-process active canvas singleton managed via `setup()`/`save()`/`clear()` in `src/drawlib/_core/l4_canvas/_canvas.py`, paired with active `Styles`/`Colors` proxies in `src/drawlib/_core/l3_styles`.
  2. **Content-Addressed SQLite WAL Cache**: `.drawlib/cache.db` (`BuildImageCache` and `CliImageCache` in `src/drawlib/_builder/_common/cache.py`) stores SHA-256-keyed rendered PNG/WebP blobs with bounded eviction.
  3. **Atomic Local Asset Cache**: `src/drawlib/_cached_assets/{fonts,fonticons,icons,maps,rules}` populates assets atomically using temporary files plus `os.replace()` and OS-level file locks.
  4. **Headless Chromium Coordination**: Playwright Chromium binary management uses cross-platform `fcntl`/`msvcrt` OS locks in `src/drawlib/_builder/_common/browser.py`.
- **Error & Concurrency Model**: Public drawing and builder APIs validate inputs eagerly via Pydantic (`@validate_call` and immutable `BaseModel` configs) and raise explicit `ValueError`/`FileNotFoundError`/`RuntimeError` exceptions (including explicit `ValueError` guards for unsupported targets on `jupyter` projects). Multi-block document compilation parallelizes across isolated worker processes (`ProcessPoolExecutor` in `src/drawlib/_builder/_common/parallel.py`) with deterministic single-process fallback, SQLite WAL concurrency, and atomic temp-file + OS lock guards preventing multi-worker corruption.
