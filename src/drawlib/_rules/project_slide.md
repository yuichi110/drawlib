# Drawlib Presentation Slide Deck Guidelines (`project-slide`)

A **`slide` project** (`drawlib init project slide`) compiles Markdown slide files (`slide_src/<lang>/*.md`) into an **interactive 16:9 widescreen web presentation deck (`slide_html/<lang>/index.html` + root `slide_html/index.html` redirect)** with dual-window Presenter View (`?presenter=1`), a **high-resolution 1920×1080 vector PDF (`slide_<lang>.pdf`)**, and **standalone vector/animated slide assets (`slide_images/`)**, with optional on-demand export to a **native editable 16:9 Microsoft PowerPoint deck (`slide_<lang>.pptx`)** via `drawlib build pptx`.

*(For slide storytelling, the Dual-Layer (`::: block` vs. `::: note`) authoring standard, mandatory Cover/Agenda/Section Divider slides, and visual best practices, **always read `uv run drawlib rules show slide-guide`**. For general project scaffolding, see `uv run drawlib rules show project-overview`. For the Python runtime API in `drawlib.slide`, run `uv run drawlib rules show lib-slide`.)*

> [!IMPORTANT]
> **Discuss & Align Before Authoring Slides (Minimal by Default)**:
> Never jump straight into generating dozens of dense slide files unprompted. Before creating slide Markdown files (`slide_src/<lang>/*.md`), **first talk with the user** to align on:
> 1. **Audience, Duration & Target Slide Count** (e.g., 5-min lightning talk: ~6–8 slides, 15-min tech talk: ~10–14 slides).
> 2. **Slide-by-Slide Outline**: Propose slide titles and 1-sentence takeaways and confirm before writing full content.
> 3. **Minimal Default Density (`Less is More`)**: Default to **low visual density**—**1 core message per slide**, **at most 2–3 short 1-line bullets** on stage (or diagram + 1 key takeaway), and **3–6 nodes per diagram**. Offload all deep explanations and edge cases into `::: note`.

---

## 1. Dual Coordinate Systems: 1920×1080 Stage vs. Drawlib Canvas

When authoring Drawlib slides, two distinct coordinate systems work together:

1. **Slide Stage (`::: block xy=(x, y) width=W height=H`) — Top-Left Origin `(0, 0)`**:
   - Every slide renders on a fixed **1920 × 1080 pixel** widescreen stage (16:9 aspect ratio).
   - Container blocks (`::: block`) are positioned in CSS stage pixels where **`(0, 0)` is the top-left corner**:
     - `x` increases rightward (`0` → `1920`).
     - `y` increases downward (`0` → `1080`).
2. **Drawlib Canvas (````drawlib```` Python block) — Bottom-Left Origin `(0, 0)`**:
   - Inside any ````drawlib```` code block, `setup(width=W, height=H)` defines a Cartesian drawing canvas where **`(0, 0)` is the bottom-left corner**:
     - `x` increases rightward (`0` → `W`).
     - `y` increases upward (`0` → `H`).

```text
  SLIDE STAGE (1920×1080 px, Top-Left Origin)          DRAWLIB CANVAS (Cartesian, Bottom-Left Origin)
  (0, 0) ───────────────────────────► (1920, 0)        (0, H) ▲
    │  ::: block xy=(80, 40) width=1760 height=60             │   setup(width=W, height=H)
    │  ┌───────────────────────────────┐  │                   │   ┌───────────────────────────┐
    │  │ # Slide Title                 │  │                   │   │                           │
    │  └───────────────────────────────┘  │                   │   │     (W/2, H/2) Center     │
    │                                     │                   │   │                           │
    ▼                                     │                   └───┴───────────────────────────►
  (0, 1080) ───────────────────────── (1920, 1080)          (0, 0)                          (W, 0)
```

```drawlib align=center code=fold file=project_slide_stage_anatomy.png caption="1920x1080 Slide Stage Coordinates (Top-Left Origin) vs. Drawlib Canvas (Bottom-Left Origin)"
from drawlib.canvas import save, setup
from drawlib.icons import phosphor
from drawlib.lines import line
from drawlib.shapes import rectangle
from drawlib.styles import Styles
from drawlib.text import text

setup(width=150, height=60, dpi=150)

rectangle((75, 30), width=144, height=54, style=Styles.MutedDashed.patch(shape_r=2.5))
text(
    (75, 52),
    "16:9 Slide Stage (1920x1080 Top-Left) + Embedded Drawlib Canvas (Bottom-Left)",
    style=Styles.DarkBold.patch(text_size=12.0),
)

# Header block representation
rectangle((62, 42.5), width=106, height=7.5, style=Styles.PrimaryNeutral.patch(shape_r=1.2))
text((62, 42.5), "::: block xy=(80, 40) width=1760 height=60  ->  # Slide Heading Title", style=Styles.PrimaryBold.patch(text_size=10.2))

# Page number block
rectangle((130, 42.5), width=26, height=7.5, style=Styles.Neutral.patch(shape_r=1.2))
text((130, 42.5), "(1700, 1010)\nPage 3 / 12", style=Styles.DarkBold.patch(text_size=9.5))

# Left Narrative Column
rectangle((36, 22), width=54, height=27, style=Styles.Neutral.patch(shape_r=1.8))
phosphor.list_bullets((15, 30.5), width=4.5, style=Styles.PrimaryBold)
text((38, 30.5), "Left Narrative Block", style=Styles.DarkBold.patch(text_size=11.0))
text(
    (36, 19),
    "::: block xy=(80, 140) width=740 height=840\n• Concise Markdown bullets\n• Key architectural takeaways",
    style=Styles.Dark.patch(text_size=10.0),
)

# Right Diagram Column
rectangle((106, 22), width=74, height=27, style=Styles.PrimaryFlat.patch(shape_r=1.8))
phosphor.presentation_chart((76, 30.5), width=4.8, style=Styles.WhiteBold)
text((108, 30.5), "Right Vector Diagram Block", style=Styles.WhiteBold.patch(text_size=11.0))
text(
    (106, 19),
    "::: block xy=(860, 140) width=980 height=840\nsetup(width=98, height=84) -> file=arch.svg\nAspect Ratio 98:84 matches 980x840px!",
    style=Styles.White.patch(text_size=10.0),
)

save()
```

### 1.1. Golden Rule: Match Canvas Aspect Ratio to Block Dimensions
Always set `setup(width=W, height=H)` proportional to the enclosing `::: block xy=(x, y) width=W height=H` pixel size (typically dividing pixel dimensions by `10`):

| Enclosing `::: block` Dimensions | Recommended `setup(width, height)` | Aspect Ratio |
| :--- | :--- | :--- |
| `width=1020 height=840` *(Right diagram column)* | `setup(width=102, height=84)` | `102 : 84` |
| `width=980 height=840` *(Standard right diagram column)* | `setup(width=98, height=84)` | `98 : 84` |
| `width=960 height=840` *(Half-width diagram column)* | `setup(width=96, height=84)` | `8 : 7` |
| `width=1760 height=840` *(Full-width content area)* | `setup(width=176, height=84)` | `176 : 84` |
| `width=980 height=1080` *(Right half full-bleed)* | `setup(width=98, height=108)` | `98 : 108` |
| `width=1920 height=1080` *(Full-canvas hero slide)* | `setup(width=192, height=108)` | `16 : 9` |

Matching the aspect ratio prevents unwanted horizontal or vertical letterboxing inside the block container.

---

## 2. Slide Project Structure (`slide_src/`)

Scaffold a new presentation project (single-locale or multi-locale `-l en,ja`) with `uv run drawlib init project slide [target] [-l <lang[,lang...]>] [-s <style>]`:

```text
slide_src/
├── drawlib.toml           # [MANDATORY] Project manifest (type = "slide" + [i18n])
├── en/                    # Locale slide directory (e.g. en/, ja/)
│   ├── 01_title.md        # Slide 1: Title / Cover slide
│   ├── 02_agenda.md       # Slide 2: Agenda / Roadmap
│   ├── 03_architecture.md # Slide 3: Cloud / System Architecture
│   └── 04_workflow.md     # Slide 4: Animated CI/CD Pipeline
├── _assets/               # Static images/logos copied to output _assets/
├── styles.py              # Deck-wide Drawlib Style / Color overrides (optional <lang>/styles.py)
├── utils.py               # Reusable Python slide helpers (e.g. draw_page_number)
├── style.css              # Presentation theme & typography stylesheet
├── slide.js               # Interactive web presentation & Presenter View engine
├── build.sh               # Master build script (HTML + PDF + Images)
├── build_html.sh          # Compile HTML slide deck (slide_html/)
├── build_pdf.sh           # Export 1920×1080 vector PDF (slide_en.pdf)
├── build_pptx.sh          # Export editable 16:9 MS PowerPoint on demand (slide_en.pptx)
├── build_image.sh         # Extract standalone slide diagram assets (slide_images/)
└── serve.sh               # Local preview server (drawlib serve)
```

- **Unified `<src_dir>/<lang>/` Discovery & Chapter Subdirectories**: Every `slide` project declares `[i18n]` in `drawlib.toml` and places slide Markdown inside `slide_src/<lang>/` (even single-language decks such as `-l en` -> `slide_src/en/`). All `.md` / `.markdown` files inside `slide_src/<lang>/` and any nested chapter subdirectories (e.g., `en/00_opening/01_title.md`, `en/01_why_drawlib/01_section.md`) are discovered recursively and compiled in sorted relative-path order. Slides inside `<lang>/` and nested subdirectories automatically inherit root `styles.py`, `utils.py`, and `_assets/` (with optional per-locale `<lang>/styles.py` & `<lang>/utils.py` overrides).
- **Excluding Non-Slide Documents (`_` Prefix & Special Files)**:
  - **Underscore (`_`) Prefix Rule**: Any Markdown file or subdirectory whose name starts with `_` (e.g., `_CONTENTS_PLANNING.md`, `_notes.md`, `_drafts/`) is automatically excluded from slide compilation. Always prefix planning documents, outlines, or WIP drafts inside `slide_src/` or `slide_src/<lang>/` with `_` so they are never rendered as slides.
  - **Special Excluded Files**: `README.md` (`readme.markdown`) is automatically excluded, while `navbar.md` is forbidden inside `slide` locale directories (`navbar.md` belongs exclusively to `site` projects).
- **Pure Markdown & Zero Frontmatter**: Do not add YAML frontmatter (`---`) at the top of slide files. Every visual element on a slide is placed inside one or more `::: block` containers.
- **Relative Paths Only (No Absolute Paths or file:// URLs)**: All markdown links, Markdown image references (`![logo](../_assets/logo.png)` from `en/*.md` or `../../_assets/logo.png` from `en/00_opening/*.md`), and diagram asset references (`image("_assets/logo.png")` inside Python ````drawlib```` blocks, which walks up ancestor folders automatically) must use relative paths. Never write machine-specific absolute paths (`/usr/...`, `/home/...`, `C:\...`) or `file://` URLs in slide source files.
- **Math Equations (KaTeX)**: Inline (`$...$`) and display (`$$...$$`, ```` ```math ````) LaTeX formulas render automatically in HTML and PDF decks via bundled KaTeX (while `.pptx` exports preserve plain LaTeX text cleanly).

---

## 3. Stage Container Block Syntax (`::: block`)

Use `::: block` with Python keyword-argument style (`key=value`) to place Markdown text, tables, images, or ````drawlib```` diagrams at exact pixel coordinates on the 1920×1080 stage:

````markdown
::: block xy=(x, y) width=W height=H [options...]
<Markdown content or ```drawlib code fence>
:::
````

### 3.1. Default Coordinates
If `xy`, `width`, or `height` are omitted, `::: block` defaults to the standard full content area:
- Default `xy`: `(80, 140)`
- Default `width` and `height`: `width=1760 height=840`

### 3.2. Complete Container Options Reference

| Option Key | Syntax Examples | Compiled CSS / Behavior |
| :--- | :--- | :--- |
| **Position (`xy`)** | `xy=(80, 140)`, `xy=(0, 0)` | `position: absolute; left: 80px; top: 140px;` |
| **Dimensions (`width`, `height`)** | `width=740 height=840`, `width=1920 height=1080` | `width: 740px; height: 840px;` |
| **Font Size (`font_size`)** | `font_size=22px`, `font_size=1.2rem`, `font_size=18` | `font-size: 22px;` (bare numbers auto-append `px`). |
| **Compact Density (`compact`)** | `compact=true` | Adds `.compact` class to `<div class="slide-block compact">` for tighter line-height and smaller list/heading margins. |
| **Text Alignment (`align`)** | `align=left`, `align=center`, `align=right` | `text-align: center;` |
| **Layer Depth (`z_index`)** | `z_index=5`, `z_index=10` | `z-index: 5;` — controls foreground/background stacking when blocks overlap. |
| **Custom CSS Class (`class`)** | `class="card highlight"`, `class=card` | Appends custom CSS classes to the container `<div>`. |
| **Inline CSS Style (`style`)** | `style="background: #f8fafc; border-radius: 12px"` | Appends custom inline CSS rules to the container `<div>`. |

---

## 4. Standard 1920×1080 Stage Layout Templates

### 4.1. Standard Slide Anatomy (Header, Page Number, Footer)
Most content slides share three consistent structural blocks around the main content zone (`Y: 140` to `980`):

````markdown
::: block xy=(1700, 1010) width=140 height=30
```drawlib file=page.svg
import utils
utils.draw_page_number()
```
:::

::: block xy=(80, 40) width=1760 height=60
# Slide Heading Title
:::

<!-- Main Content Blocks Here (Y: 140 .. 980) -->

::: block xy=(80, 1010) width=820 height=30 font_size=14px
*Deck Footer / Presentation Title*
:::
````

### 4.2. Template A: Title / Cover Slide (`en/01_title.md`)
````markdown
::: block xy=(160, 240) width=1160 height=600
# Presentation Title
## Subtitle or Core Value Proposition

Brief one-line summary of the presentation topic

---

**Speaker Name** | Role / Organization  
*October 2026*
:::

::: block xy=(1360, 260) width=400 height=480
![Hero Logo](../_assets/logo.png)
:::
````

### 4.3. Template B: Two-Column Split (Narrative Left + Diagram Right)
The workhorse layout for technical presentations: left column (`W: 700–760px`) for concise bullet points, right column (`W: 960–1020px`) for a vector diagram.

````markdown
::: block xy=(80, 40) width=1760 height=60
# Cloud Microservices Topology
:::

::: block xy=(80, 140) width=740 height=840
## Key Architectural Decisions

- **API Gateway**: Centralized TLS termination and rate limiting
- **Service Mesh**: mTLS zero-trust east-west communication
- **Event Streaming**: Asynchronous decoupling via Pub/Sub
:::

::: block xy=(860, 140) width=980 height=840
```drawlib file=arch_topology.svg
from drawlib.canvas import clear, save, setup
from drawlib.shapes import rectangle
from drawlib.styles import Styles

clear()
setup(width=98, height=84)
rectangle((49, 42), width=80, height=60, style=Styles.Neutral, text="Architecture Diagram")
save()
```
:::
````

### 4.4. Template C: Half-Stage Full-Bleed Stack (`z_index` Layering)
Extend a diagram across the entire vertical height (`Y: 0` to `1080`) on the right side while keeping text on the left:

````markdown
::: block xy=(80, 40) width=820 height=60
# Full-Bleed Stage Architecture
:::

::: block xy=(80, 160) width=780 height=800 font_size=22px
## Spatial Freedom with `z_index` Layers
- Left column stays inside standard margins (`X: 80..860`)
- Right diagram bleeds from `Y: 0` to `Y: 1080` (`xy=(940, 0) width=980 height=1080 z_index=5`)
:::

::: block xy=(940, 0) width=980 height=1080 z_index=5
```drawlib file=bleed_stack.svg
from drawlib.canvas import clear, save, setup
from drawlib.shapes import rectangle
from drawlib.styles import Styles

clear()
setup(width=98, height=108)
rectangle((49, 54), width=90, height=100, style=Styles.MutedDashed)
save()
```
:::
````

### 4.5. Template D: Full-Canvas Hero Slide (`xy=(0, 0) width=1920 height=1080`)
Use a single `xy=(0, 0) width=1920 height=1080` block with `setup(width=192, height=108)` to draw the entire slide as a pure 16:9 vector canvas ("一枚絵"):

````markdown
::: block xy=(1700, 1010) width=140 height=30 z_index=10
```drawlib file=page.svg
import utils
utils.draw_page_number()
```
:::

::: block xy=(0, 0) width=1920 height=1080
```drawlib file=full_hero_canvas.svg
from drawlib.canvas import clear, save, setup
from drawlib.shapes import rectangle
from drawlib.styles import Styles

clear()
setup(width=192, height=108)
rectangle((96, 54), width=192, height=108, style=Styles.WhiteFlat)
rectangle((96, 90), width=172, height=14, style=Styles.PrimaryFlat,
          text="FULL CANVAS HERO STAGE", text_style=Styles.WhiteBold)
save()
```
:::
````

---

## 5. Embedding `drawlib` Diagrams, SVG Fonts & Interactive Animations

### 5.1. Default Inline Vector SVG & Automatic Font Bundling
In slide projects, ````drawlib```` blocks default to **inline SVG** (`file=<name>.svg`):
- The compiled `<svg>` is embedded directly into `<div class="slide-svg-container">`, giving crisp vector scaling at any screen resolution and making all diagram labels searchable with `Ctrl+F`.
- **Automatic SVG Font & Font-Icon Bundling**:
   - Whenever a slide SVG diagram uses Drawlib fonts (`Font`, `FontRoboto`, `FontSourceCode`, CJK fonts, etc.) or font icons (`phosphor`, `font_icon`), Drawlib automatically embeds font metadata, copies the required `.ttf` / `.otf` files into `_assets/fonts/`, and injects `@font-face` rules into the compiled `style.css`.
   - Both browser viewing (`index.html`) and headless Chromium PDF export (`build_pdf.sh`) render custom fonts and Phosphor icons identically without requiring system-installed fonts.

### 5.2. Interactive `<canvas>` Animations & Static Export Frame (`anim_trigger`, `anim_loop`, `anim_pause`, `static_frame`)
When a ````drawlib```` block outputs an animated image (**`.png` APNG recommended and default**, or `.apng` / `.webp`), Drawlib embeds its Base64 payload (`data-base64`) into an interactive `<canvas class="drawlib-anim-canvas">` player so it works seamlessly both over HTTP and when opened directly via `file://`. Control playback and static PDF/PPTX/print frame extraction directly from the code fence attributes:

| Fence Attribute | Values | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `anim_trigger=<mode>` | `auto` \| `click` | `auto` | `click` holds playback at Frame 0 (`READY` badge) until the user clicks the diagram, presses `A`, or clicks **Play Animation** in Presenter View. |
| `anim_loop=<mode>` | `infinite` \| `once` | `infinite` | `once` stops at the final frame (`ENDED` badge); clicking again or pressing `A` resets to Frame 0 (`READY` state). |
| `anim_pause=<steps>` | Tuple of 0-based indices or `start-end` loop ranges (e.g. `anim_pause=(2, 4)` or `anim_pause=(0-3, 4-7)`) | *(none)* | Single indices (`2`) pause statically at that frame (`PAUSED` badge); hyphenated ranges (`0-3`) continuously loop frames `0..3` (`LOOPING`) until click or `A` immediately jumps to `end + 1` (`4`). |
| `static_frame=<spec>` | `first` \| `last` \| `<int>` (0-based or negative) | `last` (or CLI `--static-frame`) | Per-block static frame override extracted when exporting to PDF (`drawlib build pdf`), PowerPoint (`drawlib build pptx`), or browser print (`Ctrl+P` / `Cmd+P`). |

#### Interactive Animation Example in a Slide:
````markdown
::: block xy=(880, 140) width=960 height=840
```drawlib file=workflow_pipeline.png anim_trigger=click anim_loop=once anim_pause=(2, 4)
from drawlib.anim import Animation
from drawlib.canvas import clear, save, setup
from drawlib.shapes import rectangle
from drawlib.styles import Styles

clear()
setup(width=96, height=84)
anim = Animation(fps=1.0, loop=0)

steps = ["1. Git Push", "2. Detect Diff", "3. Cache Check", "4. Build HTML", "5. Deploy"]
for active_idx in range(len(steps)):
    with anim.frame(duration=0.9):
        for i, label in enumerate(steps):
            st = Styles.AccentFlat if i == active_idx else Styles.Neutral
            txt = Styles.WhiteBold if i == active_idx else Styles.Dark
            rectangle((48, 70 - i * 14), width=60, height=10, style=st, text=label, text_style=txt)
save()
```
:::
````

---

## 6. Speaker Notes (`::: note`) & Dual-Window Presenter View

### 6.1. Authoring Speaker Notes (`::: note`)
Add speaker notes anywhere inside a slide Markdown file using `::: note`. Notes are stripped from the visible slide stage and compiled into `<aside class="slide-notes" hidden>` for Presenter View:

````markdown
::: note
- Emphasize that **SQLite hash caching** restores unchanged diagrams in **< 1ms**.
- Press `A` or click **Play Animation** to step through the pipeline animation, which pauses at Frame 2 and Frame 4.
:::
````
*(If a slide contains multiple `::: note` blocks, they are automatically joined with a blank line `\n\n`.)*

### 6.2. Dual-Window Presenter View (`?presenter=1`)
Press `P` or `S` (or click the `🗒` button in the bottom-right slide controls) to launch the synchronized **Presenter View** window:
- **Real-Time Dual-Window Sync**: Synchronized with the main audience window via `BroadcastChannel` and `postMessage`.
- **2-Column Presenter Workspace**:
  - **Left Column**: Scrollable vertical strip of live 16:9 slide thumbnails for instant jumping.
  - **Right Column**:
    - **Top**: Current slide 16:9 live preview.
    - **Middle Control Bar**: `◀ Prev`, `Next ▶`, **`▶ Play Animation` / `⏸ Pause` / `▶ Resume` / `↺ Replay` button** (automatically synced with `<canvas>` animations on the main screen; disabled when the current slide has no animations), and an elapsed presentation timer (`Click to pause/resume`, `Double-click to reset`).
    - **Bottom**: Formatted Speaker Notes panel with `A-` / `A+` font-size buttons.

### 6.3. Keyboard Shortcuts (`slide.js`)
| Key | Action | Description |
| :--- | :--- | :--- |
| `Right Arrow` / `Space` / `PageDown` | Next Slide | Advance to the next slide. |
| `Left Arrow` / `PageUp` | Previous Slide | Return to the previous slide. |
| `Home` / `End` | First / Last Slide | Jump to the first or last slide in the deck. |
| `A` | Trigger Animation | Play, pause, resume, or replay `<canvas>` animations on the active slide. |
| `P` / `S` | Presenter View | Open synchronized dual-window Presenter View (`?presenter=1`). |
| `O` / `Esc` | Overview Grid | Toggle the thumbnail overview grid of all slides. |
| `F` | Fullscreen | Toggle browser fullscreen mode. |

---

## 7. Reusable Deck Helpers (`utils.py`), Vector PDF & MS PowerPoint Export

### 7.1. Built-In Slide Helpers (`drawlib.slide`) & Custom Macros (`utils.py`)
Use `from drawlib.slide import draw_page_number, draw_section_header` for standard slide page numbers and full-bleed chapter covers (`01_section.md`). In addition, `slide_src/` is automatically added to Python's import path so any ````drawlib```` block can `import utils` (or `from drawlib.utils import ...`) for deck-specific helper functions (such as `service_card()`, `connect()`, or custom layouts).

### 7.2. Building HTML & Zero-Config 1920×1080 Vector PDF (`slide_<lang>.pdf`)
`playwright` is included as a standard dependency of Drawlib, and `chromium-headless-shell` downloads automatically on the first `drawlib build pdf` or `drawlib build pptx` run—no optional extra or manual browser installation is required:

```bash
# Run full slide build (HTML + PDF + Images):
./slide_src/build.sh

# Or run individual CLI commands (passing -o slide.pdf emits slide_<lang>.pdf per locale):
uv run drawlib build slide slide_src/ -o slide_html/ -s slide_src/styles.py -u slide_src/utils.py
uv run drawlib build pdf slide_src/ -o slide.pdf --static-frame last -s slide_src/styles.py -u slide_src/utils.py
uv run drawlib serve slide_html/
```

- **Deck Title & PDF Internal Metadata (`/Title`)**: The HTML `<title>`, PDF internal document metadata (`/Title`), and `.pptx` core title resolve in priority order: CLI `--title` -> `drawlib.toml` `[project].title` -> first slide (`01_title.md`) `# H1` heading -> `"Drawlib Slide"`.
- **Offline / Air-Gapped / CI Environments**: Pre-download headless Chromium ahead of time via `uv run drawlib cache download --browser` (or `--all` to cache all fonts, icons, maps, and headless Chromium together).
- **Minimal Linux Containers**: On minimal container images (such as `python:3.12-slim`) lacking OS shared libraries (`libnss3`, `libgbm1`, etc.), install system dependencies once via `uv run playwright install-deps chromium` (or `uv run playwright install --with-deps --only-shell chromium`).

### 7.3. On-Demand Editable 16:9 MS PowerPoint (`slide_<lang>.pptx`) Export
While the scaffolded `slide_src/build.sh` compiles HTML, PDF, and standalone images by default, `drawlib init project slide` also scaffolds an executable `./slide_src/build_pptx.sh` script (`python-pptx` is installed out of the box) so any `slide` project can be exported on demand to native editable 16:9 (`960×540 pt`) PowerPoint presentations (`slide_<lang>.pptx` for every locale in `[i18n].langs`) via script, CLI, or Python.

Drawlib renders and measures the `1920×1080` slide DOM via headless Chromium and translates it into native editable PowerPoint shapes (`::: block` cards including `rgba` alpha fills/borders, text boxes, bullet/numbered lists, tables, syntax-highlighted code blocks, and `::: note` speaker notes), while ````drawlib```` diagrams are embedded as crisp high-DPI static PNGs (`dpi=240`, `static_frame="last"` by default; individual blocks can also set `static_frame=first|last|<int>` on their code fence):

```bash
# Pre-scaffolded executable script (+x permissions already set by drawlib init project slide):
./slide_src/build_pptx.sh

# Or direct CLI export (emits slide_<lang>.pptx):
uv run drawlib build pptx slide_src/ -o slide.pptx -s slide_src/styles.py -u slide_src/utils.py

# Customize theme preset, deck title, raster DPI, or static animation frame ("first" | "last" | <int>):
uv run drawlib build pptx slide_src/ -o slide.pptx \
  -t dark --title "Architecture Review" --dpi 240 --static-frame last \
  -s slide_src/styles.py -u slide_src/utils.py --timestamp
```

Or programmatically from Python (`drawlib.slide.build_pptx` or `drawlib.tools.build_pptx`):

```python
from drawlib.slide import build_pptx

default_pptx_path = build_pptx(
    "slide_src/",
    "slide.pptx",  # Emits slide_en.pptx (and slide_ja.pptx if langs = ["en", "ja"])
    title="Architecture Review",
    theme=None,
    dpi=240,
    static_frame="last",
    styles_path="slide_src/styles.py",
    utils_path="slide_src/utils.py",
)
```

---

## 8. Autonomous 3-Stage Review Checklist for `slide` Projects

1. **Stage 1 — Coordinate & Aspect Ratio Audit**:
   - `::: block xy=(x, y) width=W height=H` uses **top-left `(0, 0)`** in `1920×1080` pixels (`Y=40` is top header; `Y=1010` is bottom footer).
   - `setup(width=W, height=H)` inside ````drawlib```` uses **bottom-left `(0, 0)`** (`Y=H` is top; `Y=0` is bottom).
   - Always begin each slide ````drawlib```` block with `clear()` followed by `setup(width=..., height=...)` matching the enclosing `::: block` `width` and `height` aspect ratio.
   - Use `file=<name>.svg` for static diagrams and `file=<name>.png` (or `.webp`) when using `Animation()`.
   - **Relative Paths Only**: Verify that all markdown links, Markdown image elements (`![logo](../_assets/logo.png)`), and script asset paths (`image("_assets/logo.png")`) use relative paths. Never use absolute paths or `file://` URLs.
2. **Stage 2 — Grid Preview (`drawlib show ... -g` + `view_file`)**:
   - Export complex slide diagrams (`uv run drawlib show slide_src/en/03_architecture.md ... -g -o .drawlib/scratch/preview.png`) and inspect via `view_file` to ensure zero text collisions, `50%+` neutral balance, and clean perimeter margins.
3. **Stage 3 — Full Slide Stage / PDF Verification (`view_file`)**:
   - Run `./slide_src/build.sh` and inspect `slide_en.pdf` (or `1920×1080` browser screenshots of `slide_html/en/index.html`) via `view_file` to verify that text and diagrams do not overflow or collide across `::: block` boundaries.
4. **Parallel Multi-Agent Slide Delegation (For Multi-Slide Decks)**:
   Because every slide in `slide_src/<lang>/` is an independent Markdown file (`01_title.md`, `02_agenda.md`, `03_architecture.md`, or grouped into section directories), **distribute slide authoring across parallel subagents**:
   - **Phase 1 (Parent)**: Scaffold `slide_src/` (`drawlib init project slide`), configure `drawlib.toml`, `styles.py`, and `utils.py`, and define the slide deck story arc and numbered filenames first.
   - **Phase 2 (Parallel Subagents)**: Assign disjoint slide files (or section folders) under `slide_src/<lang>/` to each subagent. Each subagent authors its slides (`::: block` stage + `::: note` speaker script) and runs Stage 1 & Stage 2 grid previews using **unique scratch filenames** (`-o .drawlib/scratch/<slide>_<block>_grid.png`).
   - **Phase 3 (Parent)**: Once all subagents complete their slides, run `./slide_src/build.sh` once and inspect the compiled `slide_<lang>.pdf` / `slide_html/<lang>/index.html` in Stage 3.

---

## 9. Unified Locale Layout & Multi-Language (`i18n`) Slide Decks (`drawlib.toml`)

Every `slide` project uses `<target>_src/<lang>/` and `[i18n]` in `drawlib.toml` (no `[project].lang`). Scaffold a bilingual or multilingual presentation deck directly with comma-separated locales (`-l en,ja`), or add `<new_lang>/` to an existing deck later with zero `git mv` file moves:

```bash
uv run drawlib init project slide pitch -l en,ja -s google
```

```toml
[project]
name = "pitch"
type = "slide"
style = "google"

[i18n]
default_lang = "en"
langs = ["en", "ja"]

[i18n.labels]
en = "English"
ja = "日本語"

[i18n.descriptions]
en = "16:9 architecture presentation deck."
ja = "16:9 アーキテクチャプレゼンテーションスライド。"

[seo]
site_url = "https://slide.example.com/pitch"
og_image = "_assets/ogp.png"
```

- **Symmetric Locale Slide Trees & Parity Checks (`slide_src/<lang>/`)**:
  - Every locale directory (`en/`, `ja/`, ...) must contain the exact same relative set of slide Markdown files (`01_title.md`, `02_agenda.md`, ...), and `navbar.md` is prohibited.
  - Speaker notes (`::: note ... :::`) are stripped before Markdown skeleton comparison so presenters can freely customize spoken scripts per language while keeping visual stage structure (`H1`–`H3`, `MarkdownText`, `DrawlibBlock`, `CodeBlock`) in parity.
  - Shared language-neutral ````drawlib```` diagrams (`file=arch.svg`) must have identical code across locales and are rendered **once** into shared `slide_html/images/<slide_stem>/`; intentionally localized diagrams use `file=<stem>_<lang>.svg` (with optional per-locale `slide_src/<lang>/styles.py` & `<lang>/utils.py` overrides).
- **Synchronized Multi-Locale Outputs**:
  - **HTML (`pitch_html/`)**: Generates per-locale `<lang>/index.html` and localized `<lang>/style.css` (with bundled `@font-face` SVG fonts), shared `images/`, `_assets/`, and `slide.js`, plus a root `pitch_html/index.html` redirector that preserves `?presenter=1` and `#N` slide hashes (and embeds full Open Graph / Twitter Card metadata + optional `sitemap.xml`, `robots.txt`, and `llms.txt` slide index when `[seo]` is configured).
  - **Interactive Slide Language Switcher**: When `len(langs) >= 2`, `.slide-controls` displays a `.lang-switcher` dropdown that switches locales while preserving the active `#N` slide hash (automatically omitted when `len(langs) == 1` and hidden in `@media print`).
  - **Vector PDF & PowerPoint (`pitch_<lang>.pdf` / `pitch_<lang>.pptx`)**: `drawlib build pdf` and `drawlib build pptx` emit one 16:9 vector PDF and/or `.pptx` per locale (`pitch_en.pdf`, `pitch_ja.pdf`, `pitch_en.pptx`, `pitch_ja.pptx`).
