# 6. Deep Dive: Security, Supply Chain & API Surface

First-party Drawlib v0.3.15 source code, dependency declarations, and container packaging achieve **94/100 (Grade S)** on `security_vulnerability_audit` (`status="passed"`), **95/100 (Grade S)** on `supply_chain_audit`, and **94/100** on the overall Security axis—delivering **zero CVEs across Drawlib's 13 runtime and 10 dev dependencies**, **zero CRITICAL or HIGH application CVEs**, **zero active IaC misconfigurations**, **zero secrets** across `434` source files and `111` companion DSL files, and complete OpenSSF governance (`SECURITY.md`, `.github/dependabot.yml`, `CODE_OF_CONDUCT.md`, and `5` least-privilege GitHub Actions workflows).

```drawlib align=center code=hide file=ch06_supply_chain_vuln_breakdown.png caption="Figure 6.1 — Trivy 0.69.3 SCA, IaC, and Secret Scan Posture (v0.3.15): 0 CVEs in Drawlib's 13 runtime & 10 dev deps, 0 IaC/secret flaws, and 6 base-image system pip@25.0.1 CVEs reclassified to LOW."
from drawlib.canvas import save, setup
from drawlib.charts.bar import BarChart
from drawlib.icons import phosphor
from drawlib.smartarts import KpiCards, Panel
from drawlib.styles import Styles

setup(width=176, height=86)

bar = BarChart(
    axis_line_style=Styles.Muted,
    categories=[
        "Source & 111 DSL\nSecrets (SEC-03)",
        "Dockerfiles IaC\n(UID 10001, SEC-02)",
        "Drawlib 10 Dev Deps\n(uv.lock / dev)",
        "Drawlib 13 Runtime\nDeps (pyproject.toml)",
        "Base-Image System\npip@25.0.1 (Reclass.)",
    ],
    width=78.0,
    height=58.0,
    orientation="horizontal",
    bar_mode="stack",
    bar_width_ratio=0.58,
    bar_r=0.8,
    title="Trivy 0.69.3 Findings by Layer (FS + Resolved Image)",
    title_style=Styles.DarkBold.patch(text_size=11.4),
    axis_text_style=Styles.Dark.patch(text_size=9.6),
    grid_style=Styles.MutedThin,
    value_text_style=Styles.DarkBold.patch(text_size=9.6),
    value_format="{:.0f}",
)
bar.add_series("Critical", [0.0, 0.0, 0.0, 0.0, 0.0], style=Styles.DangerFlat)
bar.add_series("High", [0.0, 0.0, 0.0, 0.0, 0.0], style=Styles.WarningFlat)
bar.add_series("Med (->Low)", [0.0, 0.0, 0.0, 0.0, 5.0], style=Styles.WarningNeutral)
bar.add_series("Low", [0.0, 0.0, 0.0, 0.0, 1.0], style=Styles.SecondaryNeutral)
bar.configure_x_axis(min_value=0.0, max_value=8.0, tick_step=2.0)
bar.draw(xy=(24.0, 7.0))
bar.draw_legend(
    xy=(23.0, 69.0),
    text_style=Styles.Dark.patch(text_size=9.6),
    orientation="horizontal",
    item_gap=3.6,
)

panel = Panel(
    "Verified Security Posture",
    style=Styles.Neutral,
    header_style=Styles.PrimaryNeutral,
    text_style=Styles.DarkBold.patch(text_size=11.0),
    icon=phosphor.shield_check,
    icon_style=Styles.SuccessBold,
    header_variant="filled",
    header_height=8.8,
)
panel.draw((108.0, 6.0), width=63.0, height=74.0, align="bottom_left")
p_xy, p_w, p_h = panel.get_content_box((108.0, 6.0), width=63.0, height=74.0, padding=(2.6, 2.8))

kpis = KpiCards(
    style=Styles.White,
    metric_style=Styles.PrimaryBold.patch(text_size=12.4),
    text_style=Styles.DarkBold.patch(text_size=10.0),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.32,
    spacing=2.5,
)
kpis.add(
    "0 CVEs",
    "Drawlib Runtime & Dev",
    "13 runtime + 10 dev · 0 unpinned",
    metric_style=Styles.SuccessBold.patch(text_size=12.4),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "0 / 0",
    "Critical & High App CVEs",
    "Trivy 0.69.3 FS + Image PASS",
    metric_style=Styles.SuccessBold.patch(text_size=12.4),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "0 / 0",
    "IaC Misconfigs & Secrets",
    "UID 10001 · 111 DSLs clean",
    metric_style=Styles.PrimaryBold.patch(text_size=12.4),
    accent_style=Styles.PrimaryFlat,
)
kpis.add(
    "6 pip",
    "Base-Image pip@25.0.1",
    "5 MED->LOW, 1 LOW · fix 26.2.0",
    metric_style=Styles.WarningBold.patch(text_size=12.4),
    accent_style=Styles.WarningFlat,
)
kpis.draw(p_xy, width=p_w, height=p_h, columns=1)

save()
```

---

## 6.1 Dependency Vulnerability & Container Image Scan (`SEC-01`: `0` Drawlib CVEs)

Trivy v0.69.3 Software Composition Analysis (`SEC-01`) scanned both the project filesystem (`pyproject.toml`, `uv.lock`) and the resolved container image built from `.pni/dockerfiles/Dockerfile` (`ghcr.io/astral-sh/uv:python3.12-bookworm-slim`):

- **Zero Vulnerabilities in Drawlib's Own Dependency Tree (`0` CVEs)**: All `13` direct runtime dependencies (`matplotlib>=3.8`, `pillow>=13.0.0`, `numpy>=1.26`, `pydantic>=2.8`, `pygments>=2.18`, `markdown-it-py>=3.0`, `jinja2>=3.1`, `markupsafe>=2.1`, `typer>=0.12.0`, `rich>=13.0.0`, `playwright>=1.49.0`, `python-docx>=1.2.0`, `python-pptx>=1.0.2`) and all `10` dev dependencies report **`0` unpinned specifiers** and **`0` CVEs** (`0` CRITICAL, `0` HIGH, `0` MEDIUM, `0` LOW).
- **Base-Image System `pip@25.0.1` (`6` Advisories, Reclassified to `LOW` in `act-09`)**: The only `6` Python-package advisories surfaced by the resolved image scan (`5 MEDIUM`, `1 LOW`) belong exclusively to system `pip@25.0.1` pre-installed inside `ghcr.io/astral-sh/uv:python3.12-bookworm-slim`. Because Drawlib uses `uv` for builds and never imports, invokes, or bundles `pip` at runtime, all `5 MEDIUM` findings were reclassified to `LOW` during `act-09`. Upgrading system `pip >= 26.2.0` (or removing unused `pip`) in Dockerfiles clears all `6` findings cleanly.
- **Container OS Base-Image Scope**: Project production/test Dockerfiles (`tools/docker/Dockerfile.*`) report **`0` OS CVEs**. The non-shipped PNI test-harness container (`.pni/dockerfiles/Dockerfile`, Debian bookworm OS libraries + Chromium runtime dependencies) carries `740` upstream Debian bookworm OS advisories (`11` CRITICAL, `181` HIGH, `304` MEDIUM, `219` LOW) strictly confined to the local test harness and never distributed in Drawlib PyPI wheels.

### Base-Image System `pip@25.0.1` Advisory Inventory (Not Imported by Drawlib)

| Advisory ID | Raw -> Reclass. Sev | CVSS | Installed -> Fixed | Vulnerability Summary & Container Remediation |
| :--- | :---: | :---: | :---: | :--- |
| `CVE-2026-8643` | `MED` -> **`LOW`** | `8.0` | `pip@25.0.1` -> `26.1.2` | Path traversal via malicious entry point name in pip wheel installation. |
| `CVE-2026-13346` | `MED` -> **`LOW`** | `6.5` | `pip@25.0.1` -> `26.2.0` | Arbitrary file installation via malicious package indexes. |
| `CVE-2026-6357` | `MED` -> **`LOW`** | `5.8` | `pip@25.0.1` -> `26.1` | Arbitrary code execution or information disclosure via malicious wheel. |
| `CVE-2025-8869` | `MED` -> **`LOW`** | `5.3` | `pip@25.0.1` -> `25.3` | Missing checks on symbolic link extraction during archive unpacking. |
| `CVE-2026-3219` | `MED` -> **`LOW`** | `5.0` | `pip@25.0.1` -> `26.1` | Incorrect file installation due to improper archive handling. |
| `CVE-2026-1703` | **`LOW`** | `3.9` | `pip@25.0.1` -> `26.0` | Information disclosure via path traversal in crafted wheel archives. |

*Remediation (`P2`)*: Add `python -m pip install --no-cache-dir --upgrade "pip>=26.2.0"` (or uninstall unused system `pip`) in container build stages where `uv` is the sole package installer.

---

## 6.2 Container IaC Hardening (`SEC-02`) & Secret Hygiene (`SEC-03`)

### Dockerfile Hardening (`0` Active Misconfigurations)

Trivy IaC scanning verified all three production/test container definitions under `tools/docker/` alongside `.pni/dockerfiles/Dockerfile`:

| Check ID | Severity | Affected Container Definitions | Resolution Status | Engineering Implementation & Verification |
| :--- | :---: | :--- | :---: | :--- |
| **`DS-0002`** | `HIGH` | `tools/docker/Dockerfile.{prod,test_local,test_pypi}`, `.pni/dockerfiles/Dockerfile` | **`PASS` (`0` Failures)** | All container images create and switch to an unprivileged non-root user (`USER drawlib` / `USER pni`, `UID/GID 10001`), relocate Playwright browsers (`/opt/ms-playwright`) and asset caches with non-root read permissions, and emit `0` Trivy `DS-0002` findings. |
| **`DS-0026`** | `LOW` (`×3`) | `tools/docker/Dockerfile.{prod,test_local,test_pypi}` | **`WAIVED` (`.pni/pni.toml`)** | Ephemeral batch CLI and `pytest` containers terminate immediately upon command completion rather than running long-lived daemons; waived via `[[opt_out]] id = "DS-0026"` (`opt_out_counts = {"DS-0026": 3}`). |

### Secret Scanning & Companion DSL Hygiene (`SEC-03`: `0` Secrets)

- **Zero Hardcoded Source Secrets (`PASS`)**: Both AST literal entropy analysis (`AstFacts.hardcoded_secrets = []`) and Trivy repository scanning confirmed **`0` API keys, tokens, or credentials** across all `434` source files and `155` test files, with **`0` committed secret files**.
- **Clean Companion DSL Corpus (`111` Files, `0` Secrets)**: Across all `111` non-Python configuration/companion files (`dockerfile=3`, `css=19`, `yaml=9`, `json=77`, `toml=1`, `xml=2`), secret scanning reported **`0` findings**.
- **Default-Deny `.dockerignore` & `.pni/pni.toml` Scope (`PASS`)**: Root `.dockerignore` starts with `*` (deny all) and explicitly allowlists only build-required directories, while `.gitignore` and `.pni/pni.toml` (`skip_files = [".env", ".env.*", "**/.env"]`) isolate untracked local developer `.env` files.

---

## 6.3 AST Dangerous Code Sinks (`CWE-94`) & API Attack Surface

```drawlib align=center code=hide file=ch06_cwe_sinks_and_trust_boundary.png caption="Figure 6.2 — Complete 8-site CWE-94 exec()/eval() inventory (waived in .pni/pni.toml), zero injection/API/DSL-secret verification, and container defense-in-depth boundary for untrusted Markdown."
from drawlib.canvas import save, setup
from drawlib.icons import phosphor
from drawlib.smartarts import CardList, Panel, Table
from drawlib.styles import Colors, Styles

setup(width=176, height=92)

left_panel = Panel(
    "AST Code Sinks & Surface Audit (SEC-04..06)",
    style=Styles.Neutral,
    header_style=Styles.SecondaryNeutral,
    text_style=Styles.DarkBold.patch(text_size=11.0),
    icon=phosphor.code,
    icon_style=Styles.DarkBold,
    header_variant="filled",
    header_height=8.8,
)
left_panel.draw((5.0, 6.0), width=101.0, height=80.0, align="bottom_left")

tbl = Table(
    cell_style=Styles.White,
    text_style=Styles.Dark.patch(text_size=9.5),
    header_cell_style=Styles.PrimaryNeutral,
    header_text_style=Styles.DarkBold.patch(text_size=9.8),
    border_style=Styles.MutedThin,
)
tbl.set_style_cell_evenodd(
    even_color=Colors.Neutral,
    even_text_style=Styles.Dark.patch(text_size=9.5),
    odd_color=Colors.White,
    odd_text_style=Styles.Dark.patch(text_size=9.5),
)
tbl.set_style_cell_header(
    background_color=Colors.PrimaryNeutral,
    text_style=Styles.DarkBold.patch(text_size=9.8),
)
tbl.set_style_cell(
    background_color=Colors.SuccessNeutral,
    text_style=Styles.SuccessBold.patch(text_size=9.5),
    rows=[5, 6, 7],
    columns=[1],
)

sink_rows = [
    ["Location / Audit Scope", "Policy", "Runtime Purpose / Verification"],
    ["styles_loader.py:78,158 (×2)", "Waived", "exec(styles.py / utils.py) hooks"],
    ["processor.py:121,123 (×2)", "Waived", "exec(fence) quiet & verbose modes"],
    ["exporter_jupyter.py\nlines 417, 419, 428 (×3)", "Waived", "exec/eval Jupyter AI dry-run cells"],
    ["_image_code.py:54 (×1)", "Waived", "Subprocess get_dimage_from_code"],
    ["CWE-89 / 78 / 79 / 502", "0 Flaws", "Param SQL, shell=False, Jinja2"],
    ["HTTP / gRPC API (SEC-05)", "0 Routes", "library+cli; serve on 127.0.0.1"],
    ["111 Companion DSL Files", "0 Secrets", "3 Docker, 19 CSS, 9 YAML, 77 JSON"],
]
tbl.draw_flexible(
    xy=(8.0, 73.5),
    column_widths=[38.0, 14.5, 42.5],
    row_heights=[7.6, 7.6, 7.6, 9.8, 7.6, 7.6, 7.6, 7.6],
    data=sink_rows,
    align="top_left",
)

right_panel = Panel(
    "Sandbox Defense-in-Depth",
    style=Styles.PrimaryNeutral,
    header_style=Styles.PrimaryFlat,
    text_style=Styles.WhiteBold.patch(text_size=11.0),
    icon=phosphor.lock_key,
    icon_style=Styles.WhiteBold,
    header_variant="filled",
    header_height=8.8,
)
right_panel.draw((110.0, 6.0), width=61.0, height=80.0, align="bottom_left")
r_xy, r_w, r_h = right_panel.get_content_box((110.0, 6.0), width=61.0, height=80.0, padding=(2.8, 3.0))

sandbox = CardList(
    style=Styles.White,
    text_style=Styles.DarkBold.patch(text_size=10.2),
    description_style=Styles.Dark.patch(text_size=9.5),
    badge_shape="rounded_rect",
    badge_style=Styles.SecondaryNeutral,
    badge_text_style=Styles.DarkBold.patch(text_size=9.8),
    direction="vertical",
    show_arrows=True,
    arrow_style=Styles.DarkBold,
    spacing=3.4,
)
sandbox.add(
    "1. Trust Classification",
    "Trusted Git repo: local CLI OK\nUntrusted Markdown: isolate",
    badge_text="IN",
)
sandbox.add(
    "2. Non-Root UID 10001",
    "USER drawlib/pni (UID 10001)\n+ --read-only & CPU/mem caps",
    badge_text="OS",
)
sandbox.add(
    "3. Offline + SHA-256",
    "--network=none + pre-baked\n83 SHA-256 assets & Chromium",
    badge_text="NET",
    badge_style=Styles.PrimaryFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=9.8),
)
sandbox.draw(r_xy, width=r_w, height=r_h)

save()
```

### Detailed Assessment of `CWE-94` Sites, Injection Classes & API Endpoints

1. **Eight Intentional `CWE-94` (`exec`/`eval`) Sinks (`[[opt_out]] id = "CWE-94"`, `matched=8`, `0` Unwaived)**:
   - `src/drawlib/_builder/_common/styles_loader.py:78` (`load_styles`) and `styles_loader.py:158` (`load_utils`): compile and execute project-level `styles.py` and `utils.py` hooks so documentation projects can customize `Styles`/`Colors` and register reusable drawing macros.
   - `src/drawlib/_builder/doc_builder/processor/processor.py:121` (quiet stdout-redirected mode) and `processor.py:123` (`verbose`/`developer` mode): execute ```` ```drawlib ```` fenced Python blocks inside Markdown files while intercepting `save()`.
   - `src/drawlib/_builder/doc_builder/exporter_jupyter.py:417`, `419` (trailing-expression `eval`), and `428` (`exec`): `3` sites executing notebook code cells during Jupyter AI Dry-Run verification so generated `.ipynb` tutorials are proven runnable before publication.
   - `src/drawlib/_core/l4_canvas/_image_code.py:54` (`_worker_render_code`): executes nested drawing scripts inside an isolated `multiprocessing` child process for `get_dimage_from_code(code, timeout=...)`.
   - **Architectural Verdict**: Like Jupyter notebooks, Quarto, or Sphinx code-execution directives, executing Python code is the core purpose of Drawlib (*"Illustration as Code"*). This trust model is now documented explicitly in root `SECURITY.md` and recorded under `[[opt_out]] id = "CWE-94"` in `.pni/pni.toml`. Untrusted third-party Markdown should always be built inside an ephemeral, non-root, offline container (`--user 10001:10001 --network=none --read-only --pids-limit=128 --memory=1g`) built via `./dcli docker build --full`.
2. **Zero Injection or Deserialization Vulnerabilities (`PASS`)**:
   - **`CWE-89` (SQL Injection = `0`)**: `BuildImageCache` and `CliImageCache` in `src/drawlib/_builder/_common/cache.py` use strictly parameterized `?` SQLite queries on static table schemas.
   - **`CWE-78` (OS Command Injection = `0`)**: Subprocess execution at `src/drawlib/_builder/_common/browser.py:306` passes explicit argument arrays (`[str(exec_path), str(cli_path), *_INSTALL_ARGS]`) with `shell=False`.
   - **`CWE-79` / `CWE-502` (XSS / Unsafe Deserialization = `0`)**: HTML templates use `Jinja2` + `MarkupSafe` escaping, manifests parse via stdlib `tomllib`, and caches persist raw PNG/SVG bytes plus SHA-256 digests (`0` `pickle` or unsafe `yaml.load` calls).
3. **API Endpoint Surface (`SEC-05` / `SEC-06`: `0` Routes, `not_applicable`)**:
   - Drawlib's runtime archetype is `library+cli` with **zero production HTTP/gRPC service endpoints**. The `drawlib serve` command binds strictly to `127.0.0.1` for local interactive preview and `--check` link validation.

---

## 6.4 OpenSSF Supply-Chain Posture & Governance Checklist

Drawlib v0.3.15 scored **95/100 (Grade S)** on `supply_chain_audit` and **96/100 (Grade S)** on `repo_structure_audit`. Since v0.3.5, Drawlib closed both open governance gaps by landing `SECURITY.md` and weekly `.github/dependabot.yml` automation while expanding CI coverage to `5` least-privilege GitHub Actions workflows:

| Supply-Chain & Governance Control | v0.3.15 Status | Evidence Location | Verification & Hardening Notes |
| :--- | :---: | :--- | :--- |
| **Open-Source License (`Apache-2.0`)** | **PASS** | `LICENSE` | Standard Apache-2.0 license cleanly declared in repository root and `pyproject.toml`. |
| **Vulnerability Disclosure Policy** | **PASS** *(New since v0.3.5)* | `SECURITY.md` | Documents active `0.3.x` support line, explicit *"Illustration as Code"* execution trust model, container sandbox command, and GitHub Private Vulnerability Reporting. |
| **Community Governance** | **PASS** | `CODE_OF_CONDUCT.md` | Contributor covenant and escalation guidelines committed at repository root. |
| **Automated Dependency Updates** | **PASS** *(New since v0.3.5)* | `.github/dependabot.yml` | Configured for weekly grouped update PRs covering both `uv` Python dependencies and `github-actions`. |
| **CI Workflow Token Permissions (`5` Workflows)** | **PASS** | `.github/workflows/{quality,release,ut_github,ut_pypi,ut_template}.yml` | `0` CI supply-chain issues; all `5` workflows enforce explicit `permissions: contents: read`, with `contents: write` scoped strictly to the `publish-release` job in `release.yml`. |
| **External Binary Asset Integrity (`83` Packages)** | **PASS** | `src/drawlib/_core/l3_external/_package.py` & `src/drawlib/_release_assets.py` | Every lazy-downloaded font, icon, and GeoJSON archive embeds a compiled-in **SHA-256 digest** verified alongside Zip-Slip path checks, `pkg.files` membership guards, and `timeout=60` HTTPS fetches. |
| **Container Least Privilege (`USER`)** | **PASS** | `tools/docker/Dockerfile.{prod,test_local,test_pypi}`, `.pni/dockerfiles/Dockerfile` | Non-root `USER drawlib` / `USER pni` (`UID 10001`), `0` Trivy `DS-0002` failures, default-deny `.dockerignore`. |
| **Runtime Dependency Specifiers & Lockfile** | **PASS / WAIVED** | `pyproject.toml`, `uv.lock`, `.pni/pni.toml` | All `13` runtime deps specify SemVer lower bounds (`0` unpinned, `0` Drawlib CVEs); `uv.lock` gitignore policy waived via `python/lockfile_committed` for Python `3.11–3.14` library flexibility. |
| **GitHub Actions SHA Pinning** | **INFO** (`P2`) | `.github/workflows/{quality,release,ut_template}.yml` | Steps currently reference major version tags (`actions/checkout@v7`, `astral-sh/setup-uv@v7`, `actions/setup-python@v7`); pin to 40-char commit SHAs with version comments for immutable supply-chain provenance. |
