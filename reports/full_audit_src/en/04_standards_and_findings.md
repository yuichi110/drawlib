# 4. Audit Pipeline (DAG), Standards & Findings

This chapter establishes full audit transparency and reproducibility for **Drawlib v0.3.15** (`wf-0c8d30b2`, **86/100 · Grade A**) before the technical deep dives: it documents the **executed 8-stage workflow DAG** (`0` skipped stages across `18` actions / `12` logical stages), **inspection scope & deterministic tools**, **7-axis deterministic baseline anchoring (`±10 pt`)**, **8 audit step scores** (`88` to `96`), the **17-rule compliance matrix** (`0 FAIL · 4 WARN · 12 PASS · 1 N/A`), the **462-finding breakdown with AI triage log and 5 active `.pni/pni.toml` waivers**, and the **machine-readable evidence artifact registry**.

```drawlib align=center code=hide file=ch04_executed_audit_dag.png caption="Executed full_audit Pipeline DAG (wf-0c8d30b2: 18 Actions / 12 Logical Stages, 0 Skipped) and Inspection Scope"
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
    "Executed full_audit Pipeline DAG (wf-0c8d30b2 · 0 Skipped Stages)",
    style=Styles.DarkBold.patch(halign="left", text_size=12.0),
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
    ("confirm_plan", "ASK · DONE", "confirm_plan", "Plan & en,ja\nPDF+HTML (act-01)", Styles.Neutral, False),
    ("repo_and_deps", "HYBRID · 96", "repo_and_deps", "434 src · 155 test\n13 deps (act-02,03)", Styles.PrimaryNeutral, False),
    ("ast_and_quality", "HYBRID · 88", "ast_and_quality", "91.2k LOC · 0 sinks\nTree-sitter (04,05)", Styles.PrimaryNeutral, False),
    ("runtime_verification", "HYBRID · 96", "runtime_verify", "Docker offline\n1,480 pass · 86.8%", Styles.PrimaryNeutral, False),
    ("security_audit", "HYBRID · 94", "security_audit", "Trivy 0.69.3 fs+img\n0 CRIT/HI · 0 sec", Styles.PrimaryNeutral, False),
    ("arch_and_domains", "AI · DONE", "arch & domains", "6 Layers · 3 Flows\nLib/CLI/Sup/Test", Styles.SecondaryNeutral, False),
    ("output_score", "AI · FOCAL", "output_score", "86/100 (Grade A)\n17 rules · 462 items", Styles.PrimaryFlat, True),
    ("create_report", "AI · ACTIVE", "create_report", "Bilingual EN/JA\nDrawlib PDF+HTML", Styles.SecondaryNeutral, False),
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
    "Parallel Verification",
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
        title_style = Styles.WhiteBold.patch(text_size=10.0)
        detail_style = Styles.White.patch(text_size=9.5)
    else:
        badge_style = Styles.PrimaryBold.patch(text_size=9.5) if "HYBRID" in badge else Styles.MutedBold.patch(text_size=9.5)
        title_style = Styles.DarkBold.patch(text_size=10.0)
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
    "Inspection Scope, Exclusions & Executed Deterministic Tools (Git: main@28aff03e · Python >=3.11 · pydantic / typer / pytest)",
    style=Styles.DarkBold.patch(halign="left", text_size=9.8),
)
text(
    (8.0, 11.4),
    "Targets: src/drawlib (434), tests/drawlib (155), README.md",
    style=Styles.Dark.patch(halign="left", text_size=9.5),
)
text(
    (8.0, 6.4),
    "Exclude: **/*_generated.py, docs/**, docs_src/**, reports/**, output_tests/**",
    style=Styles.Muted.patch(halign="left", text_size=9.5),
)
text(
    (108.0, 11.4),
    "Tools: project_inspect (Python) · tree-sitter AST (+111 DSL files)",
    style=Styles.Dark.patch(halign="left", text_size=9.5),
)
text(
    (108.0, 6.4),
    "Runtime/Sec: Docker --network=none (Py 3.12) · Trivy 0.69.3 (fs + image)",
    style=Styles.Muted.patch(halign="left", text_size=9.5),
)

save()
```

---

## 4.1 Executed Audit Pipeline (DAG), Inspection Scope & Tools

The PNI501 v0.2.0 `full_audit` workflow (`wf-0c8d30b2`) executed **all 18 actions across 12 logical stages with `0` skipped stages**. Every deterministic probe—static repository inspection, Tree-sitter AST & companion DSL parsing, hermetic `--network=none` Docker test execution, and Trivy 0.69.3 filesystem + resolved image scanning—completed cleanly before AI synthesis and anchored scoring.

| Stage # | Logical Stage (`DAG Node`) | Mode & Status | Actions Mapped | Rules | Verified Stage Output |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `confirm_plan` | **`ASK` · `DONE`** | `act-01` | `0` | Approved single-language Python library & CLI plan, 5 existing `.pni/pni.toml` waivers, and bilingual (`en,ja`) PDF + HTML deliverables. |
| **2** | `repo_and_deps` | **`HYBRID` · `DONE`** | `act-02, act-03` | `5` | `434` source modules / `155` test files, `13` SemVer `>=` runtime deps, OpenSSF governance (`LICENSE`, `SECURITY.md`, Dependabot), step score **`96/100 (S)`**. |
| **3** | `ast_and_quality` | **`HYBRID` · `DONE`** | `act-04, act-05` | `8` | Tree-sitter AST across `91,212` LOC (`2,089` funcs) + `111` companion DSL files; `100.0%` typing, `0` boundary violations, `0` unwaived sinks, step score **`88/100 (A)`**. |
| **4** | `runtime_verification` | **`HYBRID` · `DONE`** | `act-06, act-07` | `2` | Air-gapped Docker `--network=none` (Python 3.12): build `138.75s` PASS, `1,480/1,485` tests PASS (`0` fail, `5` env skips), `86.8%` line / `75.8%` branch cov, smoke `1.79s`, step score **`96/100 (S)`**. |
| **5** | `security_audit` | **`HYBRID` · `DONE`** | `act-08, act-09` | `2` | Trivy `0.69.3` (`fs` + resolved `.pni/dockerfiles/Dockerfile` image): `0` CRIT/HIGH CVEs, `0` Drawlib CVEs, `0` misconfigs, `0` secrets, step score **`94/100 (S)`**. |
| **6** | `arch_and_domains` | **`AI` · `DONE`** | `act-10..act-16` | `10` | Grounded architecture (`6` layers, `3` runtime flows) + domain audits: Library Hygiene (`94`), CLI Guidelines (`93`), Supply Chain (`95`), and Test Health (`95`). |
| **7** | `output_score` | **`AI` · `FOCAL`** | `act-17` | `0` | Anchored 7-axis scoring & SARIF synthesis: Overall **`86/100 (Grade A)`**, `17` rules (`0 FAIL`, `4 WARN`, `12 PASS`, `1 N/A`), `462` findings, `10` AI reclassifications. |
| **8** | `create_report` | **`AI` · `ACTIVE`** | `act-18` | `0` | Bilingual (`en`, `ja`) Drawlib A4 PDF + HTML report synthesis with multimodal grid verification. |

### Inspection Scope, Exclusions & Executed Tools

- **Target Paths**: Root `.` · Source `['src/drawlib']` · Tests `['tests/drawlib']` · Docs `['README.md']`
- **Excluded Paths**: `['**/*_generated.py', 'docs/**', 'docs_src/**', 'reports/**', 'output_tests/**']`
- **Language, Frameworks & Provenance**: Primary language `python` (`>=3.11`) · Frameworks `['pydantic', 'typer', 'pytest']` · Git revision `main@28aff03e`
- **Deterministic Tools Executed**:
  1. `project_inspect (python)` — PEP 621 metadata, dependency hygiene, CI workflow permissions, governance files, and Git provenance.
  2. `tree-sitter AST (python + 111 companion DSL files)` — Function typing, docstrings, SIG complexity, import graphs, and companion DSL SAST (`dockerfile=3`, `css=19`, `yaml=9`, `json=77`, `toml=1`, `xml=2`).
  3. `container runtime harness (docker: .pni/dockerfiles/Dockerfile, Python 3.12, --network=none)` — Hermetic build, `pytest` + `pytest-cov`, and CLI/library smoke probe (`USER pni`, `UID 10001`).
  4. `Trivy 0.69.3 (docker: fs + resolved image)` — SCA vulnerability scan, Dockerfile IaC audit, and secret detection.

---

## 4.2 Deterministic Baseline Anchoring (`±10 pt`) & Executed Audit Step Scores

PNI501 v0.2.0 constrains every qualitative AI score adjustment to **`±10` points** from the deterministic analyzer baseline so subjective commentary can never override hard telemetry. Overall health moves **`+4`** points from the deterministic baseline **`82`** to **`86/100 (Grade A)`**, while **7 of 8 executed audit steps achieve Grade S (`>= 90`)**.

```drawlib align=center code=hide file=ch04_baseline_and_step_scores.png caption="7-Axis Deterministic Baseline vs. Final Score (±10 pt Anchor) and Executed Audit Step Scores (Weakest -> Strongest)"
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
    "7-Axis Baseline vs. Final (±10 pt Anchor)",
    style=Styles.DarkBold.patch(text_size=11.5),
)

axis_table = Table(
    cell_style=Styles.White,
    text_style=Styles.Dark.patch(text_size=10.2),
    header_cell_style=Styles.PrimaryFlat,
    header_text_style=Styles.WhiteBold.patch(text_size=10.5),
    border_style=Styles.MutedThin,
    has_header=True,
)

axis_table.set_style_cell_evenodd(
    even_color=Colors.Light,
    even_text_style=Styles.Dark.patch(text_size=10.2),
    odd_color=Colors.White,
    odd_text_style=Styles.Dark.patch(text_size=10.2),
)

# Highlight positive vs negative AI deltas in column 2
axis_table.set_style_cell(
    background_color=Colors.SuccessNeutral,
    text_style=Styles.SuccessBold.patch(text_size=10.2),
    rows=[1, 2, 3, 6],
    columns=[2],
)
axis_table.set_style_cell(
    background_color=Colors.WarningNeutral,
    text_style=Styles.DarkBold.patch(text_size=10.2),
    rows=[4, 5, 7],
    columns=[2],
)

# Highlight Overall summary row (row 8)
axis_table.set_style_cell(
    background_color=Colors.PrimaryNeutral,
    text_style=Styles.PrimaryBold.patch(text_size=10.5),
    rows=[8],
    columns=[0, 1, 2, 3],
)

# Re-apply header row style AFTER set_style_cell_evenodd
axis_table.set_style_cell_header(
    background_color=Colors.Primary,
    text_style=Styles.WhiteBold.patch(text_size=10.5),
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
    ["Health Axis", "Base", "AI Δ", "Final"],
    ["Architecture", "70", "+10", "80"],
    ["Code Quality", "40", "+10", "50"],
    ["Typing", "80", "+10", "90"],
    ["Testing", "100", "-4", "96"],
    ["Dependencies", "100", "-4", "96"],
    ["Security", "85", "+9", "94"],
    ["Documentation", "100", "-2", "98"],
    ["Overall", "82", "+4", "86 (A)"],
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
    "Every axis adjustment is strictly bounded within ±10 pts of baseline.",
    style=Styles.Muted.patch(text_size=9.5),
)

# 2. Right Zone: 8 Executed Audit Step Scores (Weakest at Top -> Strongest at Bottom)
right_panel = Panel(
    "Audit Step Scores",
    "Weakest -> Strongest",
    style=Styles.White.patch(shape_line_color=Colors.Gray3, shape_line_width=1.0),
    header_style=Styles.PrimaryFlat,
    text_style=Styles.WhiteBold.patch(text_size=10.8),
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
        "python_ast",
        "cli_guidelines",
        "security_vuln",
        "library_hygiene",
        "supply_chain",
        "python_test",
        "repo_structure",
        "container_runtime",
    ],
    width=54.5,
    height=69.5,
    orientation="horizontal",
    bar_mode="group",
    bar_width_ratio=0.62,
    bar_r=0.8,
    axis_text_style=Styles.Dark.patch(text_size=10.0),
    grid_style=Styles.MutedThin,
    value_text_style=Styles.DarkBold.patch(text_size=10.0),
    value_format="{:.0f}",
)
step_chart.add_series(
    "Step Score",
    [88.0, 93.0, 94.0, 94.0, 95.0, 95.0, 96.0, 96.0],
    style=Styles.PrimaryFlat,
)
step_chart.configure_x_axis(min_value=0.0, max_value=112.0, tick_step=25.0)
step_chart.draw(xy=(117.0, 9.2), align="bottom_left")

save()
```

### 7-Axis Deterministic Baseline vs. Final Score (`±10 pt` Anchoring Table)

| Health Axis | Deterministic Baseline | AI Δ (`±10 pt`) | Final Score | Anchored Engineering Rationale |
| :--- | :---: | :---: | :---: | :--- |
| **Architecture** | `70` | **`+10`** | **`80`** | `0` boundary violations across `434` modules behind PEP 562 facades; held at `80` by `8` static import cycles (`5` deferred in `parallel.py`, `1` `html<->jupyter`, `2` `_diagrams` `_edge<->_junction`). |
| **Code Quality** | `40` | **`+10`** | **`50`** | Strict SIG thresholds flagged `442` functions (`>50` LOC or `>15` cognitive complexity) + `34` non-CLI `print()`; uplifted `+10` for `99.3%` docstrings, `99.3%` import hygiene, `0` bug-risk idioms, Ruff+Ty clean CI, and `353` waived keyword-only APIs. |
| **Typing** | `80` | **`+10`** | **`90`** | `100.0%` function typing (`2,089/2,089`), `0` unscoped ignores, `py.typed`, Ty + Pydantic v2; held at `90` by `200` `Any`/unparameterized `dict` usages and `162` untyped constant attributes. |
| **Testing** | `100` | **`-4`** | **`96`** | Hermetic `--network=none` Docker pytest passed `1,480/1,485` (`0` fail, `5` env skips), `100.0%` AST module cov, `86.8%` line / `75.8%` branch cov, and `>=97%` pixel regression hooks; `-4` for branch gaps in `parallel.py` (`50.6%`), `commands/cache.py` (`30.0%`), and `__main__.py` (`0.0%`). |
| **Dependencies** | `100` | **`-4`** | **`96`** | PEP 621 + `uv_build`, `13` SemVer `>=` runtime deps (`0` unpinned, `0` Drawlib CVEs), Dependabot active, `python/lockfile_committed` waived; `-4` for floating `@v7` Actions tags and `109`-LOC `docs_src/site/build_html.sh`. |
| **Security** | `85` | **`+9`** | **`94`** | Trivy `0.69.3` fs+img confirmed `0` CRIT/HIGH CVEs, `0` Drawlib CVEs, `0` misconfigs (`DS-0026` waived x3), `0` secrets, `0` unwaived sinks (`CWE-94` waived x8), SHA-256 + zip-slip checks, and `SECURITY.md`; held at `94` solely by `6` base-image `pip@25.0.1` CVEs. |
| **Documentation** | `100` | **`-2`** | **`98`** | `99.3%` docstrings (`0` empty), `6` bilingual Diataxis portals, embedded `_rules/`, and CI-enforced `100%` EN/JA API & CLI completeness; `-2` for `12` undocumented `@property` setters in SmartArts. |
| **Overall** | **`82`** | **`+4`** | **`86 (A)`** | Production-grade testing, security, dependencies, typing, and documentation offset by builder/orchestrator SIG complexity (`code_quality=50`). |

### Executed Audit Step Scores (`Weakest -> Strongest`)

| Rank | Audit Step ID (`action_id`) | Score & Grade | Pass / Warn / Fail | Evaluated Rules | Key Diagnostic Summary |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **1** | `python_ast_audit` (`act-05`) | **88/100 (A)** | `4 / 3 / 0` | `common/architecture`, `common/maintainability`, `common/security`, `common/security_vulnerability`, `python/code_quality`, `python/typing`, `python/modern_stack`, `python/frameworks/fastapi` | `434` modules (`91,212` LOC, `2,089` funcs): `100.0%` typing, `99.3%` docstrings, `99.3%` import hygiene, `0` boundary violations, `0` unwaived sinks; `8` static cycles (`5` deferred in `parallel.py`), `442` SIG complexity functions, `1,251` `os.path` PTH hints. |
| **2** | `cli_guidelines_audit` (`act-14`) | **93/100 (S)** | `2 / 0 / 0` | `common/cli_guidelines`, `common/documentation` | Typer + Rich CLI (`9` subcommand groups), `-h/--help`, `-v/--version`, mutually exclusive verbosity flags, `no_args_is_help=True`, `1.79s` smoke, `100%` EN/JA CLI reference; minor polish for `--json` list output and scoping `_ensure_overview_rules_cached()`. |
| **3** | `security_vulnerability_audit` (`act-09`) | **94/100 (S)** | `1 / 1 / 0` | `common/security_vulnerability`, `common/supply_chain` | Trivy `0.69.3` fs+img: `0` CRIT/HIGH CVEs, `0` Drawlib dependency CVEs, `0` misconfigs (`DS-0026` waived x3), `0` secrets, `0` unwaived SAST sinks (`CWE-94` waived x8); `5` MED + `1` LOW CVEs solely in base-image `pip@25.0.1`. |
| **4** | `library_hygiene_audit` (`act-13`) | **94/100 (S)** | `2 / 1 / 0` | `common/library_guidelines`, `common/documentation`, `common/maintainability` | PEP 562 lazy `__getattr__`, explicit `__all__` across `36` public modules, `py.typed`, SemVer `>=` bounds, zero import-time network I/O; minor deduction for `34` direct `print()` calls in programmatic `_builder/` paths. |
| **5** | `supply_chain_audit` (`act-15`) | **95/100 (S)** | `3 / 0 / 0` | `common/supply_chain`, `common/security`, `common/git_workflow` | `LICENSE`, `SECURITY.md`, `.github/dependabot.yml` (`uv` + `github-actions`), `5` least-privilege CI workflows, `0` secrets, SHA-256 + zip-slip asset checks; minor polish to pin `@v7` Actions to immutable commit SHAs. |
| **6** | `python_test_audit` (`act-16`) | **95/100 (S)** | `1 / 0 / 0` | `python/testing` | `155` test files, `1,485` tests, `100.0%` AST module cov, `86.8%` line / `75.8%` branch cov, autouse canvas reset, `>=97%` pixel-match hook, and Jupyter dry-run tests; branch gaps in `parallel.py`, `commands/cache.py`, and `__main__.py`. |
| **7** | `repo_structure_audit` (`act-03`) | **96/100 (S)** | `5 / 0 / 0` | `common/supply_chain`, `common/documentation`, `common/git_workflow`, `common/security`, `python/dependencies` | Complete OpenSSF governance, PEP 621 / `uv_build`, `13` SemVer `>=` deps (`0` unpinned), `6` bilingual Diataxis portals, clean trunk Conventional Commits; only minor item is `docs_src/site/build_html.sh` (`109` LOC). |
| **8** | `container_runtime_audit` (`act-07`) | **96/100 (S)** | `2 / 0 / 0` | `common/runtime_verification`, `common/production_readiness` | Hermetic `--network=none` Python 3.12 container: build PASS (`138.75s`), `1,480/1,485` pytest PASS (`0` fail, `5` clean env skips, `722.24s`), `86.8%` line / `75.8%` branch cov, non-root `USER pni` (`UID 10001`), smoke PASS (`1.79s`). |

---

## 4.3 Complete 17-Rule Compliance Matrix (`0 FAIL · 4 WARN · 12 PASS · 1 N/A`)

Across all **17 evaluated rules**, Drawlib v0.3.15 achieves **0 `FAIL`**, **4 `WARN`**, **12 `PASS`**, and **1 `NOT_APPLICABLE`** (`12/16` applicable rules strictly passing = `75.0%`, `100.0%` zero-failure pass-or-warn rate).

```drawlib align=center code=hide file=ch04_compliance_and_findings.png caption="17-Rule Compliance Matrix (0 FAIL · 4 WARN · 12 PASS · 1 N/A), Severity Distribution (462 Findings) & AI Triage / Waiver Summary"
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
    "17-Rule Compliance Matrix (0 FAIL · 4 WARN · 12 PASS · 1 N/A)",
    style=Styles.DarkBold.patch(text_size=11.5),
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
    ["Status", "Evaluated Rule ID", "Key Diagnostic Gate"],
    ["WARN", "common/architecture", "0 boundary viol · 8 static cycles"],
    ["WARN", "common/maintainability", "442 SIG funcs · 34 non-CLI print()"],
    ["WARN", "common/security_vulnerability", "0 CRIT/HI · 6 base-img pip CVEs"],
    ["WARN", "python/modern_stack", "Py>=3.11 · 1,251 os.path PTH hints"],
    ["PASS", "common/cli_guidelines", "9 cmd groups · -h/-v · 1.79s smoke"],
    ["PASS", "common/documentation", "99.3% docs · 6 bilingual portals"],
    ["PASS", "common/git_workflow", "Clean trunk · v0.3.15 · 0 secrets"],
    ["PASS", "common/library_guidelines", "PEP 562 · 36 __all__ · py.typed"],
    ["PASS", "common/production_readiness", "UID 10001 · offline · 0 regressions"],
    ["PASS", "common/runtime_verification", "1,480/1,485 pass · 86.8% line cov"],
    ["PASS", "common/security", "SECURITY.md · SHA-256 · 0 sinks"],
    ["PASS", "common/supply_chain", "Dependabot · 5 least-priv CI · 0 CVE"],
    ["PASS", "python/code_quality", "99.3% docs/imports · Ruff+Ty clean"],
    ["PASS", "python/dependencies", "PEP 621 · 13 >= deps · uv_build"],
    ["PASS", "python/testing", "155 files · 100% AST · >=97% pixel"],
    ["PASS", "python/typing", "100.0% typed (2,089) · 0 ignores"],
    ["N/A", "python/frameworks/fastapi", "FastAPI not used (typer/pydantic)"],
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
    "Findings by Severity (462 Total)",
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
sev_chart.add_series("Findings", [0.0, 0.0, 446.0, 14.0, 2.0], style=Styles.PrimaryFlat)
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
    "MED: 442 SIG + 4 arch/maint",
    style=Styles.PrimaryBold.patch(text_size=9.5),
)

# 3. Right Zone Bottom: Triage & Waiver Summary KpiCards
summary_kpis = KpiCards(
    style=Styles.Neutral,
    metric_style=Styles.DarkBold.patch(text_size=13.5),
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Dark.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.22,
    spacing=2.8,
)
summary_kpis.add(
    "10",
    "AI Reclassified det-*",
    "5 parallel cycles + 5 pip CVEs",
    style=Styles.PrimaryNeutral,
    metric_style=Styles.PrimaryBold.patch(text_size=13.5),
    accent_style=Styles.PrimaryFlat,
)
summary_kpis.add(
    "5",
    "Active Waivers (454 sites)",
    "CWE-94(8) · DS-0026(3) · AST(443)",
    style=Styles.Neutral,
    metric_style=Styles.DarkBold.patch(text_size=13.5),
    accent_style=Styles.SecondaryFlat,
)
summary_kpis.draw(xy=(115.0, 5.1), width=65.0, height=31.2, columns=1, align="bottom_left")

save()
```

| # | Status | Rule ID | Source Audit | Concise Assessment | Quantitative & Diagnostic Evidence |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **1** | **`WARN`** | `common/architecture` | `python_ast_audit` | Zero cross-layer boundary violations; 8 static cycles remain in builder/diagram helpers. | `0` boundary violations across `L1 -> L4 -> Domains -> PEP 562 Facades`; `40` `TYPE_CHECKING` cycles (zero runtime impact); `8` static cycles (`5` deferred in-function worker imports in `parallel.py`, `1` `html<->jupyter`, `2` `_diagrams` `_edge<->_junction`). |
| **2** | **`WARN`** | `common/maintainability` | `python_ast_audit` | Cohesive facades & `0` mutable globals; localized SIG complexity hotspots in builders. | `442` functions exceed SIG `<=50` LOC or `<=15` cognitive complexity (`render_chapter=178`, `parse_block_info=157`, `_compile_jupyter_locales=156`, `_execute_block_render_job=68`, `format_project_manifest_toml=48`); `353` keyword-only APIs waived; `34` non-CLI `print()` calls. |
| **3** | **`WARN`** | `common/security_vulnerability` | `security_vulnerability_audit` | Zero CRIT/HIGH CVEs and zero Drawlib CVEs; 6 base-image system `pip` CVEs remain. | Trivy `0.69.3` fs+img: `0` CRIT/HIGH, `0` Drawlib runtime/dev CVEs, `0` misconfigs (`DS-0026` waived x3), `0` secrets, `0` unwaived sinks (`CWE-94` waived x8), `111` companion DSL files clean; `5` MED + `1` LOW exclusively in base-image `pip@25.0.1` (fixed in `26.2.0`). |
| **4** | **`WARN`** | `python/modern_stack` | `python_ast_audit` | Modern Python 3.11+ stack (`Pydantic v2`, `Typer`, `uv`, `Ruff`, `Ty`) with legacy `os.path` hints. | `requires-python >=3.11`, PEP 562 lazy facades, `0` undeclared deps; `1,251` `os.path` PTH modernization hints, `34` non-CLI `print()` calls, and `15` scattered `os.environ` reads remain. |
| **5** | **`PASS`** | `common/cli_guidelines` | `cli_guidelines_audit` | Strong `clig.dev` ergonomics across 9 subcommand groups and fast startup. | `-h/--help`, eager `-v/--version`, mutually exclusive `--quiet/--verbose/--debug/--developer`, `no_args_is_help=True`, `9` subcommand groups, and `1.79s` smoke check. |
| **6** | **`PASS`** | `common/documentation` | `repo_structure_audit` | Exceeds Standard Readme & Diataxis standards with CI-verified bilingual parity. | `99.3%` docstrings (`0` empty), `README.md` (`222` lines, `14` headings), `6` bilingual Diataxis portals (`site`, `api`, `architecture`, `quickstart`, `about-drawlib`, `jupyter`), and automated `100%` EN/JA API & CLI completeness tests. |
| **7** | **`PASS`** | `common/git_workflow` | `repo_structure_audit` | Clean trunk-based Git history with Conventional Commits and zero committed secrets. | Linear `main` trunk history, Conventional Commits, annotated release tags (`v0.3.14`, `v0.3.15`), `.gitignore` excludes `.env`/caches, `0` secrets. |
| **8** | **`PASS`** | `common/library_guidelines` | `library_hygiene_audit` | Exemplary PEP 562 lazy packaging, explicit `__all__` contracts, and SemVer hygiene. | PEP 562 lazy `__getattr__`, explicit `__all__` across `36` public modules, PEP 561 `py.typed`, SemVer `>=` bounds on all `13` runtime deps, zero import-time network I/O. |
| **9** | **`PASS`** | `common/production_readiness` | `container_runtime_audit` | Non-root offline container execution with zero regressions and fast startup. | Non-root `USER pni` (`UID 10001`), offline `--network=none` execution after pre-caching, `1.79s` CLI startup, `0` regressions across `1,480` executed tests, `0` missing I/O timeouts. |
| **10** | **`PASS`** | `common/runtime_verification` | `container_runtime_audit` | Full hermetic Docker build, offline pytest pass, high coverage, and smoke check. | Build PASS (`138.75s`), offline pytest `1,480/1,485` PASS (`0` fail, `5` clean env skips), `86.8%` line (`40,102/46,204`) / `75.8%` branch cov, smoke PASS (`1.79s`). |
| **11** | **`PASS`** | `common/security` | `repo_structure_audit` | Documented trust model, verified asset downloads, and boundary validation. | `SECURITY.md` with explicit Illustration-as-Code trust model, `0` secrets, `0` unwaived sinks, SHA-256 + zip-slip verification for release assets, Pydantic v2 validation. |
| **12** | **`PASS`** | `common/supply_chain` | `repo_structure_audit` | Complete OpenSSF governance, least-privilege CI, and clean dependency tree. | `LICENSE`, `SECURITY.md`, `.github/dependabot.yml`, `5` least-privilege CI workflows, `0` unpinned runtime deps, `0` Drawlib CVEs. |
| **13** | **`PASS`** | `python/code_quality` | `python_ast_audit` | High docstring & import hygiene with zero bug-risk idioms and clean Ruff/Ty CI. | `99.3%` docstrings, `99.3%` import hygiene, `0` empty docstrings, `0` bug-risk idioms, `0` mutable globals, Ruff + Ty clean. |
| **14** | **`PASS`** | `python/dependencies` | `repo_structure_audit` | Clean PEP 621 / `uv_build` packaging with isolated dev/audit groups. | PEP 621 `pyproject.toml`, `uv_build`, `13` SemVer `>=` runtime deps, isolated `[dependency-groups]`, `python/lockfile_committed` explicitly waived. |
| **15** | **`PASS`** | `python/testing` | `python_test_audit` | Comprehensive unit, pixel-regression, docs-completeness, and notebook dry-run suite. | `155` test files, `1,485` tests, `100.0%` AST module cov, `86.8%` line / `75.8%` branch cov, automated pixel-match hook (`>=97%`), and Jupyter dry-run tests. |
| **16** | **`PASS`** | `python/typing` | `python_ast_audit` | Complete function type-annotation coverage with clean Ty static analysis. | `100.0%` function typing (`2,089/2,089`), `0` unscoped `type: ignore`, `py.typed` marker shipped, Ty clean. |
| **17** | **`N/A`** | `python/frameworks/fastapi` | `python_ast_audit` | FastAPI rule not applicable to Drawlib's library/CLI runtime profile. | Detected frameworks are `['pydantic', 'typer', 'pytest']`; FastAPI is neither declared nor imported anywhere in Drawlib. |

---

## 4.4 Consolidated Findings Breakdown, AI Triage Log & Active Waivers

Total recorded findings stand at **`462`** (`449` from deterministic analyzers + `13` from AI qualitative review), distributed as **`0 CRITICAL`**, **`0 HIGH`**, **`446 MEDIUM`**, **`14 LOW`**, and **`2 INFO`**. Rather than enumerating 442 individual SIG complexity rows, findings are partitioned cleanly into **(a) SIG Complexity Hotspot Clusters (`442 MEDIUM`)**, **(b) Actionable Non-SIG Findings (`20` items: `4 MEDIUM`, `14 LOW`, `2 INFO`)**, **(c) the AI Triage Log (`10` `det-*` reclassifications + `1` FP note)**, and **(d) Active `.pni/pni.toml` Design Waivers (`5` waivers / `454` sites)**.

### A. SIG Unit-Size & Cognitive-Complexity Hotspot Clusters (`442` Deterministic `MEDIUM` Findings)

| Subpackage Cluster | Count | Top Hotspot Files & Peak Complexity / Size | Primary Refactoring Pattern |
| :--- | :---: | :--- | :--- |
| `src/drawlib/_builder` | **`132`** | `compiler/html.py` (`16`, `1,989` LOC), `image_builder.py` (`15`), `manifest.py` (`8`; `format_project_manifest_toml` cog=`48`), `parallel.py` (`7`; `_execute_block_render_job` cog=`68`), `exporter_docx.py` (`7`; `render_chapter` cog=`178`), `compiler/jupyter.py` (`_compile_jupyter_locales` cog=`156`), `processor/options.py` (`parse_block_info` cog=`157`) | Split mode-specific HTML/Jupyter compilation units and dispatch DOCX/fence tokens via handler tables. |
| `src/drawlib/_core` | **`76`** | `l4_canvas/_shapes/_container_builders.py` (`9`), `_symbol_builders.py` (`9`) | Extract shared geometric path builders from high-branch shape factories. |
| `src/drawlib/_smartarts` | **`61`** | `_table.py` (`render` cog=`74`), `_tree.py`, `_mindmap.py`, `_geomap.py` | Factor layout calculation from Matplotlib patch rendering. |
| `src/drawlib/_charts` | **`49`** | `_common/_legend.py`, `bar_chart/_renderer.py`, `_common/_axis.py` | Isolate axis tick calculation and series drawing helpers. |
| `src/drawlib/_diagrams` | **`36`** | `architecture/`, `flow/`, `sequence/`, `er/` layout & edge routers | Extract shared edge routing and node anchor utilities. |
| `src/drawlib/_slide` | **`24`** | `_slide/compiler.py` (`11`), `_pptx_writer.py`, `_pptx_dom.py` | Split slide DOM normalization and OpenXML shape serialization. |
| `src/drawlib/_cli` & `_graph` | **`42`** | `_cli` (`21`: `commands/build.py`, `commands/show.py`), `_graph` (`21`: Sugiyama / grid solvers) | Extract CLI argument normalizers and graph crossing-reduction phases. |
| Other (`_preset_*`, `_templates`, `_anim`, `_http_server`) | **`22`** | `_preset_styles` (`9`), `_templates` (`8`), `_preset_colors` (`3`), `_anim` (`1`), `_http_server` (`1`) | Decompose template scaffold writers (`_agent.py`, `_project.py`). |
| **Total SIG Complexity Findings** | **`442`** | **All `MEDIUM` (`common/maintainability`), `0` functional defects** | Targeted P1 decomposition focuses on `_builder/` top hotspots first. |

### B. Actionable Non-SIG Findings (`20` Items: `4 MEDIUM · 14 LOW · 2 INFO`)

| # | Severity | Location (`file:line`) | Rule Tag | Source | Verbatim Evidence & Recommended Action |
| :---: | :---: | :--- | :--- | :---: | :--- |
| **1** | **`MEDIUM`** | `src/drawlib/_builder/_common/parallel.py:383` | `common/architecture` | AI | `5` deferred static cycles traverse `_builder._common -> parallel -> processor/image_builder/_slide.compiler -> _common`. Move `parallel.py` above `_common/` or inject worker callables. |
| **2** | **`MEDIUM`** | `src/drawlib/_builder/doc_builder/compiler/html.py` | `common/architecture` | AI | Static cycle between `compiler/html.py` and `compiler/jupyter.py` (`resolve_favicon_href`, `resolve_logo_hrefs`). Extract shared asset helpers into `compiler/base.py`. |
| **3** | **`MEDIUM`** | `_builder._common -> parallel -> processor -> _common` | `common/architecture` | Det (Triaged) | Deterministic circular-import finding reclassified `high -> medium` (deferred in-function import; zero top-level `ImportError`, tracked with P1 cycle elimination alongside `2` `_diagrams` `_edge<->_junction` pairs). |
| **4** | **`MEDIUM`** | `src/drawlib/_builder/doc_builder/compiler/html.py` | `common/maintainability` | AI | `1,989` LOC compiler monolith paired with builder hotspots (`format_project_manifest_toml` cog=`48`, `_execute_block_render_job` cog=`68`). Split by project mode (`site`/`doc`/`catalog`). |
| **5–10** | **`LOW` (×6)** | Container Base Image (`pip@25.0.1`) | `CVE-2026-8643`, `13346`, `6357`, `3219`, `1703`, `CVE-2025-8869` | Det (5 Triaged) | `6` CVEs exclusively in upstream `ghcr.io/astral-sh/uv:python3.12-bookworm-slim` system `pip@25.0.1` (`0` in Drawlib's dependency tree); upgrade system `pip >= 26.2.0` or strip unused `pip`. |
| **11** | **`LOW`** | `.pni/dockerfiles/Dockerfile` | `CVE-2026-8643` | AI | Resolved container image summary for base-image `pip@25.0.1`; refresh base image digest or upgrade/remove system `pip` in Dockerfiles. |
| **12** | **`LOW`** | `docs_src/site/build_html.sh` | `common/supply_chain` | AI | Oversized Bash wrapper (`109` LOC `> 100`). Move multi-step HTML site orchestration into `tools/dcli/docs/builder.py` (Python + Typer). |
| **13** | **`LOW`** | `src/drawlib/_builder/_common/manifest.py:72` | `python/typing` | AI | Unparameterized `dict` annotations (`_resolve_localized_value`, `_parse_localized_str_or_map`, `_fmt_loc`) + `200` `Any`/weak type usages. Parameterize as `dict[str, str]`. |
| **14** | **`LOW`** | `src/drawlib/_builder/_common/parallel.py` | `common/runtime_verification` | AI | Measured `61.1%` line / `50.6%` branch cov on `parallel.py` (and `61.2%` / `30.0%` on `commands/cache.py`). Add worker-pool exception fallback and env parsing tests. |
| **15** | **`LOW`** | `src/drawlib/_cli/commands/cache.py` | `python/testing` | AI | Measured `61.2%` line / `30.0%` branch cov on `commands/cache.py` and `0.0%` on `__main__.py` (`6` LOC). Add mocked cache flag tests and `python -m drawlib --version` smoke test. |
| **16** | **`LOW`** | `src/drawlib/_builder/_common/progress.py:138` | `python/modern_stack` | AI | `34` non-CLI `print()` calls, `15` `os.environ` reads, and `1,251` `os.path` PTH hints. Route diagnostics through logger/callback and centralize `DRAWLIB_*` env reads. |
| **17** | **`LOW`** | `src/drawlib/_builder/doc_builder/compiler/jupyter.py:250` | `common/library_guidelines` | AI | Direct `print()` calls in programmatic `drawlib.tools` compilation paths write to `stdout`. Inject quiet-aware logger or optional `progress_callback`. |
| **18** | **`LOW`** | `src/drawlib/_cli/_drawlib.py:129` | `common/cli_guidelines` | AI | `main_callback()` calls `_ensure_overview_rules_cached()` on non-`cache` commands, causing disk writes on read-only CLI calls. Scope strictly to `rules` / `init`. |
| **19** | **`INFO`** | `src/drawlib/_cli/commands/cache.py` | `common/cli_guidelines` | AI | Inspection commands (`cache/styles/colors/rules list`) output Rich tables only. Add optional `--json` flag for machine/agent parsing. |
| **20** | **`INFO`** | `.github/workflows/quality.yml:20` | `common/supply_chain` | AI | Floating major tags (`actions/checkout@v7`, `astral-sh/setup-uv@v7`, `actions/setup-python@v7`). Pin third-party Actions to 40-char commit SHAs (updated via Dependabot). |

### C. AI False-Positive & Severity Triage Log (`10` `det-*` Reclassifications + `1` Import-Alias Note)

| Audit Step | Deterministic Finding IDs | Adjustment | Grounded Technical Justification |
| :--- | :--- | :---: | :--- |
| **`act-05`** (`python_ast_audit`) | `det-c049c75c`, `det-6fd1e2e0`, `det-cb51c1e4`, `det-ff1e113a`, `det-fe406c35` (`5` items) | **`high -> medium`** | All `5` cycles route through deferred in-function worker imports inside `_builder/_common/parallel.py`; they never trigger top-level `ImportError` at runtime, though extracting `parallel.py` above `_common/` remains a P1 architectural refactor. |
| **`act-09`** (`security_vulnerability_audit`) | `det-13c60704`, `det-f749f183`, `det-88839930`, `det-dac9a878`, `det-dbf87858` (`5` items) | **`medium -> low`** | `CVE-2026-8643`, `CVE-2026-13346`, `CVE-2026-6357`, `CVE-2025-8869`, and `CVE-2026-3219` originate solely in upstream `ghcr.io/astral-sh/uv:python3.12-bookworm-slim` system `pip@25.0.1`, not in Drawlib's declared runtime or dev dependencies (`uv`-managed). |
| **`act-05`** *(Benign FP Note)* | `unused_dependencies=['python_docx']` | **Benign FP** | Package-name vs. import-name alias: PyPI distribution `python-docx` is imported as `import docx` in `_docx_xml.py` and `exporter_docx.py`; actively required at runtime. |

### D. Active Design Waivers (`.pni/pni.toml` `[[opt_out]]`, `5` Waivers · `454` Matched Sites)

| Waiver ID (`id`) | Matched Sites | Configured Scope (`scope`) | Documented Engineering Rationale (`reason`) |
| :--- | :---: | :--- | :--- |
| **`CWE-94`** | `8` | `src/drawlib/_builder/**`, `src/drawlib/_core/l4_canvas/_image_code.py` | Drawlib executes user-authored Python diagram blocks, `styles.py`, and `utils.py` by design (*"Illustration as Code"*); untrusted Markdown should run inside `--network=none` non-root containers. |
| **`DS-0026`** | `3` | `tools/docker/Dockerfile.*`, `.pni/dockerfiles/**` | Batch CLI and test containers exit upon command completion; daemon `HEALTHCHECK` instructions are not applicable. |
| **`python/lockfile_committed`** | `0` | `repo-wide` | Pure-Python library supporting Python `3.11–3.14` intentionally gitignores `uv.lock` for cross-version CI resolution while generating `uv.lock` locally for SCA audits. |
| **`ast/private_submodule_import`** | `90` | `src/drawlib/**` | Public PEP 562 facades (`drawlib/*.py`) and layered internal packages intentionally re-export leading-underscore `_*` submodules to enforce downward DAG encapsulation. |
| **`ast/excessive_parameters`** | `353` | `src/drawlib/**` | Declarative styling, diagram, chart, and layout APIs expose explicit keyword-only (`*`) configuration parameters with Pydantic `@validate_call` validation by design. |

---

## 4.5 Machine-Readable Evidence Artifacts

All raw metrics, SARIF locations, workflow DAG state, and grounded architectural graphs backing this report are persisted as structured artifacts alongside the source bundle (never pasted as raw JSON payloads into the prose report):

| Artifact Path | Schema / Format | Primary Consumer & Purpose |
| :--- | :--- | :--- |
| `reports/full_audit_score.json` | `ScoreResult` v2.0 (JSON) | Full structured 7-axis scores, baselines, rationales, rule compliance, findings, triage log, and waivers. |
| `reports/full_audit_summary.json` | `ScoreSummary` (JSON) | Lightweight CI / quality-portal badge summary (overall score, grade, severity counters, pass rate). |
| `reports/full_audit_findings.sarif` | `SARIF 2.1.0` | GitHub Code Scanning, VS Code SARIF Viewer, and IDE inline diagnostic integration. |
| `reports/full_audit_src/_facts/plan.json` | Pre-Flight Plan (JSON) | Approved audit scope, exclusions, language/framework detection, and validated workflow DAG. |
| `reports/full_audit_src/_facts/facts.json` | Deterministic Facts Bundle (JSON) | Verbatim deterministic outputs from `project_inspect`, Tree-sitter AST + DSL parsers, Docker runtime harness, and Trivy `0.69.3`. |
| `reports/full_audit_src/_facts/architecture.json` | `ArchitectureRecord` (JSON) | Grounded 6-layer system architecture, module inventory, runtime execution flows, and hotspot scores. |
