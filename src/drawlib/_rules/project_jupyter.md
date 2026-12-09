# Drawlib Jupyter & Google Colab Notebook Guidelines (`project-jupyter`)

A **`jupyter` project** (`drawlib init project jupyter`) compiles Markdown notebook sources (`jupyter_src/<lang>/**/*.md`) into four dedicated build targets from a single `drawlib.toml`:
- **`drawlib build jupyter` (`jupyter_jupyter/`)**: Standalone, 100% self-contained **Jupyter Notebooks (`<lang>/**/*.ipynb` ONLY)** with Base64-embedded diagrams and zero HTML/CSS/image clutter—ideal for **Google Drive (`rclone`) + Google Colab** sharing or GitHub distribution.
- **`drawlib build html` (`jupyter_html/`)**: **2-column notebook HTML preview website (`<lang>/**/*.html` + root `index.html` + `images/`)** bundled side-by-side with downloadable **`<lang>/**/*.ipynb`** files—ready to serve from any custom domain or GitHub Pages.
- **`drawlib build pdf` (`<base>_<lang>.pdf`)**: **Client-shareable merged A4 vector PDF report** per locale—auto-generating Page 1 with `[project].title` and a localized Agenda TOC, inserting page breaks between ASCII-sorted Markdown notebooks, expanding Markdown `<details>` foldables while omitting `drawlib code=fold` source blocks, and embedding all diagrams & `Out[n]` outputs.
- **`drawlib build image` (`jupyter_images/`)**: Extracted diagram images rendered from `cell=markdown` blocks (and `cell=code` blocks when `[jupyter].execute = true`).

Every compiled notebook and HTML page supports:
- **In-Process AI Dry-Run Execution (`execute = true` / `--dry-run`)**: Sequentially executes all `code` cells in a shared `globals` dictionary per notebook, capturing `stdout`, final expression `text/plain` values, rendered `image/png` (`show()` / `save()`) outputs (rendered into HTML `Out [n]` by `drawlib build html`), and failing immediately on any unhandled exception or `[Geometry Warning]`.
- **Dual Code Block Semantics (`cell=markdown` vs. `cell=code`)**: Author rendered architectural diagrams inside Markdown narrative cells (` ```drawlib `) alongside live, user-editable executable Python code cells (` ```python ` or ` ```drawlib cell=code `).
- **One-Click Google Colab Integration (`Open in Colab`) & Private Google Drive Sharing**: Automatically injects a self-contained **Open in Colab** SVG badge when `colab_base_url` is configured under `[jupyter]` in `drawlib.toml`, or leave `colab_base_url` empty when sharing `.ipynb`-only builds privately via **Google Drive (`rclone copy`) + Google Colab**. Safely skips `!pip` / `%pip` shell/magic lines during in-process Dry-Run so **every** notebook page can explicitly declare all of its non-stdlib third-party packages (`!pip install -q ...`)—including packages pre-installed on Google Colab.
- **Deterministic Interactive Path Resolution (`setup(..., cwd=True)`)**: Resolves relative file paths (`save()`, `image()`, `Dimage()`) deterministically against `os.getcwd()` inside interactive Jupyter and Colab kernels without fragile stack-frame heuristics.

*(For general project scaffolding, see `uv run drawlib rules show project-overview`. For the 3-Stage Review & Self-Correction Loop, see `uv run drawlib rules show review-guide`.)*

---

## 1. Dual Code Block Semantics (` ```drawlib ` vs. ` ```python `)

Inside `jupyter_src/<lang>/**/*.md`, Markdown prose and headings (`# H1`, `## H2`) become `.ipynb` `markdown` cells, while fenced code blocks are routed according to their fence language and `cell=` option:

| Fence Syntax in `.md` Source | Compiled `.ipynb` Cell Type | Compiled HTML Preview Output | Primary Use Case |
| :--- | :--- | :--- | :--- |
| ```` ```drawlib file=arch.png caption="..." ````<br>*(default `cell=markdown`)* | **`markdown` cell** with self-contained `<img src="data:image/...;base64,..." />` | Rendered `<figure>` diagram with optional `<details>` source fold (`code=fold`) | Explanatory architecture, flow, sequence, or concept diagrams accompanying narrative text. |
| ```` ```drawlib cell=code file=exercise.png ````<br>*(or `[jupyter].drawlib_cell_mode = "code"`)* | Clean unexecuted **`code` cell** (`outputs: []`) with `save(...)` rewritten to `show()` | Notebook `In [n]:` code cell + `Out[n]:` rendered figure | Hands-on Drawlib coding exercises where learners modify coordinates/styles and run the cell in Jupyter/Colab. |
| ```` ```python ````<br>*(default `cell=code`)* | Clean unexecuted **`code` cell** (`outputs: []`) ready for interactive execution | Notebook `In [n]:` code cell + `Out[n]:` execution output | Live Python data preparation, state sharing across cells, or calling Drawlib APIs directly. |
| ```` ```python cell=markdown ```` | **`markdown` cell** containing a static syntax-highlighted Python snippet | Standard static code block (not executed) | Non-executable reference pseudocode or configuration snippets. |

```drawlib align=center code=fold file=project_jupyter_pipeline.png caption="Jupyter & Google Colab Compilation Pipeline and AI Dry-Run Engine"
from drawlib.canvas import save, setup
from drawlib.icons import phosphor
from drawlib.lines import line
from drawlib.shapes import rectangle
from drawlib.styles import Styles
from drawlib.text import text

setup(width=156, height=58, dpi=150)

rectangle((78, 29), width=150, height=52, style=Styles.MutedDashed.patch(shape_r=2.5))
text(
    (78, 49.5),
    "Illustrated Notebook as Code: Markdown Source -> AI Dry-Run -> Multi-Target Output",
    style=Styles.DarkBold.patch(text_size=12.0),
)

# Stage 1: Markdown Source
rectangle((28, 25), width=40, height=32, style=Styles.Neutral.patch(shape_r=2.0))
phosphor.file_md((14.5, 35.5), width=4.5, style=Styles.PrimaryBold)
text((30.5, 35.5), "1. Markdown Source", style=Styles.DarkBold.patch(text_size=10.8))
text(
    (28, 21.5),
    "jupyter_src/<lang>/*.md\n• Narrative + ```drawlib\n• Executable ```python\n• Shared styles.py",
    style=Styles.Dark.patch(text_size=9.8),
)

line((48.5, 25), (56.5, 25), arrow_head="->", style=Styles.DarkBold)

# Stage 2: In-Process AI Dry-Run Engine
rectangle((78, 25), width=42, height=32, style=Styles.PrimaryFlat.patch(shape_r=2.0))
phosphor.play_circle((63.5, 35.5), width=4.5, style=Styles.WhiteBold)
text((80.5, 35.5), "2. AI Dry-Run Engine", style=Styles.WhiteBold.patch(text_size=10.8))
text(
    (78, 21.5),
    "Sequential shared globals\n• Captures stdout & expr\n• Captures show() / save()\n• Fails on Geometry Warn",
    style=Styles.White.patch(text_size=9.8),
)

line((99.5, 25), (107.5, 25), arrow_head="->", style=Styles.DarkBold)

# Stage 3: Multi-Target Outputs (jupyter_jupyter/, jupyter_html/, jupyter_<lang>.pdf, jupyter_images/)
rectangle((128, 25), width=40, height=32, style=Styles.PrimaryNeutral.patch(shape_r=2.0))
phosphor.folder_open((113.5, 35.5), width=4.5, style=Styles.PrimaryBold)
text((130.5, 35.5), "3. Multi-Target Out", style=Styles.DarkBold.patch(text_size=10.8))
text(
    (128, 21.5),
    "• build jupyter -> *.ipynb\n• build html -> HTML+.ipynb\n• build pdf -> <base>_<lang>.pdf\n• build image -> PNGs",
    style=Styles.Dark.patch(text_size=9.5),
)

save()
```

---

## 2. Deterministic Path Resolution in Notebooks (`setup(..., cwd=True)`)

In standard `.py` scripts, `setup(width=..., height=...)` defaults to `cwd=False`, resolving relative paths (`save("chart.png")`, `image("logo.png")`, `Dimage("photo.png")`) relative to the directory of the calling Python script.

In interactive **JupyterLab** or **Google Colab** notebooks, code cells execute inside a temporary kernel frame rather than a file on disk. To make relative path resolution 100% deterministic without fragile call-stack guessing, pass **`cwd=True`** to `setup()`:

```python
from drawlib.canvas import save, setup, show
from drawlib.shapes import rectangle
from drawlib.styles import Styles

# Deterministically resolve all relative paths (save(), image(), Dimage()) against os.getcwd():
setup(width=100, height=40, cwd=True)
rectangle((50, 20), width=70, height=22, style=Styles.PrimaryNeutral, text="Notebook Cell")
show()  # Displays inline in Jupyter/Colab and is captured by drawlib build jupyter
```

- When `setup(..., cwd=True)` is active:
  - `save("out.png")` writes to `<os.getcwd()>/out.png`.
  - `save()` with no filename writes to `<os.getcwd()>/output.png`.
  - `image("data/pic.png")` and `Dimage("data/pic.png")` read from `<os.getcwd()>/data/pic.png`.
- Calling `clear()` resets `cwd` back to `False`.

---

## 3. Project Structure & `[jupyter]` Configuration in `drawlib.toml`

Scaffold a new `jupyter` project (single-locale or multi-locale `-l en,ja`) with:

```bash
uv run drawlib init project jupyter [target] [-l <lang[,lang...]>] [-s <style>]
```

```text
jupyter_src/
├── drawlib.toml               # [MANDATORY] Project manifest (type = "jupyter", [i18n], [jupyter])
├── en/                        # Locale notebook source directory (e.g. en/, ja/)
│   ├── 01_sample_notebook.md  # Notebook 1: Markdown narrative + drawlib + python cells
│   └── README.md              # Authoring guide (excluded from notebook compilation)
├── _assets/                   # Static images/logos copied to output _assets/
├── styles.py                  # Shared Drawlib Style / Color overrides
├── utils.py                   # Reusable Python helpers imported across notebooks
├── style.css                  # Notebook HTML preview stylesheet (includes In[n]/Out[n] cells)
├── template.html              # 2-column HTML preview layout with Open in Colab & .ipynb download bar
├── build.sh                   # Master build script (runs build_html.sh, build_jupyter.sh, build_pdf.sh & build_image.sh)
├── build_html.sh              # Compile 2-column HTML preview + bundled .ipynb -> jupyter_html/
├── build_jupyter.sh           # Compile standalone .ipynb notebooks ONLY -> jupyter_jupyter/
├── build_pdf.sh               # Compile merged A4 report PDF per locale -> jupyter_<lang>.pdf
├── build_image.sh             # Extract standalone diagram PNGs -> jupyter_images/
└── serve.sh                   # Local HTTP preview server (drawlib serve jupyter_html/)
```

- **`drawlib build html jupyter_src/ -o jupyter_html/`** outputs the **2-column HTML preview bundled alongside `.ipynb` files** (`<lang>/*.html`, `<lang>/*.ipynb`, `index.html`, `images/`, `_assets/`)—ready to host on any web server or GitHub Pages.
- **`drawlib build jupyter jupyter_src/ -o jupyter_jupyter/`** outputs **`.ipynb` files ONLY** (`<lang>/*.ipynb`, zero `.html`/`style.css`/`images/`)—ready to sync directly to a private **Google Drive** shared folder via `rclone copy` and open in **Google Colab** (leave `colab_base_url` unset and set `execute = false` when notebooks rely on `google.colab` APIs).
- **`drawlib build pdf jupyter_src/ -o jupyter.pdf`** compiles one **merged A4 report PDF per locale** (`jupyter_<lang>.pdf`) for client/stakeholder sharing: Page 1 displays `[project].title` + auto-generated localized Agenda TOC (suppressible with `--no-generate-index`), notebooks merge in ASCII ascending order with page breaks between files, Markdown `<details>` foldables are expanded automatically, and `drawlib code=fold` source blocks remain hidden. Passing a single `.md` inside `jupyter_src/` compiles that single notebook cleanly.
- **`drawlib build image jupyter_src/ -o jupyter_images/`** extracts rendered diagram images (`cell=markdown` blocks, plus `cell=code` diagrams when `execute = true`).

### 3.1. `[jupyter]` Manifest Options (`drawlib.toml`)

```toml
[project]
name = "jupyter"
type = "jupyter"
title = ""
description = "Interactive Jupyter & Google Colab notebooks with Drawlib diagrams."
style = "google"

[i18n]
default_lang = "en"
langs = ["en", "ja"]

[jupyter]
# colab_base_url = "https://colab.research.google.com/github/owner/repo/blob/main/jupyter_jupyter"
drawlib_cell_mode = "markdown"       # Default for ```drawlib fences: "markdown" | "code"
execute = true                       # Sequentially dry-run all code cells during build and render Out[n] in HTML preview
```

- **Configuring `colab_base_url`**:
  - **Base URL Prefix**: When set to a prefix URL such as `"https://colab.research.google.com/github/owner/repo/blob/main/docs/jupyter"`, Drawlib automatically appends `/<lang>/<stem>.ipynb`.
  - **`{path}` URL Template (Non-GitHub / Custom Colab)**: Include `{path}` (e.g. `"https://colab.example.com/open?notebook={path}"`) to substitute `<lang>/<stem>.ipynb` anywhere in the URL.
  - Leave empty (`""`) when serving exclusively from a custom domain without Google Colab (the **⬇ Download .ipynb** button remains active on all HTML pages).
- **Explicit Per-Page Package Installation (`!pip install` — MANDATORY for All Non-Stdlib Imports)**:
  - **Every `.md` notebook MUST explicitly install every third-party (non-stdlib) package imported by its executable `code` cells** in a ```` ```python ```` code block near the top of that page (e.g. `!pip install -q fastapi httpx` or `!pip install -q drawlib`).
  - **Do NOT omit packages pre-installed in Google Colab**: Even if a library is commonly pre-installed on Google Colab's default runtime (e.g. `fastapi`, `httpx`, `pydantic`, `requests`, `numpy`, `pandas`, `matplotlib`, `scikit-learn`), always declare it explicitly in `!pip install -q ...`. Pre-installed packages are a fast no-op (`Requirement already satisfied`) in Colab while ensuring 100% standalone portability across local JupyterLab / VS Code / fresh virtualenvs and resilience against future Colab runtime image changes.
  - **Never rely on an earlier notebook/chapter**: Each `.ipynb` tab runs in its own isolated VM/kernel in Google Colab and Jupyter, so packages installed in Notebook 1 or 2 are NOT shared with Notebook 3. Every notebook page must run cleanly when opened independently.
  - **Exceptions (do not install)**: Python standard-library modules (`os`, `json`, `pathlib`, `datetime`, `typing`, etc.) and `drawlib` itself when used *only* for `cell=markdown` diagrams (never imported inside executable code cells).
  - Shell (`!...`) and magic (`%...`) lines are preserved verbatim in `.ipynb` and HTML while automatically skipped during in-process AI Dry-Run execution.
- **100% Self-Contained `.ipynb` Images (Zero External File Dependencies)**:
  - All `cell=markdown` ```` ```drawlib ```` diagrams, local Markdown images (`![alt](_assets/...)` / `<img src="...">`), and the official `Open in Colab` badge are automatically embedded as Base64 Data URIs via HTML `<img src="data:..." />` tags inside `.ipynb`, ensuring single-file portability across Google Colab, VS Code Jupyter, and JupyterLab—online or offline.

---

## 4. Autonomous AI Dry-Run & Verification Workflow

Never deliver an untested notebook. `drawlib build jupyter` includes a built-in **AI Dry-Run Engine** that executes every notebook top-to-bottom in-process:

```bash
# 1. Fast AI Dry-Run verification (executes all cells, checks [Geometry Warning], writes no files):
uv run drawlib build jupyter jupyter_src/ --dry-run

# 2. Standalone .ipynb-only build (ideal for Google Drive + rclone + Colab sharing):
./jupyter_src/build_jupyter.sh

# 3. Merged A4 report PDF per locale (jupyter_<lang>.pdf for client sharing):
./jupyter_src/build_pdf.sh

# 4. Full build (HTML preview + bundled .ipynb, standalone .ipynb, PDF report, extracted images):
./jupyter_src/build.sh

# 5. Link & asset integrity check on the compiled HTML preview site:
uv run drawlib serve jupyter_html/ --check
```

### What the Dry-Run Engine Verifies Automatically:
1. **Shared State Across Cells**: Cell 1's variables, functions, and imports are live in Cell 2, Cell 3, etc., matching real Jupyter/Colab kernel behavior (`styles.py` and `utils.py` are pre-loaded into the notebook namespace).
2. **Zero Unhandled Exceptions**: Any `SyntaxError`, `NameError`, `TypeError`, or Drawlib validation error halts the build and reports the exact notebook path, cell number (`In [n]`), and traceback.
3. **Zero `[Geometry Warning]`**: Any canvas clipping, out-of-bounds artist, or overlap warning emitted during either `cell=markdown` diagram rendering or `cell=code` execution fails the dry-run (`NotebookExecutionError`).
4. **HTML-Only Execution Outputs (`.ipynb` Kept Clean)**: Standard output (`print(...)`), final cell expressions, and `show()` / `save()` figures are rendered into the HTML preview page (`In [n]` / `Out[n]`), while `.ipynb` code cells remain clean and unexecuted (`outputs: []`, `execution_count: null`) for hands-on Colab/Jupyter execution.
