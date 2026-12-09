# Drawlib CLI Guidelines

Drawlib provides a unified, production-grade Command Line Interface (`drawlib` / `python -m drawlib`) for compiling documentation, extracting standalone visual diagrams, managing cache assets, validating templates, and executing batch rendering workflows.

This document serves as an exhaustive reference and operational manual for software engineers, CI/CD pipelines, and AI pair-programming agents.

---

## Quick Reference & Subcommand Overview

```bash
# Compile documentation and illustrations
drawlib build html docs_src/ -o docs_html/                  # Multi-page responsive HTML site (<lang>/ + root index.html)
drawlib build markdown docs_src/ -o docs_markdown/          # Rendered Markdown for GitHub browsing (<lang>/ + root index.md)
drawlib build pdf doc_src/ -o manual.pdf --generate-index   # Merged vector PDF per locale (manual_<lang>.pdf)
drawlib build docx doc_src/ -o manual.docx --generate-index # Editable MS Word (.docx) per locale (manual_<lang>.docx)
drawlib build slide slide_src/ -o slide_html/               # 16:9 HTML presentation slide deck (<lang>/index.html)
drawlib build pptx slide_src/ -o slide.pptx                 # Editable 16:9 MS PowerPoint per locale (slide_<lang>.pptx)
drawlib build jupyter jupyter_src/ -o jupyter_jupyter/      # Standalone self-contained .ipynb notebooks only (+ AI dry-run)
drawlib build jupyter jupyter_src/ --dry-run                # Headless AI dry-run verification without writing files
drawlib build image scripts/ -o assets/ -g                  # Batch Python illustration rendering

# Project scaffolding & AI agent instructions
drawlib init project list                                  # List available starter project templates (site, catalog, doc, slide, jupyter, images)
drawlib init project site                                  # Scaffold multi-page documentation website (docs_src/en/)
drawlib init project catalog                               # Scaffold illustrated catalog / API / schema reference (catalog_src/en/)
drawlib init project doc                                   # Scaffold linear document project (doc_src/en/)
drawlib init project doc rbac -s google                    # Scaffold doc project with custom target name & theme (rbac_src/en/)
drawlib init project slide -l en,ja -s google              # Scaffold bilingual 16:9 presentation slide deck (slide_src/{en,ja}/)
drawlib init project jupyter -l en,ja -s google            # Scaffold bilingual Jupyter/Colab notebook project (jupyter_src/{en,ja}/)
drawlib init project images                                # Scaffold standalone Python illustrations repository (images_src/)
drawlib init agent antigravity                             # Generate AI agent rules (.agents/rules/drawlib.md, mode: auto)
drawlib init agent --detect                                # Auto-detect configured AI agents in repo and generate rules

# Inspection, visual preview, and extraction
drawlib show doc_src/en/01_arch.md arch.png -o .drawlib/scratch/arch.png         # Export named block without GUI (Recommended)
drawlib show doc_src/en/01_arch.md arch.png -g -o .drawlib/scratch/arch_grid.png # Export block with coordinate grid for review
drawlib show script.py -o .drawlib/scratch/script.png                            # Render standalone Python script to image
drawlib show script.py -g -o .drawlib/scratch/script_grid.png                    # Render script with coordinate grid
drawlib show doc_src/en/01_arch.md arch.png                                      # Open desktop GUI preview (interactive only)

# Local preview server and link verification
drawlib serve docs_html/                                   # Local HTTP server on http://localhost:8000
drawlib serve docs_html/ --check                           # Pre-flight broken link/asset check & exit
drawlib serve docs_html/ -p 8080 --no-browser              # Headless server on custom port

# Palette colors and style presets
drawlib colors list                                        # List available color preset catalogs
drawlib colors show default -o colors.png                  # Export color chart to image
drawlib styles list                                        # List available style preset catalogs
drawlib styles show default -o styles.png                  # Export style matrix to image

# Cache and stylesheet preset management
drawlib cache list                                         # Inspect cached font, icon, and map assets
drawlib cache clear                                        # Purge downloaded font, icon, map, and CLI image cache
drawlib cache clear --images                               # Clear SQLite build image cache (.drawlib/cache.db)
drawlib cache clear --all                                  # Clear all caches (fonts, icons, maps, and SQLite image cache)
drawlib cache download --all                               # Pre-download all font/icon/map assets & headless Chromium
drawlib cache download --browser                           # Pre-download headless Chromium only
drawlib css list                                           # List built-in HTML, Catalog, PDF, and Slide stylesheets
drawlib css show html google -o style.css                  # Export Google styling preset
drawlib css show catalog google -o catalog_src/style.css   # Export Google catalog/reference stylesheet

# AI agent knowledge base
drawlib rules list                                         # List available architectural rule topics
drawlib rules show agent-instruction                       # Display AI agent bootstrap and workflow loop
drawlib rules show overview                                # Display canvas overview drawing guidelines
drawlib rules show style-guide                             # Display design principles and color rules
drawlib rules show project-overview                        # Display project scaffolding and build conventions
drawlib rules show project-catalog                         # Display illustrated catalog & reference guidelines
drawlib rules show project-jupyter                         # Display Jupyter & Google Colab notebook guidelines
drawlib rules show cli                                     # Display this CLI reference guide
drawlib rules clear                                        # Delete all cached rule illustrations and docs
```

---

## Global CLI Options & Runtime Environment

The `drawlib` command conforms to standard POSIX-compliant CLI conventions. Global options apply across all top-level commands and subcommands:

```bash
drawlib [GLOBAL_OPTIONS] COMMAND [SUBCOMMAND] [ARGS...]
```

### Global Options:
- `-v`, `--version`: Print library version to `stdout`, then exit with status code 0.
- `-h`, `--help`: Display contextual help messages, arguments, options, and subcommand listings.
- `--quiet`: Suppress non-critical standard output. Only warnings and error messages are emitted.
- `--verbose`: Enable verbose logging including timing metrics and complete execution traces.
- `--debug`: Alias for `--verbose`. Emits diagnostic log messages.
- `--developer`: Developer mode. Enables verbose logging and disables user-facing error suppression, allowing full unhandled Python exceptions and tracebacks to propagate.

> **Note**: `--quiet` cannot be combined with `--verbose`, `--debug`, or `--developer`. Doing so triggers exit code 2 (`BadParameter`).

---

## 1. Document & Illustration Compiler (`drawlib build`)

The `drawlib build` subsystem compiles Markdown documentation directories (`doc`, `site`, `catalog`, `jupyter`), slide decks (`slide`), MS Office deliverables (`.docx`, `.pptx`), and standalone Python illustration scripts (`images`) into production-ready publishing targets.

```text
drawlib build
├── html       Compile a documentation source directory (site, catalog, doc, or jupyter) into static HTML
├── markdown   Compile a documentation source directory (site, catalog, or doc) into GitHub-ready Markdown
├── pdf        Compile a doc/slide project directory (<stem>_<lang>.pdf) or single Markdown file into vector PDF
├── docx       Compile a doc project directory (<stem>_<lang>.docx) or single Markdown file into editable MS Word
├── slide      Compile a slide project directory into a 16:9 HTML presentation deck (<lang>/index.html)
├── pptx       Compile a slide project directory into editable 16:9 MS PowerPoint (<stem>_<lang>.pptx)
├── jupyter    Compile a jupyter project directory into .ipynb notebooks with in-process AI dry-run execution
└── image      Batch execute standalone Python scripts or extract embedded project diagram images
```

Common build behavior:
- **Required `drawlib.toml` + `[i18n]` on `doc`, `site`, `catalog`, and `slide` Directories**: All directory builds for `doc`, `site`, `catalog`, and `slide` require `drawlib.toml` with `[i18n]` (`default_lang`, `langs`) and read Markdown sources from `<DIR>/<lang>/`.
- **Automatic Clear / Reset**: Between separate code blocks or Python files, canvas state is automatically reset to avoid cross-diagram side effects.
- **SQLite Build Cache**: Rendered illustrations are hashed and stored in a local SQLite database (`.drawlib/cache.db`). Unchanged code blocks skip re-rendering automatically unless `--no-cache` is specified.
- **Multi-Core Parallel Rendering (`-w` / `--workers`)**: By default (`-w auto`), cache misses across embedded blocks and standalone `.py` scripts render concurrently in isolated `spawn` worker processes (`1 <= (CPU cores - 1) <= 8`, overrideable via `DRAWLIB_BUILD_WORKERS` or `-w <N>`), while all `.drawlib/cache.db` writes remain serialized in the parent process. Pass `-w 1` for sequential in-process execution.
- **Working Directory Parity**: When compiling blocks, drawlib switches the current working directory (`os.chdir`) to the document's directory and prepends it to `sys.path[0]`, ensuring relative asset references and module imports resolve identically to standalone execution.

---

### 1.1 `drawlib build html` (Static Site, Catalog Reference & Linear HTML)

Compiles an `i18n`-native documentation source directory (`docs_src/` with `type = "site"`, `catalog_src/` with `type = "catalog"`, or `doc_src/` with `type = "doc"`) into responsive HTML with modern styling, sidebar navigation (`site` and `catalog`), dark/light theme support, and syntax highlighting.

#### Syntax:
```bash
drawlib build html <DIR> [OPTIONS]
```

#### Arguments:
- `<DIR>`: Path to input project directory containing `drawlib.toml` (`type = "site"`, `"catalog"`, or `"doc"`) and `<lang>/` sources.

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `<dir>_html` | Output HTML directory path. |
| `--format` | `-f` | `png \| webp` | `png` | Image output format for embedded `drawlib` blocks. |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`). |
| `--no-cache` | | flag | `False` | Disable reading and writing the SQLite image build cache (forces clean re-rendering). |
| `--workers` | `-w` | `auto \| <int>` | `auto` | Parallel worker process count (`auto` uses `1 <= (CPU cores - 1) <= 8`, honoring `DRAWLIB_BUILD_WORKERS`; `1` runs sequentially). |

> **Mandatory Files**: `drawlib.toml` (with `[i18n]`), `template.html`, and `style.css` must exist in the input directory. Run `drawlib init project <site|catalog|doc>` to scaffold them.

#### Directory Compilation Rules:
When `<DIR>` is compiled by `drawlib build html`:
1. **Manifest-Driven Archetype Dispatch (`site`, `catalog`, vs. `doc`)**:
   - **`type = "site"`**: Requires `<lang>/index.md` and `<lang>/navbar.md` inside each locale directory, compiling `<output>/<lang>/**/*.html` plus a root `<output>/index.html` landing page.
   - **`type = "catalog"`**: Forbids `navbar.md` (unless used for optional uppercase section headers); compiles each Markdown file `1:1` into `<output>/<lang>/**/*.html`, auto-generating a 2-tier sidebar (`# H1` category `<details>` + `## H2` item `#slug` anchors with semantic badges, `/` filter, and `[catalog]` options) plus `<output>/<lang>/index.html` and root `<output>/index.html` redirects.
   - **`type = "doc"`**: Forbids `navbar.md` and merges all numbered chapters inside each `<lang>/` directory into `<output>/<lang>/index.html`, plus a root `<output>/index.html` redirector.
2. **Navigation & Language Switcher**: For `site`, the builder parses `<lang>/navbar.md`; for `catalog`, the builder extracts `# H1` / `## H2` hierarchies across locale files. When `len(langs) >= 2`, a language switcher is rendered automatically (and omitted when `len(langs) == 1` or in `@media print`).
3. **Shared Diagrams & Static Assets**: `_assets/` is mirrored to `<output>/_assets/`, and shared ````drawlib```` blocks render once into `<output>/images/` across locales.
4. **Per-Locale Stylesheet**: Localized `<output>/<lang>/style.css` files are generated with language-appropriate font stacks.

#### Examples:
```bash
# Compile entire documentation directory to HTML site:
drawlib build html docs_src/ -o docs_html/

# Compile a catalog / reference project directory to HTML:
drawlib build html catalog_src/ -o catalog_html/

# Compile with custom Python styles and utils scripts:
drawlib build html docs_src/ -o docs_html/ -s docs_src/styles.py -u docs_src/utils.py

# Force complete re-rendering ignoring cached images:
drawlib build html docs_src/ -o docs_html/ --no-cache
```

---

### 1.2 `drawlib build markdown` (Rendered Markdown for GitHub)

Compiles a `site`, `catalog`, or `doc` project directory containing embedded ````drawlib```` blocks into standard GitHub-Flavored Markdown (`<output>/<lang>/...` plus root `index.md` for `site`, with shared diagrams in `<output>/images/`).

#### Syntax:
```bash
drawlib build markdown <DIR> [OPTIONS]
```

#### Arguments:
- `<DIR>`: Path to input project directory (`drawlib.toml` with `type = "site"`, `"catalog"`, or `"doc"`).

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `<dir>_markdown` | Output Markdown directory path. |
| `--format` | `-f` | `png \| webp` | `png` | Image output format for rendered blocks. |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`). |
| `--no-cache` | | flag | `False` | Disable reading and writing the SQLite image build cache. |
| `--workers` | `-w` | `auto \| <int>` | `auto` | Parallel worker process count (`auto` uses `1 <= (CPU cores - 1) <= 8`, honoring `DRAWLIB_BUILD_WORKERS`; `1` runs sequentially). |

#### Overwrite Protection:
To safeguard author source files, `drawlib build markdown` strictly refuses to overwrite source Markdown directories in-place (`src_abs == dest_abs`). Always specify a separate destination directory (e.g. `-o docs_markdown/`).

#### Code Visibility in Rendered Markdown:
- `code=hide` *(default)*: Embedded code block is replaced strictly by the relative image reference.
- `code=show`: Embedded code block becomes a syntax-highlighted ````python```` block followed by the image reference.
- `code=fold`: The image reference is displayed first, followed by a collapsed `<details><summary>Source Code</summary>...</details>` block containing the Python source.

#### Examples:
```bash
# Compile author source directory to GitHub-ready docs_markdown/ directory:
drawlib build markdown docs_src/ -o docs_markdown/

# Compile directory using custom styles script:
drawlib build markdown docs_src/ -o docs_markdown/ -s docs_src/styles.py

# Export images as modern WebP format:
drawlib build markdown docs_src/ -o docs_markdown/ -f webp
```

---

### 1.3 `drawlib build pdf` (Headless Vector PDF Compilation)

Compiles a `doc`, `slide`, or `jupyter` project directory, or a standalone Markdown/HTML document directly into high-fidelity vector PDF(s) using headless Chromium. For `doc`, `slide`, and `jupyter` project directories, `-o <stem>.pdf` always emits locale-suffixed `<stem>_<lang>.pdf` files for every locale in `[i18n].langs` (even when `langs = ["en"]` -> `<stem>_en.pdf`).

#### Syntax:
```bash
drawlib build pdf <INPUT> [OPTIONS]
```

#### Arguments:
- `<INPUT>`: `doc` project directory (`doc_src/`), `slide` presentation directory (`slide_src/`), `jupyter` notebook project directory (`jupyter_src/`), or standalone Markdown file (`.md`).

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `<stem>.pdf` | Base destination PDF path (`<stem>_<lang>.pdf` for project directories; exact path for single `.md` files). |
| `--title` | | `<str>` | `[project].title` / H1 | Overall document title override for the merged PDF. |
| `--generate-index / --no-generate-index` | | flag | `None` (`doc`: `False`, `jupyter`: `True`) | Generate a localized Table of Contents (`doc`: inserted between 1st & 2nd chapters; `jupyter`: auto-generated on Page 1 with `[project].title` listing all ASCII-sorted notebooks). |
| `--page-break / --no-page-break` | | flag | `True` | Insert CSS page breaks (`page-break-before: always`) between merged chapters/notebooks (`doc`, `jupyter`). |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`). |
| `--no-cache` | | flag | `False` | Force clean diagram generation ignoring SQLite cache. |
| `--timestamp` | | flag | `False` | Include current build timestamp in PDF metadata instead of normalizing for deterministic builds. |
| `--static-frame` | | `first \| last \| <int>` | `last` | Default frame extracted as a static PNG when a diagram block uses `Animation()` (supports `"first"`, `"last"`, or 0-based/negative integer frame index; per-block `static_frame=...` fence attribute takes priority). |
| `--workers` | `-w` | `auto \| <int>` | `auto` | Parallel worker process count (`auto` uses `1 <= (CPU cores - 1) <= 8`, honoring `DRAWLIB_BUILD_WORKERS`; `1` runs sequentially). |

> **Mandatory Files**: `doc`, `slide`, and `jupyter` directory builds require `drawlib.toml` (with `[i18n]`), plus `template.html` and `style.css` for `doc` projects. Run `drawlib init project <doc|slide|jupyter>` to scaffold them.
> **Jupyter Report PDF Behavior**: For `jupyter` projects, notebooks are merged in ASCII ascending order with page breaks between files, Page 1 auto-generates `[project].title` and a localized Agenda TOC, Markdown `<details>` foldables are expanded automatically, and `drawlib code=fold` source blocks remain hidden.

#### Zero-Config Headless Chromium Engine:
Drawlib renders PDFs using Playwright (installed automatically as a standard dependency of `drawlib`) and a headless Chromium browser instance (`chromium-headless-shell`, `page.pdf()`). This guarantees identical layout across all operating systems, accurate web font loading, and background CSS rendering:
- **Automatic First-Run Download**: Headless Chromium (`chromium-headless-shell`) is downloaded automatically on your first `drawlib build pdf` or `drawlib build pptx` execution.
- **Offline / Air-Gapped / CI Environments**: Pre-download headless Chromium ahead of time via `drawlib cache download --browser` (or pre-download all fonts, icons, maps, and headless Chromium via `drawlib cache download --all`).
- **Minimal Linux Containers**: In minimal container images (e.g. `python:3.12-slim`) lacking OS shared libraries (`libnss3`, `libgbm1`, etc.), install system dependencies once via `playwright install-deps chromium` (or `playwright install --with-deps --only-shell chromium`).

#### Examples:
```bash
# Compile standalone Markdown file directly to output.pdf:
drawlib build pdf spec.md -o output.pdf

# Compile doc_src/ project chapters into comprehensive_guide_<lang>.pdf with Table of Contents:
drawlib build pdf doc_src/ -o comprehensive_guide.pdf --page-break --generate-index

# Compile jupyter_src/ notebooks into merged client-shareable report_<lang>.pdf (auto Page 1 Agenda + page breaks):
drawlib build pdf jupyter_src/ -o report.pdf
```

---

### 1.4 `drawlib build docx` (Editable MS Word `.docx` Export)

Compiles a linear `doc` project directory (`doc_src/`, emitting `<stem>_<lang>.docx` per locale) or a standalone Markdown file (`.md`) into a native editable Microsoft Word (`.docx`) document using `python-docx` (installed automatically as a standard dependency). Outputs native editable Word headings, prose, lists, tables, blockquotes, and syntax-highlighted code blocks, with ````drawlib```` diagrams embedded as high-DPI static PNGs (default `dpi=200`).

*(Note: `drawlib init project doc` scaffolds an executable `./doc_src/build_docx.sh` script for on-demand `.docx` export, while master `build.sh` builds HTML, PDF, Markdown, and Images.)*

#### Syntax:
```bash
drawlib build docx <INPUT> [OPTIONS]
```

#### Arguments:
- `<INPUT>`: `doc` project directory (`doc_src/`) or standalone Markdown file (`.md`).

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `<stem>.docx` | Base destination `.docx` path (`<stem>_<lang>.docx` for `doc` directories; exact path for single `.md` files). |
| `--page-break / --no-page-break` | | flag | `True` | Insert Word page breaks between merged chapters. |
| `--generate-index / --no-generate-index` | | flag | `False` | Generate a localized index (Table of Contents) and insert it between the 1st and 2nd chapters. |
| `--title` | | `<str>` | Extracted from H1 | Overall document title override for the merged `.docx` file. |
| `--dpi` | | `<int>` | `200` | Rasterization DPI for embedded ````drawlib```` static PNG diagrams. |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`). |
| `--no-cache` | | flag | `False` | Force clean diagram generation ignoring SQLite cache. |
| `--timestamp` | | flag | `False` | Include current build timestamp in `.docx` metadata instead of normalizing for deterministic builds. |
| `--static-frame` | | `first \| last \| <int>` | `last` | Default frame extracted as a static PNG when a diagram block uses `Animation()` (supports `"first"`, `"last"`, or 0-based/negative integer frame index; per-block `static_frame=...` fence attribute takes priority). |
| `--workers` | `-w` | `auto \| <int>` | `auto` | Parallel worker process count (`auto` uses `1 <= (CPU cores - 1) <= 8`, honoring `DRAWLIB_BUILD_WORKERS`; `1` runs sequentially). |

#### Examples:
```bash
# Compile a standalone Markdown specification to editable MS Word:
drawlib build docx spec.md -o spec.docx

# Merge doc_src/ chapters into manual_<lang>.docx with Table of Contents:
drawlib build docx doc_src/ -o manual.docx --page-break --generate-index -s doc_src/styles.py -u doc_src/utils.py
```

---

### 1.5 `drawlib build slide` (16:9 HTML Presentation Deck)

Compiles an `i18n`-native `slide` project directory (`slide_src/<lang>/`) into an interactive 16:9 HTML presentation deck (`<output>/<lang>/index.html` + root `<output>/index.html` redirector preserving `?presenter=1` and `#N`) with dual-window Presenter View, `.lang-switcher` controls (when `len(langs) >= 2`), automatic SVG font bundling, and `<canvas>` animation playback.

#### Syntax:
```bash
drawlib build slide <DIR> [OPTIONS]
```

#### Arguments:
- `<DIR>`: Slide project directory containing `drawlib.toml` (`type = "slide"` + `[i18n]`) and `<lang>/` slide files.

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `<dir>_html` | Output directory path for the presentation deck. |
| `--theme` | `-t` | `<str>` | `None` | CSS theme preset override (`google`, `default`, `google-dark`, `default-dark`). |
| `--format` | `-f` | `svg \| webp \| png` | `svg` | Default image format for embedded diagrams. |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`). |
| `--no-cache` | | flag | `False` | Disable reading and writing the SQLite build image cache. |
| `--workers` | `-w` | `auto \| <int>` | `auto` | Parallel worker process count (`auto` uses `1 <= (CPU cores - 1) <= 8`, honoring `DRAWLIB_BUILD_WORKERS`; `1` runs sequentially). |

#### Examples:
```bash
# Compile slide deck directory to HTML presentation:
drawlib build slide slide_src/ -o slide_html/ -s slide_src/styles.py -u slide_src/utils.py

# Export companion 16:9 vector PDF (slide_<lang>.pdf) or editable PowerPoint (slide_<lang>.pptx):
drawlib build pdf slide_src/ -o slide.pdf -s slide_src/styles.py -u slide_src/utils.py
drawlib build pptx slide_src/ -o slide.pptx -s slide_src/styles.py -u slide_src/utils.py
```

---

### 1.6 `drawlib build pptx` (Editable 16:9 MS PowerPoint `.pptx` Export)

Measures the `1920x1080` slide DOM via headless Chromium for each locale in `[i18n].langs` and writes native editable 16:9 (`960x540 pt`) Microsoft PowerPoint (`<stem>_<lang>.pptx`) decks using `python-pptx` (installed automatically as a standard dependency). Converts `::: block` cards (including `rgba` alpha backgrounds/borders), text boxes, bullet/numbered lists, tables, code blocks, and `::: note` speaker notes into native PowerPoint shapes, with ````drawlib```` diagrams embedded as high-DPI static PNGs (default `dpi=240`, `static_frame="last"`).

*(Note: Headless Chromium auto-downloads on first `drawlib build pdf` or `drawlib build pptx` run. `drawlib init project slide` scaffolds an executable `./slide_src/build_pptx.sh` script for on-demand `.pptx` export, while master `build.sh` compiles HTML, PDF, and Images.)*

#### Syntax:
```bash
drawlib build pptx <DIR> [OPTIONS]
```

#### Arguments:
- `<DIR>`: Slide project directory containing `drawlib.toml` (`type = "slide"` + `[i18n]`) and `<lang>/` slide files.

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `<stem>.pptx` | Base destination `.pptx` path (produces `<stem>_<lang>.pptx` per locale). |
| `--theme` | `-t` | `<str>` | `None` | CSS theme preset override (`google`, `default`, `google-dark`, `default-dark`, etc.). |
| `--title` | | `<str>` | Extracted from H1 | Presentation title override in `.pptx` metadata. |
| `--dpi` | | `<int>` | `240` | Rasterization DPI for embedded ````drawlib```` static PNG diagrams. |
| `--static-frame` | | `first \| last \| <int>` | `last` | Default frame to render as a static PNG when a slide block uses `Animation()` (supports `"first"`, `"last"`, or 0-based/negative integer frame index; per-block `static_frame=...` fence attribute takes priority). |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`). |
| `--no-cache` | | flag | `False` | Disable reading and writing the SQLite build image cache. |
| `--timestamp` | | flag | `False` | Include current build timestamp in `.pptx` metadata instead of normalizing for deterministic builds. |
| `--workers` | `-w` | `auto \| <int>` | `auto` | Parallel worker process count (`auto` uses `1 <= (CPU cores - 1) <= 8`, honoring `DRAWLIB_BUILD_WORKERS`; `1` runs sequentially). |

#### Examples:
```bash
# Export slide deck directory to native editable 16:9 PowerPoint (slide_<lang>.pptx):
drawlib build pptx slide_src/ -o slide.pptx -s slide_src/styles.py -u slide_src/utils.py

# Export with higher diagram DPI and first animation frame:
drawlib build pptx slide_src/ -o slide.pptx --dpi 300 --static-frame first
```

---

### 1.7 `drawlib build image` (Batch Python Script & Embedded Block Execution)

Executes one or more standalone Python drawing scripts (`.py`), `images` script directories, or extracts embedded diagrams from `doc`, `site`, and `slide` project directories to generate image assets.

#### Syntax:
```bash
drawlib build image <INPUT> [OPTIONS]
```

#### Arguments:
- `<INPUT>`: Python script file path (`.py`), Markdown file (`.md`), or project directory path.

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `None` | Output file path (for single script) or destination directory path. |
| `--format` | `-f` | `png \| webp \| gif \| jpg \| pdf` | `None` (uses script setting) | Global output image format override. |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`). |
| `--grid` | `-g` | flag | `False` | Save companion `*_grid.<ext>` images with coordinate grid overlaid. |
| `--disable-auto-clear` | | flag | `False` | Disable clearing canvas per executing drawing code files (forces sequential execution). |
| `--enable-auto-initialize` | | flag | `False` | Enable complete canvas re-initialization per executing code file. |
| `--no-cache` | | flag | `False` | Disable reading and writing the SQLite build image cache. |
| `--workers` | `-w` | `auto \| <int>` | `auto` | Parallel worker process count (`auto` uses `1 <= (CPU cores - 1) <= 8`, honoring `DRAWLIB_BUILD_WORKERS`; `1` runs sequentially). |

#### Directory Hierarchy Preservation:
When pointing `drawlib build image` at a directory containing subdirectories (e.g. `scripts/chapter1/diagram1.py`), specifying an output directory `-o build/images/` mirrors the relative directory structure (`build/images/chapter1/diagram1.png`), preventing namespace collisions.

#### Duplicate Output Collision Detection:
Before executing scripts in batch, Drawlib performs static AST analysis across all target files to inspect `save(...)` calls. If two separate scripts would write to the exact same image file path, the build aborts immediately with a descriptive collision error before modifying disk state.

#### Examples:
```bash
# Execute a single Python drawing script:
drawlib build image my_diagram.py -o out.png

# Execute all Python scripts in a folder and output to an assets directory:
drawlib build image scripts/ -o assets/

# Batch build illustrations with coordinate grid companion images:
drawlib build image scripts/ -o assets/ --grid

# Override output format to WebP or GIF across all scripts:
drawlib build image scripts/ -o assets/ -f webp
drawlib build image scripts/ -o assets/ -f gif
```

---

### 1.8 `drawlib build jupyter` (Standalone `.ipynb` Notebooks & AI Dry-Run)

Compiles a `jupyter` project directory (`jupyter_src/`, containing `drawlib.toml` with `type = "jupyter"`) or a standalone Markdown file (`.md`) into **self-contained Jupyter Notebooks (`<lang>/*.ipynb` only, zero HTML/CSS/external image files)** while sequentially verifying all code cells in-process via the **AI Dry-Run Engine**. *(To generate the 2-column HTML preview website bundled with downloadable `.ipynb` files, run `drawlib build html jupyter_src/ -o jupyter_html/`.)*

#### Syntax:
```bash
drawlib build jupyter <INPUT> [OPTIONS]
```

#### Arguments:
- `<INPUT>`: `jupyter` project directory (`jupyter_src/`) or standalone Markdown file (`.md`).

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `<base>_jupyter/` | Output directory path (or `.ipynb` file path for single-file build). |
| `--format` | `-f` | `png \| webp` | `png` | Image output format for embedded `drawlib` blocks. |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`, pre-loaded into notebook execution `globals`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`, pre-loaded into notebook execution `globals`). |
| `--execute / --no-execute` | | flag | `None` (`[jupyter].execute`) | Sequentially execute notebook code cells in-process to verify zero errors and `[Geometry Warning]` (`.ipynb` code cells stay clean). |
| `--dry-run` | | flag | `False` | Execute all notebook cells in-process to verify zero errors or `[Geometry Warning]` without writing output files. |
| `--no-cache` | | flag | `False` | Disable reading and writing the SQLite build image cache. |
| `--workers` | `-w` | `auto \| <int>` | `auto` | Parallel worker process count (`auto` uses `1 <= (CPU cores - 1) <= 8`). |

#### Examples:
```bash
# Fast AI Dry-Run verification without writing files:
drawlib build jupyter jupyter_src/ --dry-run

# Compile standalone .ipynb notebooks only into jupyter_jupyter/ (ideal for Google Drive + Colab):
drawlib build jupyter jupyter_src/ -o jupyter_jupyter/

# Compile 2-column HTML preview site with bundled .ipynb downloads into jupyter_html/:
drawlib build html jupyter_src/ -o jupyter_html/
```

---

## 2. Project & AI Agent Scaffolding (`drawlib init`)

Bootstraps new documentation projects (`drawlib init project`) and per-agent AI coding instructions (`drawlib init agent`).

### 2.1 Project Scaffolding (`drawlib init project`)

> **Project-First Guideline for AI Agents & Developers**: Never create standalone `.py` drawing scripts directly in an uninitialized directory, and never craft project directory structures manually. Always scaffold a project first using `drawlib init project`:
> - If the user wants **diagram image(s) only**, run `drawlib init project images [-l <lang>] [-s <style>]` and author scripts inside `images_src/`.
> - If the user wants an **illustrated document, website, catalog/reference, or slide deck**, run `drawlib init project <doc|site|catalog|slide> [-l <lang[,lang...]>] [-s <style>]`.
> - After scaffolding, replace or remove the starter sample files (`sample1.py`, `sample2.py`, etc.).

### Syntax:
```bash
drawlib init project <type> [target] [options]
drawlib init project list
```

### Arguments:
- `<type>`: Starter project template type (`doc`, `site`, `catalog`, `slide`, `images`) as a dedicated subcommand.
- `[target]`: Base name for the project source folder and generated artifacts (defaults to `doc`, `docs`, `catalog`, `slide`, `images` respectively). Creates `<target>_src/` in the current directory.

### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--style` | `-s` | `<theme>` | `default` | Style preset theme (`default`, `google`, `monochrome`, etc.) or custom CSS path. Synchronously configures both `style.css` and `styles.py`. |
| `--lang` | `-l` | `<lang>` | `en` | Starter content and font configuration language (`en`, `ja`, `zh-cn`, `ko`, `th`, `hi`, etc.), or comma-separated locales (`-l en,ja`) for multi-language `doc`, `site`, `catalog`, and `slide` projects (`images` is single-language only). |
| `--force` | `-f` | flag | `False` | Overwrite existing files if destination directory is not empty. |

> **Note on Initial Build & `drawlib.toml`**: Every `drawlib init project` command generates `<target>_src/drawlib.toml`. For `doc`, `site`, `catalog`, and `slide`, `drawlib.toml` always includes `[i18n]` (`default_lang`, `langs`) and places Markdown inside `<target>_src/<lang>/` (even for single-language projects); for `images`, `lang` is recorded directly under `[project]`. `drawlib init project` performs pure scaffolding without running compilation automatically; run `./<target>_src/build.sh` to compile.

---

### Project Types & Generated Directory Structures

#### 1. `doc`: Linear Document Project (HTML, PDF, Markdown, Images + Optional `.docx`)
Designed for technical specifications, RFCs, design docs, whitepapers, formal reports, and thesis papers. *(Supports single- or multi-locale `-l en,ja`, compiling `<target>_<lang>.pdf` and `<target>_<lang>.docx` with localized TOC headings.)*
```text
.
├── doc_src/                   # [SOURCE OF TRUTH] Edit ONLY files here!
│   ├── drawlib.toml           # Project manifest (type = "doc" + [i18n])
│   ├── en/                    # Locale chapter directory (e.g. en/, ja/)
│   │   ├── 00_cover.md        # Cover page (title, author, metadata)
│   │   ├── 01_overview.md     # Executive overview chapter
│   │   └── 02_design.md       # Technical design chapter
│   ├── _assets/               # Static project assets (favicon.png, logos)
│   ├── styles.py              # Global custom styles and theme presets
│   ├── utils.py               # Custom helper drawing functions
│   ├── style.css              # Screen + print A4 stylesheet
│   ├── template.html          # Jinja2 linear document HTML template
│   ├── build.sh               # Master build script (runs standard target builds)
│   ├── build_html.sh          # Standalone HTML build (doc_html/)
│   ├── build_pdf.sh           # Headless Chromium vector PDF build (doc_en.pdf)
│   ├── build_docx.sh          # On-demand editable MS Word export (doc_en.docx)
│   ├── build_markdown.sh      # Rendered Markdown for GitHub browsing (doc_markdown/en/)
│   ├── build_image.sh         # Extract embedded drawlib blocks to doc_images/
│   ├── serve.sh               # Local preview server script
│   └── README.md              # Project instructions
├── doc_html/                  # [GENERATED] Standalone HTML document(s) (index.html + en/index.html)
├── doc_en.pdf                 # [GENERATED] High-quality vector PDF (<target>_<lang>.pdf)
├── doc_markdown/              # [GENERATED] Markdown with rendered images for GitHub (en/)
└── doc_images/                # [GENERATED] Extracted diagram images
```

#### 2. `site`: Multi-page Website with Navigation Sidebar
Designed for technical documentation, library user guides, and architecture wikis. *(Supports single- or multi-locale `-l en,ja`.)*
```text
.
├── docs_src/
│   ├── drawlib.toml           # Project manifest (type = "site" + [i18n])
│   ├── en/                    # Locale page tree (e.g. en/, ja/)
│   │   ├── index.md           # [MANDATORY] Locale landing page
│   │   ├── navbar.md          # [MANDATORY] Sidebar categories and links definition
│   │   ├── architecture/
│   │   │   └── index.md       # Chapter page with embedded diagrams
│   │   └── workflow/
│   │       └── index.md       # Workflow chapter page
│   ├── _assets/               # Static project assets (favicon.png, logos)
│   ├── template.html          # [MANDATORY] Jinja2 HTML layout template
│   ├── style.css              # [MANDATORY] Site stylesheet (from --style preset)
│   ├── styles.py              # Global custom styles and theme presets
│   ├── utils.py               # Custom helper drawing functions
│   ├── build.sh               # Master build script (HTML + Markdown + Images)
│   ├── build_html.sh          # Static HTML website build (docs_html/)
│   ├── build_markdown.sh      # Rendered Markdown for GitHub browsing (docs_markdown/)
│   ├── build_image.sh         # Extract embedded drawlib blocks to docs_images/
│   ├── serve.sh               # Local preview server script
│   └── README.md              # Documentation workflow guide
├── docs_html/                 # [GENERATED] Static HTML website with sidebar (index.html + en/**)
├── docs_markdown/             # [GENERATED] Markdown site for GitHub browsing (index.md + en/**)
└── docs_images/               # [GENERATED] Extracted diagram images
```

#### 3. `slide`: 16:9 Presentation Slide Deck (HTML & Vector PDF + Optional `.pptx`)
Designed for technical presentations, conference talks, and pitch decks with embedded diagrams. *(Supports single- or multi-locale `-l en,ja`. Scaffolded `build.sh` compiles HTML, PDF, and Images; run `./slide_src/build_pptx.sh` on demand for editable 16:9 MS PowerPoint `slide_<lang>.pptx` export.)*
```text
.
├── slide_src/
│   ├── drawlib.toml           # Project manifest (type = "slide" + [i18n])
│   ├── en/                    # Locale slide directory (e.g. en/, ja/)
│   │   ├── 01_title.md        # Title slide
│   │   ├── 02_agenda.md       # Agenda slide
│   │   └── 03_architecture.md # Architecture slide with diagrams
│   ├── _assets/               # Static project assets (favicon.png, logos)
│   ├── styles.py              # Slide-wide styling and color overrides
│   ├── utils.py               # Slide layout helpers (cards, badges, grids)
│   ├── style.css              # Presentation theme & typography stylesheet
│   ├── slide.js               # Slide runtime keyboard / navigation engine
│   ├── build.sh               # Master build script (HTML + PDF + Images)
│   ├── build_html.sh          # HTML presentation deck build (slide_html/)
│   ├── build_pdf.sh           # 16:9 vector PDF presentation export (slide_en.pdf)
│   ├── build_pptx.sh          # On-demand editable 16:9 MS PowerPoint export (slide_en.pptx)
│   ├── build_image.sh         # Extract embedded drawlib blocks to slide_images/
│   ├── serve.sh               # Local preview server script
│   └── README.md              # Slide authoring guide
├── slide_html/                # [GENERATED] HTML presentation deck (index.html + en/index.html)
├── slide_en.pdf               # [GENERATED] High-quality vector presentation PDF (<target>_<lang>.pdf)
└── slide_images/              # [GENERATED] Extracted standalone slide diagram images
```

#### 4. `images`: Standalone Python Illustration Scripts
Designed for illustration asset repositories, diagrams for slides, or article banners.
```text
.
├── images_src/
│   ├── drawlib.toml           # Project manifest (type = "images", lang = "en")
│   ├── _assets/               # Static project assets (images, icons)
│   ├── sample1.py             # Basic diagram script (primitives)
│   ├── sample2.py             # Advanced diagram script (utils & assets)
│   ├── styles.py              # Global styles script
│   ├── utils.py               # Reusable drawing components
│   ├── build.sh               # Master image build script
│   ├── build_image.sh         # Batch image rendering script (images/)
│   └── README.md              # Illustration workflow guide
└── images/                    # [GENERATED] Rendered PNG/WebP output images
```

#### 5. `catalog`: Illustrated Catalog & Reference Website
Designed for enumerated catalogs and API, SDK, CLI, schema, service, or rule references (`1 Markdown = 1 HTML Page`) with auto-extracted `# H1` category / `## H2` item sidebars, semantic badges, and `/` quick filter.
```text
.
├── catalog_src/
│   ├── drawlib.toml           # Project manifest (type = "catalog", [i18n], [catalog])
│   ├── en/                    # Locale catalog pages (no navbar.md required)
│   │   ├── 00_overview.md     # Gateway architecture & overview
│   │   ├── 01_users.md        # Endpoints / services & sequence diagrams
│   │   └── 02_models.md       # Schemas, ER diagrams & SDK types
│   ├── _assets/               # Static project assets (favicon.png, logos)
│   ├── styles.py              # Global drawing styles
│   ├── utils.py               # Reusable diagram helpers
│   ├── style.css              # 2-column catalog stylesheet
│   ├── template.html          # Jinja2 catalog reference layout
│   ├── build.sh               # Master build script (HTML + Markdown + Images)
│   └── serve.sh               # Local preview & link-check server script
├── catalog_html/              # [GENERATED] 2-column catalog site (index.html + en/**)
├── catalog_markdown/          # [GENERATED] Rendered GitHub Markdown (en/**)
└── catalog_images/            # [GENERATED] Extracted diagram images
```

### Scaffolding Examples:
```bash
drawlib init project list                              # List available project types (site, catalog, doc, slide, images)
drawlib init project doc                               # Scaffold a linear document project (doc_src/en/)
drawlib init project doc rbac -s google                # Scaffold doc with custom target name: creates rbac_src/en/ -> rbac_en.pdf
drawlib init project doc whitepaper -l en,ja -s google # Scaffold bilingual EN/JA linear document (whitepaper_en.pdf, whitepaper_ja.pdf)
drawlib init project site                              # Scaffold a multi-page documentation website (docs_src/en/)
drawlib init project site -l en,ja -s default          # Scaffold multi-language documentation website (docs_src/{en,ja}/)
drawlib init project site --lang ja                    # Scaffold site with Japanese starter content & fonts (docs_src/ja/)
drawlib init project catalog                           # Scaffold illustrated catalog / reference (catalog_src/en/)
drawlib init project catalog api -l en,ja -s google    # Scaffold bilingual EN/JA API catalog (api_src/{en,ja}/)
drawlib init project slide -s google                   # Scaffold 16:9 slide deck with Google styling (slide_src/en/ -> slide_en.pdf)
drawlib init project slide pitch -l en,ja -s google    # Scaffold bilingual 16:9 slide deck (pitch_en.pdf, pitch_ja.pdf)
drawlib init project images                            # Scaffold standalone illustration project (images_src/)
drawlib init project doc --force                       # Force overwrite existing doc_src/ directory
```

### 2.2 AI Coding Agent Instructions (`drawlib init agent`)

Generates per-agent Drawlib instruction files with tool-specific YAML/MDC frontmatter or non-destructive marker blocks:

```bash
drawlib init agent list                        # List supported AI coding agents and output paths
drawlib init agent antigravity                 # Create .agents/rules/drawlib.md (or .agent/rules/drawlib.md)
drawlib init agent antigravity -m always       # Always-on rule (trigger: always_on) for dedicated doc repos
drawlib init agent claude cursor copilot       # Generate multiple modular rule files at once
drawlib init agent all                         # Generate all 7 modular per-agent rule files
drawlib init agent --detect                    # Auto-detect existing agent folders/files in workspace
drawlib init agent antigravity --global        # Install into user home global config (~/.gemini/config/rules/)
drawlib init agent codex                       # Append or merge Drawlib block into shared root AGENTS.md
```

- **Supported `<agent>` targets**: `antigravity` (`.agents/rules/drawlib.md`), `claude` (`.claude/rules/drawlib.md`), `cursor` (`.cursor/rules/drawlib.mdc`), `copilot` (`.github/instructions/drawlib.instructions.md`), `windsurf` (`.windsurf/rules/drawlib.md`), `cline` (`.clinerules/drawlib.md`), `roo` (`.roo/rules/drawlib.md`), `codex` / `agents-md` (`AGENTS.md`, marker-merged), `gemini` / `gemini-md` (`GEMINI.md`, marker-merged), and `all` (all 7 modular targets).
- **Options**: `-m / --mode <auto|always>` (default `auto` for on-demand token-saving activation), `-g / --global`, `--detect`, `--list`, `-d / --dir <DIR>`, `-o / --output <FILE>`, and `-f / --force`.

---

## 3. Desktop Preview & Illustration Export (`drawlib show`)

Executes and displays an illustration in a native desktop GUI preview window, or exports it directly to an image file in headless environments when `--output` (`-o`) is specified.

Designed specifically for:
- **Interactive Desktop Visual Preview**: Instantly preview a drawing script or Markdown code block in a window during development.
- **Headless Environments & CI/CD**: When `-o` / `--output` is provided, automatically suppresses GUI display and writes the image directly to disk.
- **AI Coding Agent Rapid Feedback**: Enables coding assistants to verify shape coordinates, colors, and layout (`-g`) in seconds without triggering a full site rebuild.
- **Selective Diagram Extraction**: Rapidly export a single figure for inclusion in slide decks, tickets, or chat conversations.

### Syntax:
```bash
drawlib show <FILE> [TARGET] [OPTIONS]
```

### Arguments:
- `<FILE>`: Path to a Markdown (`.md`), HTML (`.html`), or standalone Python script (`.py`).
- `[TARGET]`: *(Optional for Markdown/HTML)* Target image filename (e.g. `db.png`, **recommended**) or 1-based block index (e.g. `1`, `2`, `-1`). If omitted for Markdown/HTML, Drawlib prints a summary table of all detected blocks.

> [!TIP]
> **Best Practice for AI & Automation (Name over Index)**:
> Always target blocks by filename (e.g. `db.png` matching `file=db.png`) rather than by numeric index (`1`, `2`). Numeric indices shift whenever blocks are added, removed, or reordered in the Markdown file, whereas named targets provide immutable, self-describing references.

### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `None` | Destination image file path. When specified, suppresses GUI window and runs in headless mode. |
| `--grid` | `-g` | flag | `False` | Overlay coordinate grid lines, axes, and numeric labels on image. |
| `--styles` | `-s` | `<path>` | `None` | Path to Python styles script (e.g. `styles.py`). |
| `--utils` | `-u` | `<path>` | `None` | Path to Python utils script (e.g. `utils.py`). |
| `--no-cache` | | flag | `False` | Disable reading and writing the SQLite build image cache. |

---

### Discovering Code Blocks in a Document:
If `[TARGET]` is omitted when pointing to a Markdown or HTML document, `drawlib show` scans the file and prints all available illustration blocks without executing them:

```bash
drawlib show docs_src/en/architecture.md
```

Example Output:
```text
Available drawlib code blocks in 'docs_src/en/architecture.md':
Index   Line    File Target                  Header Options
-----------------------------------------------------------------
1       L34     architecture_images/overview.png  align=center code=fold file=overview.png caption="System Overview"
2       L88     architecture_images/db.png        caption="Database Schema" file=db.png
3       L145    architecture_images/api.png       code=show file=api.png
```

---

### Usage Modes:

#### 1. Interactive Desktop GUI Mode (Default without `-o`):
```bash
# Preview block by image filename (Recommended):
drawlib show docs_src/en/architecture.md db.png

# Preview block with coordinate grid overlay:
drawlib show docs_src/en/architecture.md db.png -g

# Preview block by index (convenient for ad-hoc inspection):
drawlib show docs_src/en/architecture.md 2

# Preview standalone Python script in desktop window:
drawlib show my_drawing.py --grid
```

#### 2. Headless Export Mode (With `-o` / `--output`):
When `-o` / `--output` is provided, `drawlib show` automatically suppresses the desktop GUI window and writes the rendered image directly to disk. This is ideal for CI/CD, headless terminals, and AI agent feedback loops:

```bash
# Export block by explicit image filename (Recommended):
drawlib show docs_src/en/architecture.md db.png -o .drawlib/scratch/db.png

# Export block with coordinate grid overlay for alignment verification:
drawlib show docs_src/en/architecture.md db.png -g -o .drawlib/scratch/db_grid.png

# Export block by index to file:
drawlib show docs_src/en/architecture.md 1 -o .drawlib/scratch/fig1.png

# Export the last block in the document using negative index:
drawlib show docs_src/en/architecture.md -1 -o .drawlib/scratch/last_fig.png

# Export with custom styles script:
drawlib show docs_src/en/architecture.md db.png -s docs_src/styles.py -o .drawlib/scratch/db.png

# Export from a standalone Python script:
drawlib show my_drawing.py -o .drawlib/scratch/my_drawing.png
```

---

## 4. Local Documentation Server (`drawlib serve`)

Starts a zero-dependency local development HTTP server to preview built HTML documentation websites with automatic browser launching and pre-flight link validation.

### Syntax:
```bash
drawlib serve DIRECTORY [OPTIONS]
```

### Arguments:
- `DIRECTORY`: Target directory path containing built HTML documentation to serve (required, e.g. `docs_html/`).

### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--port` | `-p` | `<int>` | `8000` | Port number to bind the HTTP server to. |
| `--no-browser` | | flag | `False` | Do not open default web browser automatically upon startup. |
| `--check` | | flag | `False` | Check for broken links/missing assets and exit immediately without serving. |
| `--skip-check` | | flag | `False` | Start the server immediately without running pre-flight link checks. |

---

### Pre-Flight Link & Asset Checking:
Before launching the server, `drawlib serve` automatically scans all generated HTML files in the target directory to verify:
1. **Internal Anchor & Page Links**: Ensures every relative `<a href="...">` resolves to an existing `.html` file.
2. **Static Image References**: Confirms every `src` attribute in `<img>` tags resolves to an existing file on disk.

If broken links or missing assets are discovered, Drawlib outputs a diagnostic report indicating the affected file and link target:
```text
[CHECK] Scanning docs_html/ for broken links and missing assets...
[ERROR] docs_html/workflow/index.html: broken link to '../arch/system.html' (file not found)
[ERROR] docs_html/index.html: missing image asset 'index_images/missing_logo.png'
```

---

### Server Usage Examples:
```bash
# Preview docs_html/ directory on port 8000 (opens browser automatically):
drawlib serve docs_html/

# Serve custom directory on port 8080 without opening browser:
drawlib serve my_site/ -p 8080 --no-browser

# Run broken link and missing asset check only (ideal for CI/CD gates):
drawlib serve docs_html/ --check

# Launch server immediately bypassing pre-flight checks:
drawlib serve docs_html/ --skip-check
```

---

## 5. Cache Management (`drawlib cache`)

Drawlib manages three caching layers to maximize performance and minimize redundant network transfers and image rendering:
1. **Release Asset & Headless Browser Cache**: Locally cached font families, icon sets, and GeoJSON map datasets downloaded from official GitHub Releases into `drawlib/_cached_assets/`, plus Playwright's headless Chromium (`chromium-headless-shell`) used for PDF and `.pptx` compilation.
2. **SQLite Diagram & CLI Image Cache**: A local SQLite database (`.drawlib/cache.db`) storing hashes of illustration code and rendered image binaries (`image_cache` and `cli_image_cache`).
3. **Rules Illustration Cache**: Cached rule documents and companion PNG illustrations in `drawlib/_cached_assets/rules/` (managed via `drawlib rules build` and `drawlib rules clear`).

### Subcommands:
```text
drawlib cache
├── list        List all downloadable font, icon, and map packages and their local cache status
├── clear       Delete locally cached font, icon, map, and/or SQLite image cache entries
└── download    Pre-download font, icon, map packages, and/or headless Chromium
```

---

### 5.1 `drawlib cache list`
Inspects all available font, icon, and map packages and prints an overview of cached status, file count, and disk space utilization:

```bash
drawlib cache list
```

Example Output:
```text
                       Drawlib Font & Icon Cache                       
┏━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Package                  ┃ Category ┃ Cached ┃    Files ┃  Size (KB) ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━┩
│ font_roboto              │ font     │  Yes   │      3/3 │      480.2 │
│ font_mono_source_code_pro│ font     │  Yes   │      3/3 │      390.5 │
│ icon_phosphor            │ icon     │  Yes   │      6/6 │     3420.1 │
│ icon_gcp                 │ icon     │  No    │    0/226 │          - │
│ map_world                │ map      │  Yes   │      1/1 │      256.4 │
└──────────────────────────┴──────────┴────────┴──────────┴────────────┘
```

---

### 5.2 `drawlib cache clear`
Deletes locally cached font packages, icon packages, map packages, and/or SQLite image cache entries:

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--images` | `-i` | flag | `False` | Clear only the SQLite image cache (`.drawlib/cache.db`). |
| `--all` | `-a` | flag | `False` | Clear all caches including fonts, icons, maps, and the SQLite image cache. |

*(When run without options, `drawlib cache clear` clears downloaded font/icon/map packages and the CLI catalog image cache.)*

```bash
drawlib cache clear                # Clear font, icon, map, and CLI catalog image caches
drawlib cache clear --images       # Clear SQLite build & CLI image cache (.drawlib/cache.db)
drawlib cache clear --all          # Clear all caches (fonts, icons, maps, and SQLite image cache)
```

---

### 5.3 `drawlib cache download`
Pre-fetches font, icon, and map asset archives from GitHub Releases as well as headless Chromium (`chromium-headless-shell`) via Playwright. Ideal for provisioning CI/CD build runners, Docker images, or offline/air-gapped development environments:

#### Options:
| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--all` | flag | `True` | Download all font, icon, map packages, and headless Chromium (default). |
| `--fonts` | flag | `False` | Download font packages only. |
| `--icons` | flag | `False` | Download icon packages only. |
| `--maps` | flag | `False` | Download map packages only. |
| `--browser` | flag | `False` | Download headless Chromium (`chromium-headless-shell`) only. |

```bash
drawlib cache download --all       # Pre-download all fonts, icons, maps, and headless Chromium
drawlib cache download --fonts     # Download font packages only
drawlib cache download --icons     # Download icon packages only
drawlib cache download --maps      # Download GeoJSON map packages only
drawlib cache download --browser   # Download headless Chromium only
```

---

### 5.4 SQLite Diagram Build Cache (`.drawlib/cache.db`) & Cache Bypassing
When compiling Markdown documents, slides, or batch images, Drawlib computes a deterministic SHA-256 cache key derived from:
- **Drawing Code Hash**: Exact Python drawing code content inside the block or `.py` script.
- **Styles & Utils Hashes**: Global `-s` / `--styles` (`styles.py`) and `-u` / `--utils` (`utils.py`) file hashes.
- **Referenced Local Assets**: Any local files referenced as string literals in the code (resolved from the document directory, project root, or `_assets/`).
- **Execution Context**: Source/target file paths, output image format (`png` or `webp`), and slide context (`total_slides`).

If the computed hash matches an entry in `.drawlib/cache.db`, Drawlib restores the cached image binary (and coordinate grid overlay if `-g` is used) in sub-millisecond time without executing Python code.

#### Automatic Maintenance & Environment Variables:
- **Git Ignore Safety**: Automatically generates `.drawlib/.gitignore` (`*`) and `.drawlib/CACHEDIR.TAG`.
- **Version Invalidation & LRU Eviction**: Automatically resets cached tables when `drawlib` or `matplotlib` versions change, and evicts the oldest 50% of entries when total cached blobs exceed 1 GiB.
- **Custom Database Location**: Override the SQLite database path via `DRAWLIB_CACHE_DB=/path/to/cache.db` or `DRAWLIB_CACHE_DIR=/path/to/dir`.

#### When to Bypass or Clear the Build Cache:
If your drawing code imports a custom external Python helper module outside `styles.py` and `utils.py`, modifying that external module will not change the block's SHA-256 key. Force fresh diagram generation via `--no-cache` or `drawlib cache clear --images`:

```bash
# Bypass SQLite cache for a single build or preview run:
drawlib build html docs_src/ -o docs_html/ --no-cache
drawlib build markdown docs_src/ -o docs_markdown/ --no-cache
drawlib build pdf doc_src/ -o out.pdf --no-cache
drawlib build image scripts/ -o assets/ --no-cache
drawlib show docs_src/en/index.md arch.png -g -o .drawlib/scratch/arch.png --no-cache

# Or clear the SQLite image cache database via CLI:
drawlib cache clear --images
```

---

## 6. CSS Stylesheet Presets & Theming (`drawlib css`)

Drawlib includes professionally designed CSS presets for HTML documentation and headless PDF printing.

### Subcommands:
```text
drawlib css
├── list [TARGET]                  # List available built-in CSS presets (html, catalog, pdf, slide, or all)
└── show [TARGET] <PRESET> [OPTS]  # Display in terminal or export (-o) a built-in CSS preset
    ├── -o, --output <path>        # Destination CSS file path
    ├── -f, --force                # Overwrite destination file if it already exists
    └── -l, --lang <lang>          # Language code for typography font stack (en, ja, zh-cn, etc.)
```

---

### 6.1 Available CSS Themes:

| Theme Preset | HTML Support | Catalog Support | PDF Support | Description |
| :--- | :---: | :---: | :---: | :--- |
| `default` | Yes | Yes | Yes | Clean modern typography, neutral borders, light background. |
| `default-dark`| Yes | Yes | Yes | Inverted dark palette for dark-mode documentation and printable pages. |
| `default-auto`| Yes | Yes | No | Automatic light/dark switching responding to `@media (prefers-color-scheme)`. |
| `google` | Yes | Yes | Yes | Material-inspired styling, Roboto typography, Google blue accents. |
| `google-dark` | Yes | Yes | Yes | Dark theme variant with Material palette. |
| `google-auto` | Yes | Yes | No | Google theme with automatic system color scheme switching. |
| `github` | Yes | Yes | Yes | GitHub Markdown style, monospace code fonts, standard alert boxes. |
| `minimal` | Yes | Yes | Yes | Unadorned typography, high density, minimal padding. |
| `monochrome` | Yes | Yes | Yes | High-contrast grayscale aesthetic. |

---

### 6.2 Listing and Inspecting Presets:
```bash
# List all CSS presets across HTML, Catalog, PDF, and Slide targets:
drawlib css list

# List HTML or Catalog CSS presets only:
drawlib css list html
drawlib css list catalog

# List PDF CSS presets only:
drawlib css list pdf

# Display Google HTML or Catalog CSS preset in terminal with syntax highlighting:
drawlib css show html google
drawlib css show catalog google

# Export Google preset with Japanese typography font stack to local style.css:
drawlib css show html google -l ja -o style.css --force

# Export PDF preset to local doc_src/style.css:
drawlib css show pdf default -o doc_src/style.css --force
```

---

### 6.3 Compiling with Custom CSS:
`drawlib build html` and `drawlib build pdf` read `style.css` directly from your source directory:
```bash
# Export or edit doc_src/style.css, then compile:
drawlib css show html google -o doc_src/style.css --force
drawlib build html doc_src/ -o doc_html/
drawlib build pdf doc_src/ -o doc.pdf
```

---

## 7. Preset Colors & Visual Palettes (`drawlib colors`)

Drawlib includes curated color palettes optimized for technical diagrams, architecture schemas, and data visualizations. The `drawlib colors` subsystem allows developers and AI assistants to inspect available palette catalogs, examine hue distributions, and export visual swatch charts.

### Subcommands:
```text
drawlib colors
├── list                           # List all available built-in color presets
└── show <PRESET> [OPTIONS]        # Display or export a visual color chart
```

---

### 7.1 `drawlib colors list`
Inspects all registered color preset classes and displays a formatted summary table:

```bash
drawlib colors list
```

Available Color Presets:
- `default`: Balanced core color palette (`DefaultColors`)
- `google`: Official Google brand and Material color palette (`GoogleColors`)
- `monochrome` (alias: `mono`): Clean, accessible grayscale palette (`MonochromeColors`)
- `css` (aliases: `csscolors`, `140`, `colors140`): Full 140 standard web color collection (`CssColors`)

---

### 7.2 `drawlib colors show`
Generates and displays (or exports) a high-resolution visual color chart rendering swatches, color names, and luminance contrast:

```bash
drawlib colors show <PRESET> [OPTIONS]
```

#### Arguments:
- `<PRESET>`: Name of preset palette (`default`, `google`, `monochrome`, or `css`).

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `None` | Save chart to image file instead of opening GUI viewer. |
| `--sort` | | `hsv \| name \| raw` | `hsv` | Color tile sort order (`hsv`, `name`, or `raw`). |
| `--grid` | `-g` | flag | `False` | Show coordinate grid overlay. |
| `--no-cache` | | flag | `False` | Disable reading and writing the colors image cache. |

#### Examples:
```bash
# Preview default color chart in GUI viewer:
drawlib colors show default

# Export CSS color chart sorted by hue:
drawlib colors show css --sort hsv -o colors_css.png

# Export Google palette with coordinate grid:
drawlib colors show google -g -o google_colors.png
```

---

## 8. Preset Styles & Visual Matrix (`drawlib styles`)

Drawlib provides pre-engineered design systems and style collections that pair shape fills, outlines, and text formatting. The `drawlib styles` subsystem generates visual matrices for inspecting style variations across base colors and semantic roles.

### Subcommands:
```text
drawlib styles
├── list                           # List all available style preset catalogs
└── show <PRESET> [PAGE] [OPTIONS] # Display or export a visual style matrix
```

---

### 8.1 `drawlib styles list`
Lists all available style preset catalogs and style counts:

```bash
drawlib styles list
```

Available Style Presets:
- `default`: Drawlib standard theme styles (`DefaultStyles`)
- `monochrome`: High-contrast grayscale styles (`MonochromeStyles`)
- `google`: Google Material-themed styles (`GoogleStyles`)

---

### 8.2 `drawlib styles show`
Renders a 2D style matrix displaying 17 orthogonal variants (`<Color>`, `Thin`, `Bold`, `Flat`, `Bordered`, `BorderedThin`, `BorderedBold`, `Neutral`, `NeutralThin`, `NeutralBold`, `NeutralFlat`, `Outline`, `OutlineThin`, `OutlineBold`, `Solid`, `Dashed`, `Dotted`) across colors and semantic roles:

```bash
drawlib styles show <PRESET> [PAGE] [OPTIONS]
```

#### Arguments:
- `<PRESET>`: Preset style catalog (`default`, `monochrome`, `google`).
- `[PAGE]`: 1-based page index (defaults to `1`, 25 colors per page).

#### Options:
| Option | Shorthand | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `<path>` | `None` | Save chart to image file instead of opening GUI viewer. |
| `--all` | `-a` | flag | `False` | Export all pages at once (e.g. `styles_google_1.png`, ...). |
| `--color` | `-c` | `<str>` | `None` | Filter by base color or hue name (e.g. `blue`, `red`). |
| `--grid` | `-g` | flag | `False` | Show coordinate grid overlay. |
| `--no-cache` | | flag | `False` | Disable reading and writing the styles image cache. |

#### Examples:
```bash
# Preview page 1 of default styles:
drawlib styles show default

# Export page 2 of Google styles to image file:
drawlib styles show google 2 -o styles_google_p2.png

# Export all pages at once:
drawlib styles show default --all -o styles_default.png

# Filter by red hue styles:
drawlib styles show default -c red -o styles_red.png
```

---

## 9. AI Agent Guidelines & Rule Topics (`drawlib rules`)

Drawlib features a built-in knowledge subsystem (`drawlib rules`) that delivers detailed coding standards, shape rules, coordinate conventions, and syntax examples directly to your terminal.

AI pair-programming assistants and developers can query these rules at any time during development to ensure API consistency.

### Default Execution Behavior:
Like all other command groups in Drawlib, executing `drawlib rules` without arguments displays contextual help and lists all available subcommands (`no_args_is_help=True`). To display a specific rule guide, pass the required topic to `drawlib rules show <TOPIC>` (e.g. `drawlib rules show overview` or `drawlib rules show lib-shapes-overview`).

### Subcommands:
```text
drawlib rules
├── list                    List all available rule topics and cache status
├── show <TOPIC>            Display rules and examples for a topic (e.g. lib-shapes-overview, overview)
│   ├── --rebuild, -r       Force regenerate illustrations even if cached
│   └── --raw               Display raw Markdown without building or checking cache
├── build [TOPIC]           Pre-build illustrations into _cached_assets/rules/
│   ├── --all, -a           Compile illustrations for all topics
│   └── --force, -f         Force recompile even if up-to-date
└── clear                   Delete all cached rule documents and generated images
```

---

### 9.1 Rule Topic Catalog:

#### General Guidelines:
| Topic Name | Description |
| :--- | :--- |
| `agent-instruction` | AI agent bootstrap instructions, workflow loop, and capabilities. |
| `overview` | Canvas lifecycle, coordinate system, core imports, and workflow. |
| `style-guide` | Diagram design principles, visual hierarchy, 8-role semantic system, and layout best practices. |
| `review-guide` | Autonomous 3-stage multimodal review loop, 720pt typography scaling, and quality criteria. |
| `anim-guide` | Animation design principles, loop idioms, and component animation patterns across all modules. |
| `slide-guide` | Slide deck storytelling, Dual-Layer (`::: block` vs. `::: note`) rule, layout variety, and visual best practices. |
| `project-overview` | Project scaffolding (`init`), choosing among the 5 project archetypes, and cache architecture. |
| `project-images` | Standalone Python diagram scripts (`images_src/*.py`), `clear()` lifecycle, and batch image build. |
| `project-doc` | Linear technical documents, whitepapers, `00_cover.md` / `--generate-index`, A4 vector PDF, and MS Word (`.docx`) export (`doc_src/`). |
| `project-site` | Multi-page documentation websites, `<lang>/navbar.md` sidebar rules, and Top Hero layout (`docs_src/`). |
| `project-catalog` | Illustrated catalogs & API / CLI / schema / service references, `# H1` / `## H2` auto-sidebar, semantic badges, and `[catalog]` manifest (`catalog_src/`). |
| `project-slide` | 16:9 presentation slide decks, `1920×1080` `::: block` / `::: note` syntax, Presenter View, vector PDF, and MS PowerPoint (`.pptx`) export (`slide_src/`). |
| `cli` | Document compilation, export, preview, and cache CLI commands. |
| `api` | Comprehensive API index and quick reference cheat sheet for all Drawlib modules. |

#### Core Library Modules (`drawlib.*`):
| Topic Name | Description |
| :--- | :--- |
| `lib-canvas` | Canvas configuration, coordinate space, clear/save lifecycle, and background. |
| `lib-anim` | Animation configuration, formats (APNG, Animated WebP), and multi-step diagram flows. |
| `lib-lines` | Straight, curved, bezier, arc, and chained lines with arrowheads. |
| `lib-text` | Text rendering, formatting, alignment, and fonts. |
| `lib-preset-colors` | Color models, RGB/RGBA tuples, hex conversion, and palette classes. |
| `lib-styles` | Styles and utils architecture, active preset styles, colors palette, and dynamic custom scripts. |
| `lib-preset-styles` | Pre-defined style naming rules and color palette classes. |
| `lib-fonts` | Font configuration, system/file fonts, CJK/multilingual typography, and cache. |
| `lib-images` | Embedding raster images via PIL (`Dimage`), scaling, rotation, borders, and filters. |
| `lib-math` | Geometry helpers, coordinate calculations, angles, distance, and bounding box. |
| `lib-types` | Type models, Style class, base classes, and Drawlib type conventions. |
| `lib-tools` | Python developer API for document building (HTML, Markdown, PDF, MS Word, HTML Slide, MS PowerPoint), diagram export, and cache management. |
| `lib-slide` | Python API for presentation slides (`current_slide`, `SlideContext`, `BoundingBox`, `build_slide`, `build_pptx`). |

#### Hierarchical Component Families (`lib-<family>-*`):
| Family Overview | Granular Sub-Topics |
| :--- | :--- |
| `lib-shapes-overview` | `lib-shapes-basic`, `lib-shapes-polygons`, `lib-shapes-arrows`, `lib-shapes-callouts`, `lib-shapes-flowchart`, `lib-shapes-radial` |
| `lib-icons-overview` | `lib-icons-phosphor`, `lib-icons-gcp`, `lib-icons-aws`, `lib-icons-azure`, `lib-icons-tech-logos`, `lib-icons-network`, `lib-icons-security`, `lib-icons-cicd`, `lib-icons-k8s`, `lib-icons-server`, `lib-icons-database`, `lib-icons-ai`, `lib-icons-computing`, `lib-icons-iot`, `lib-icons-device`, `lib-icons-os`, `lib-icons-programming`, `lib-icons-container`, `lib-icons-doc` |
| `lib-smartarts-overview` | `lib-smartarts-box`, `lib-smartarts-callout`, `lib-smartarts-card`, `lib-smartarts-chevron`, `lib-smartarts-comparison`, `lib-smartarts-cycle`, `lib-smartarts-funnel`, `lib-smartarts-gauge`, `lib-smartarts-grid`, `lib-smartarts-list`, `lib-smartarts-matrix`, `lib-smartarts-mindmap`, `lib-smartarts-pyramid`, `lib-smartarts-roadmap`, `lib-smartarts-sourcecode`, `lib-smartarts-table`, `lib-smartarts-tree`, `lib-smartarts-venn` |
| `lib-charts-overview` | `lib-charts-bar`, `lib-charts-box`, `lib-charts-line`, `lib-charts-pie`, `lib-charts-scatter`, `lib-charts-area`, `lib-charts-radar`, `lib-charts-gantt`, `lib-charts-heatmap` |
| `lib-diagrams-overview` | `lib-diagrams-architecture`, `lib-diagrams-flow`, `lib-diagrams-sequence`, `lib-diagrams-er`, `lib-diagrams-class`, `lib-diagrams-state` |
| `lib-graph-overview` | `lib-graph-architecture`, `lib-graph-layer`, `lib-graph-tree`, `lib-graph-radial`, `lib-graph-grid` |

---

### 9.2 On-Demand Multimodal Illustration Pairing:
When an AI agent or developer runs `drawlib rules show <topic>`, Drawlib automatically checks if the rendered document and its companion illustration images are cached under `drawlib/_cached_assets/rules/`.
- **First Call**: If not cached or if source rules were modified, Drawlib compiles code blocks on demand, generates companion PNG illustrations, and injects an agent instruction banner with local image paths.
- **Subsequent Calls**: Instant retrieval directly from local cache.
- **Multimodal Grounding**: AI coding assistants can view the companion images using their file viewing tools (`view_file`, etc.) to visually verify geometric layouts, alignments, and aesthetics alongside the Python source code.
- **PyPI Safety**: All cached rule assets reside inside `_cached_assets/rules/` which is ignored by Git and automatically purged before package publishing, keeping wheel distributions minimal.

### 9.3 Usage Examples:
```bash
drawlib rules                                      # Display help and available subcommands
drawlib rules list                                 # List all topics and cache status
drawlib rules show overview                        # Display canvas overview rules
drawlib rules show lib-shapes-overview             # Display shapes overview rules (builds on-demand)
drawlib rules show lib-shapes-overview --rebuild   # Force regenerate illustrations for shapes overview
drawlib rules show lib-shapes-overview --raw       # Output raw Markdown source without cache
drawlib rules build lib-shapes-overview            # Pre-build illustrations for a single topic
drawlib rules build --all                          # Pre-build illustrations for all topics
drawlib rules clear                                # Delete all cached illustrations and docs
```

---

## 10. CI/CD & Automation Integration

Integrating Drawlib into continuous integration workflows guarantees documentation is consistently validated, diagrams are automatically rendered, and broken links are caught prior to deployment.

---

### 10.1 GitHub Actions Workflow (`.github/workflows/docs.yml`)

The following complete workflow builds HTML documentation, validates links, and deploys the static site to GitHub Pages:

```yaml
name: Documentation Build & Deploy

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: "pages"
  cancel-in-progress: false

jobs:
  build-and-verify:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Install uv package manager
        uses: astral-sh/setup-uv@v3
        with:
          version: "latest"

      - name: Set up Python 3.12
        run: uv python install 3.12

      - name: Install dependencies
        run: uv sync --frozen

      - name: Pre-download font, icon, map, and browser assets
        run: uv run python -m drawlib cache download --all

      - name: Build documentation site
        run: |
          uv run python -m drawlib build html docs_src/ -o docs_html/
          uv run python -m drawlib build markdown docs_src/ -o docs/

      - name: Run pre-flight link and asset validation
        run: uv run python -m drawlib serve docs_html/ --check

      - name: Upload GitHub Pages artifact
        if: github.ref == 'refs/heads/main'
        uses: actions/upload-pages-artifact@v3
        with:
          path: docs_html/

  deploy:
    if: github.ref == 'refs/heads/main'
    needs: build-and-verify
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

---

### 10.2 Makefile Integration

Add the following targets to your project's `Makefile` for streamlined local development:

```makefile
.PHONY: docs-build docs-serve docs-check docs-clean

DOCS_SRC := docs_src
DOCS_HTML := docs_html
DOCS_MD := docs

docs-build:
	@echo "==> Compiling Drawlib documentation..."
	uv run python -m drawlib build html $(DOCS_SRC) -o $(DOCS_HTML)
	uv run python -m drawlib build markdown $(DOCS_SRC) -o $(DOCS_MD)

docs-serve:
	@echo "==> Starting local documentation server..."
	uv run python -m drawlib serve $(DOCS_HTML)

docs-check:
	@echo "==> Verifying internal links and assets..."
	uv run python -m drawlib serve $(DOCS_HTML) --check

docs-clean:
	@echo "==> Cleaning generated documentation and cache..."
	rm -rf $(DOCS_HTML) $(DOCS_MD) .drawlib/
```

---

### 10.3 Pre-commit Hook Integration (`.pre-commit-config.yaml`)

Enforce documentation integrity and prevent broken links from entering the repository:

```yaml
repos:
  - repo: local
    hooks:
      - id: drawlib-docs-check
        name: Check Drawlib Documentation Links
        entry: uv run python -m drawlib serve docs_html/ --check
        language: system
        pass_filenames: false
        files: ^docs_src/
```

---

## 11. Troubleshooting & Diagnostics Reference

### Common Error Messages & Solutions:

#### 1. Missing `drawlib.toml` or `[i18n]` Table on Directory Build
- **Cause**: Running `drawlib build <html|markdown|pdf|docx|slide|pptx>` on a project directory lacking `drawlib.toml` or missing `[i18n]` (`default_lang`, `langs`).
- **Fix**: Scaffold the project with `drawlib init project <site|catalog|doc|slide>` or add `drawlib.toml` with `[project]` (`type = "site" | "catalog" | "doc" | "slide"`) and `[i18n]` (`default_lang`, `langs`), placing Markdown sources inside `<target>_src/<lang>/`.

#### 2. Missing `<lang>/index.md` or `<lang>/navbar.md` in a `site` Project
- **Cause**: Multi-page website (`type = "site"`) builds require `index.md` and `navbar.md` at the root of every configured locale directory (`docs_src/<lang>/`).
- **Fix**: Add `docs_src/<lang>/index.md` and `docs_src/<lang>/navbar.md` defining categories and links. Refer to `drawlib rules show project-site` for navbar syntax.

#### 3. `Refusing to overwrite input source file "..."`
- **Cause**: The output path `-o` points to the exact same file or directory as the input source.
- **Fix**: Specify a distinct destination path (e.g. `drawlib build markdown docs_src/ -o docs_markdown/`).

#### 4. `Broken links / missing assets detected` or `Invalid link target in Markdown`
- **Cause**: `drawlib build` detected prohibited absolute paths (`/usr/...`, `/home/...`, `C:\...`) or `file://` URLs in Markdown source files, or `drawlib serve --check` detected `<a href="...">` or `<img src="...">` paths that do not exist on disk or point to local filesystem schemes.
- **Fix**: Review the terminal error log for the exact file and line number. Ensure all Markdown links and asset paths use relative paths (e.g. `../_assets/logo.png` from `<lang>/*.md`), and verify filename spelling.

#### 5. Headless Chromium Download Failure or Missing Linux Shared Libraries (`pdf` / `pptx` Build)
- **Cause**: `drawlib build pdf` and `drawlib build pptx` include `playwright` as a standard dependency and automatically download `chromium-headless-shell` on first run. This can fail in strict air-gapped/offline environments without a pre-warmed browser cache, or inside minimal Linux container images (such as `python:3.12-slim`) lacking OS shared libraries (`libnss3`, `libgbm1`, etc.).
- **Fix**: For offline or CI environments, pre-download headless Chromium ahead of time via `uv run drawlib cache download --browser` (or `--all`). On minimal Linux containers lacking OS shared libraries, run `uv run playwright install-deps chromium` (or `uv run playwright install --with-deps --only-shell chromium`).

#### 6. Duplicate Image Output Collision
- **Cause**: Two standalone Python scripts in batch mode or two embedded Markdown blocks write to the exact same output image filename.
- **Fix**: Specify explicit unique filenames in block headers (e.g. `file=auth_flow.png`) or rename target scripts.

---

### CLI Exit Codes:

| Exit Code | Meaning | Common Causes |
| :---: | :--- | :--- |
| `0` | Success | Command completed execution normally without errors. |
| `1` | Build / Execution Error | Missing required files (`drawlib.toml`, `<lang>/index.md`, `<lang>/navbar.md`), i18n parity mismatch, code execution failure, broken links on `--check`. |
| `2` | Bad Parameter / Syntax Error | Invalid option combination (e.g. `--quiet` with `--verbose`), unknown subcommand or missing required arguments. |

---

<p align="center"><em>© 2026 drawlib by Yuichi Ito. Released under the Apache 2.0 License.</em></p>
