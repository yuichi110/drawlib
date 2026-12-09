# Sharing Jupyter Notebooks via Google Drive & Colab (`rclone`)

When you cannot publish notebooks to a public GitHub repository—such as client engagements, confidential deliverables, or internal team workshops—combine Drawlib's **`.ipynb`-only build (`drawlib build jupyter`)** with **`rclone`** to publish self-contained notebooks straight to a shared **Google Drive** folder that recipients open and run directly in **Google Colab**.

```drawlib code=fold align=center file=jupyter_gdrive_colab_pipeline.png caption="End-to-End Private Notebook Publishing Pipeline: Git Source -> drawlib build -> rclone copy (Colab MIME Type) -> Google Drive -> Google Colab"
from drawlib.canvas import save, setup
from drawlib.icons import ai, code as code_icons, phosphor, workspace
from drawlib.lines import line
from drawlib.shapes import circle, rectangle
from drawlib.styles import Styles
from drawlib.text import text

setup(width=148, height=62)

# Outer workflow container
rectangle((74, 35.5), width=142, height=45, style=Styles.MutedDashed.patch(shape_r=2.0))
text(
    (74, 54.0),
    "Illustrated Notebook as Code: Git Markdown -> Drawlib -> rclone -> Google Drive -> Colab",
    style=Styles.DarkBold.patch(text_size=10.8),
)

# Stage 1: Git Source
rectangle((18.8, 33.0), width=22.8, height=34.0, style=Styles.Neutral.patch(shape_r=1.8))
phosphor.git_branch((18.8, 43.2), width=4.8, style=Styles.PrimaryBold)
text((18.8, 36.0), "1. Git Source", style=Styles.DarkBold.patch(text_size=10.4))
text(
    (18.8, 24.4),
    "jupyter_src/<lang>/\n• Pure Markdown\n• drawlib code\n• Git SSOT",
    style=Styles.Dark.patch(text_size=9.5),
)

line((30.4, 33.0), (34.8, 33.0), arrow_head="->", style=Styles.DarkBold)

# Stage 2: drawlib build jupyter (.ipynb only — Focal Hero)
rectangle((46.4, 33.0), width=22.8, height=34.0, style=Styles.PrimaryFlat.patch(shape_r=1.8))
circle((46.4, 43.2), radius=3.5, style=Styles.White.patch(shape_line_width=0))
ai.jupyter((46.4, 43.2), width=4.6, style=Styles.Neutral)
text((46.4, 36.0), "2. drawlib build", style=Styles.WhiteBold.patch(text_size=10.4))
text(
    (46.4, 24.4),
    "build jupyter\n• Base64 diagrams\n• Clean .ipynb\n• Zero local HTML",
    style=Styles.White.patch(text_size=9.5),
)

line((58.0, 33.0), (62.4, 33.0), arrow_head="->", style=Styles.DarkBold)

# Stage 3: rclone copy
rectangle((74.0, 33.0), width=22.8, height=34.0, style=Styles.PrimaryNeutral.patch(shape_r=1.8))
phosphor.arrows_clockwise((74.0, 43.2), width=4.8, style=Styles.PrimaryBold)
text((74.0, 36.0), "3. rclone copy", style=Styles.DarkBold.patch(text_size=10.4))
text(
    (74.0, 24.4),
    "-M metadata-set\n• Colab MIME type\n• Preserves IDs\n• Non-destructive",
    style=Styles.Dark.patch(text_size=9.5),
)

line((85.6, 33.0), (90.0, 33.0), arrow_head="->", style=Styles.DarkBold)

# Stage 4: Google Drive
rectangle((101.6, 33.0), width=22.8, height=34.0, style=Styles.SecondaryNeutral.patch(shape_r=1.8))
workspace.google_drive((101.6, 43.2), width=4.8, style=Styles.Neutral)
text((101.6, 36.0), "4. Google Drive", style=Styles.DarkBold.patch(text_size=10.4))
text(
    (101.6, 24.4),
    "Shared Folder\n• Viewer role\n• Clean .ipynb\n• Always updated",
    style=Styles.Dark.patch(text_size=9.5),
)

line((113.2, 33.0), (117.6, 33.0), arrow_head="->", style=Styles.DarkBold)

# Stage 5: Google Colab
rectangle((129.2, 33.0), width=22.8, height=34.0, style=Styles.Neutral.patch(shape_r=1.8))
code_icons.colab((129.2, 43.2), width=4.8, style=Styles.Neutral)
text((129.2, 36.0), "5. Colab", style=Styles.DarkBold.patch(text_size=10.4))
text(
    (129.2, 24.4),
    "Run in Cloud\n• Colab Drive app\n• No local Python\n• Interactive",
    style=Styles.Dark.patch(text_size=9.5),
)

# Bottom key-guarantees ribbon
rectangle(
    (74, 6.0),
    width=142,
    height=6.8,
    style=Styles.Neutral.patch(shape_r=1.4),
    text="Illustration as Code   •   Self-Contained Base64 Diagrams   •   No Local Python Setup for Recipients",
    text_style=Styles.DarkBold.patch(text_size=9.8),
)

save()
```

---

## 1. Overview & Why This Workflow Works

> **Note — Why Google Drive Instead of OneDrive or Other Cloud Storage?**
> - **Google Drive + Google Colab**: Deeply integrated with Google Colaboratory (a free, browser-based Jupyter SaaS). Once a recipient has the **Google Colaboratory app connected (installed) in their Google Drive** (a one-time browser step), they can open any shared `.ipynb` directly via **Open with → Google Colaboratory** and run code immediately with **zero local Python or VS Code installation**.
> - **Microsoft OneDrive / SharePoint & Generic Cloud Storage**: Essentially serve merely as static file repositories. Recipients must either set up a local Python / VS Code environment on their PC or manually download and re-upload the `.ipynb` file to a separate execution environment.
>
> Therefore, this guide focuses specifically on the **Google Drive + Google Colab** pairing to achieve a browser-based interactive notebook publishing workflow without local Python setup.

In enterprise consulting, customer workshops, and internal engineering onboarding, publishing `.ipynb` notebooks to a public GitHub repository is often impossible due to confidentiality or network policies. Pairing Drawlib's `jupyter` project with `rclone` and Google Drive solves this cleanly across macOS, Linux, Windows, and CI/CD pipelines—without brittle OS-dependent FUSE mounts.

- **Clean `.ipynb`-Only Output (`drawlib build jupyter`) + Client Report PDF (`drawlib build pdf`)**: Drawlib separates `drawlib build jupyter` (outputs **only** `jupyter_jupyter/<lang>/**/*.ipynb` with zero HTML, CSS, or external `images/` files) from `drawlib build html` (2-column HTML preview bundled with `.ipynb` in `jupyter_html/`), `drawlib build pdf` (merged A4 client-shareable report PDF `jupyter_<lang>.pdf` with auto Page 1 Agenda and page breaks), and `drawlib build image` (extracts standalone PNGs into `jupyter_images/`). For Google Drive sharing, run `build_jupyter.sh` so the notebook sync folder stays 100% `.ipynb`-only—and optionally attach `build_pdf.sh`'s `jupyter_<lang>.pdf` for non-technical stakeholders who want to read the report without opening Colab.
- **100% Self-Contained Single-File Notebooks**: Every `cell=markdown` ```` ```drawlib ```` diagram and local Markdown image (`_assets/...`) is embedded directly into the `.ipynb` JSON as an inline **Base64 Data URI** (`<img src="data:image/...;base64,..." />`), so diagrams display immediately in Google Colab with zero external hosting or broken image links.
- **Zero Drawlib Runtime Dependency for Recipients**: With `drawlib_cell_mode = "markdown"` (the default), Drawlib is used strictly at authoring/build time to render architectural diagrams, while the executable Python cells recipients run in Colab can use pure Python, Pandas, PyTorch, or cloud SDKs with no `pip install drawlib` required.
- **Stable Google Drive Share Links (`rclone copy`)**: Overwriting an existing `.ipynb` with `rclone copy` updates the file contents in place while **preserving its Google Drive File ID**, so bookmarks and shared URLs sent to clients never break when you publish updates.

> **Tip — Live Showcase Folder on Google Drive:**
> Here is a real-world shared folder synced and hosted via the exact workflow documented in this guide. Open the link to test opening and running notebooks directly in Google Colaboratory (requires Google Colaboratory to be connected in your Google Drive):
> - **FastAPI Getting Started (Google Drive / Colab)**: [Open Google Drive Shared Folder](https://drive.google.com/drive/folders/1dPZ0bikr9EY2VXQX2OCHhL3He9jxX2kH?usp=drive_link)

*(For general `jupyter` project authoring, dual code-block routing, and `setup(..., cwd=True)`, see the [Jupyter & Colab Notebook Project Guide](./project_jupyter.md).)*

---

## 2. Step 1: Install `rclone` & Configure the Google Drive Remote

### 2.1. Install `rclone`

Install [`rclone`](https://rclone.org/) on your workstation (or CI runner):

```bash
# macOS (Homebrew):
brew install rclone

# Linux (official install script):
curl https://rclone.org/install.sh | sudo bash

# Windows (winget):
winget install Rclone.Rclone
# Verify installed version (rclone v1.64+ is recommended for -M --metadata-set Content-Type support):
rclone version
```

### 2.2. Create Dedicated Google Cloud OAuth Credentials (Strongly Recommended)

> **Important — Create Your Own Free OAuth Client ID:**
> `rclone`'s built-in shared `client_id` is scheduled for deprecation in 2026, and heavy global usage frequently causes `403 rateLimitExceeded` errors. We strongly recommend creating your own free OAuth desktop credentials in Google Cloud Console (no billing or credit card required).

1. Open [Google Cloud Console](https://console.cloud.google.com/) and create a project (or select an existing personal or organization project).
2. Navigate to **APIs & Services → Library**, search for **Google Drive API**, and click **Enable**.
3. Configure the consent screen under **Google Auth Platform** (or **OAuth consent screen**):
   - **User Type**: Select **External**, enter an App name (e.g. `rclone-sync`) and contact email, and save.
   - Under **Audience** (or bottom of OAuth consent screen), navigate to **Test users → + ADD USERS** and add the Google account email you will use to authenticate with `rclone` (this is required to prevent `403 Access Blocked` errors during OAuth).
4. Navigate to **Clients** (or **Credentials**) → **Create Client**:
   - Application type: **Desktop app**.
   - Copy the generated **Client ID** and **Client Secret**.

### 2.3. Google Drive Shared Folder & `rclone config` Setup

1. Create a dedicated parent folder on Google Drive (e.g. `rclone-root`), and copy the folder ID from the URL (`https://drive.google.com/drive/folders/<FOLDER_ID>`).
2. Run `rclone config` in your terminal to create an interactive remote (e.g. `gdrive`):

```bash
rclone config
```

| Prompt | Input / Recommended Setting |
| :--- | :--- |
| `n/s/q>` | `n` (New remote) |
| `name>` | `gdrive` (or any custom name) |
| `Storage>` | `drive` (Google Drive) |
| `client_id>` | **Client ID** created in Step 2.2 |
| `client_secret>` | **Client Secret** created in Step 2.2 |
| `scope>` | `1` (Full access all files — required to write into existing shared folders) |
| `service_account_file>` | `<Enter>` (leave blank) |
| `Edit advanced config?` | `n` (Recommended when passing `--drive-root-folder-id="<FOLDER_ID>"` per project via `sync_gdrive.sh` / `.env`, so one `gdrive` remote works across multiple folders. Select `y` and set `root_folder_id>` only if you want to lock this remote permanently to a single folder) |
| `Use web browser to automatically authenticate...` | `y` (Sign in with your Google account. If prompted with *"Google hasn't verified this app"*, click **Advanced** → **Go to rclone (unsafe)** to authorize) |
| `Configure this as a Shared Drive (Team Drive)?` | `n` (Select `y` only if targeting the root of a Google Workspace Shared Drive) |
| `Keep this "gdrive" remote?` | `y` → `q` to quit |

3. Test remote connectivity:

```bash
# Verify connection and directory listing:
rclone lsd gdrive: -v --retries 1 --low-level-retries 1

# List files inside the target Google Drive folder (should exit 0):
rclone lsf gdrive: --drive-root-folder-id="<FOLDER_ID>"
```

**Why `--drive-root-folder-id="<FOLDER_ID>"` is preferred over path names (`gdrive:Client/Notebooks`)**:
- **Rename-proof**: Even if someone renames the folder in Google Drive's web UI, syncing continues without breaking.
- **Scoped safety**: Locks `rclone` strictly inside `<FOLDER_ID>`, preventing accidental uploads to the root of your My Drive.
- **Cross-location portability**: Works cleanly regardless of where the folder sits in your Drive hierarchy.

> **Tip — Duplicate Filenames on Google Drive:** Unlike POSIX filesystems, Google Drive permits multiple files with the exact same name in one folder. If teammates previously uploaded `.ipynb` files manually, run `rclone dedupe gdrive: --drive-root-folder-id="<FOLDER_ID>" --dry-run` once to verify there are no duplicate filenames before automating syncs.

---

## 3. Step 2: Configure the Drawlib `jupyter` Project (`.ipynb`-Only Build)

Scaffold a `jupyter` project (single-locale or multi-locale):

```bash
# Single-locale project (creates jupyter_src/en/ or jupyter_src/ja/):
uv run drawlib init project jupyter -l en -s google

# Or multi-locale bilingual project (creates jupyter_src/en/ and jupyter_src/ja/):
uv run drawlib init project jupyter -l en,ja -s google
```

Configure `jupyter_src/drawlib.toml` for private Google Drive delivery:

```toml
[project]
name = "jupyter"
type = "jupyter"
title = "Client Analytics Playbook"
description = "Interactive Google Colab notebooks delivered via Google Drive."
style = "google"

[i18n]
default_lang = "en"
langs = ["en"]

[jupyter]
# Keep colab_base_url unset (empty) for Google Drive sharing!
# Setting a GitHub URL would inject a broken "Open in Colab" badge pointing outside Drive.
# colab_base_url = ""

drawlib_cell_mode = "markdown"  # Render ```drawlib blocks as embedded Base64 Markdown diagrams
execute = false                 # Set true for local pure-Python AI Dry-Run; false for google.colab-dependent notebooks
```

**Key configuration choices for Google Drive + Colab projects:**
- **Leave `colab_base_url` unset (`""`)**: When `colab_base_url` is set, Drawlib injects an `Open in Colab` badge pointing to that external URL at the top of each `.ipynb`. Leaving it unset avoids confusing or 404 badges inside Drive-hosted notebooks.
- **`execute = true` vs. `execute = false` (and `--dry-run` behavior)**:
  - Use `execute = true` when your Python cells run locally without Colab-only modules so every build verifies zero runtime errors and zero `[Geometry Warning]`.
  - Use `execute = false` when cells import `google.colab` (`userdata`, `auth`, `drive.mount`) or require interactive cloud login. Even with `execute = false`, `drawlib build jupyter` still renders every `cell=markdown` ```` ```drawlib ```` diagram and checks for `[Geometry Warning]`.
  - Note that passing `--dry-run` to `drawlib build jupyter` **forces code cell execution** even when `execute = false`. If you want local `--dry-run` to succeed on Colab notebooks, guard Colab imports cleanly:

```python
import os

try:
    from google.colab import userdata

    API_KEY = userdata.get("MY_API_KEY")
except ImportError:
    API_KEY = os.environ.get("MY_API_KEY", "dry-run-placeholder")
```

- **Declare `!pip install` Explicitly in Every Notebook Page (Even for Colab Pre-Installed Packages)**: In Google Colab, each `.ipynb` file opens in its own isolated VM runtime (installs from Chapter 2 do not carry over to Chapter 3). Always list every non-stdlib third-party library imported by that notebook's code cells in a top `!pip install -q ...` cell—even libraries commonly pre-installed on Colab (e.g. `fastapi`, `httpx`, `pydantic`, `pandas`, `numpy`)—so every notebook runs standalone on both Colab and local Jupyter/VS Code (omit only stdlib and markdown-only `drawlib`).
- **Keep Base64 `.ipynb` Files Compact (`-f webp`)**: For diagram-heavy notebooks, pass `-f webp` to `drawlib build jupyter` to shrink Base64-embedded images significantly while keeping crisp rendering in modern browsers and Google Colab.
- **Single-Locale Flat vs. Multi-Locale Folder Structure**: `drawlib build jupyter` always writes `jupyter_jupyter/<lang>/*.ipynb`. For a single-locale project (e.g., `langs = ["en"]`), point `sync_gdrive.sh` at `jupyter_jupyter/en` so `.ipynb` files sit flat in the Drive shared folder. For multi-locale (`langs = ["en", "ja"]`), point `sync_gdrive.sh` at `jupyter_jupyter` so Google Drive cleanly displays `en/` and `ja/` subfolders.
- **Remove Stale Renamed/Deleted `.ipynb` Files Before Building**: Because `drawlib build jupyter` writes into `jupyter_jupyter/`, deleting or renaming a `.md` source file can leave an old `.ipynb` in the local output folder. Add a safe pre-clean step to `jupyter_src/build_jupyter.sh` (skipping cleanup on `--dry-run` or custom `-o` flags):

```bash
# Inside jupyter_src/build_jupyter.sh (before calling $DRAWLIB_CMD build jupyter):
IS_DRY_RUN=0
HAS_CUSTOM_OUT=0
for arg in "$@"; do
    case "$arg" in
        --dry-run) IS_DRY_RUN=1 ;;
        -o|--output|--output=*) HAS_CUSTOM_OUT=1 ;;
    esac
done
if [ "$IS_DRY_RUN" -eq 0 ] && [ "$HAS_CUSTOM_OUT" -eq 0 ] && [ -d "jupyter_jupyter" ]; then
    rm -rf "jupyter_jupyter"
fi

$DRAWLIB_CMD build jupyter jupyter_src/ -o jupyter_jupyter/ "$@"
```

Keep credentials, folder IDs, and generated `.ipynb` build artifacts out of Git in your repository `.gitignore`:

```text
# Generated notebook build outputs (synced to Google Drive instead of Git)
jupyter_jupyter/
jupyter_html/
jupyter_images/

# Local environment overrides and rclone/GCP credentials — NEVER commit!
.env
.env.local
rclone.conf
*-service-account*.json
```

---

## 4. Step 3: Automate Sync with `sync_gdrive.sh` & `build.sh`

> **Warning — Mandatory Setting on macOS & Linux (`-M --metadata-set Content-Type=application/vnd.google.colaboratory`):**
> When syncing without options on macOS or Linux, `rclone` may upload `.ipynb` files with MIME type `application/octet-stream` or `application/json`. When this happens, Google Drive and Google Colab will not recognize them as native notebooks, causing them to be missing from "Open with" menus and Colab's file picker (`No results`).
> Always pass **`-M --metadata-set Content-Type=application/vnd.google.colaboratory`** (requires `rclone >= 1.64`) so files register with the official Colab MIME type.
> *(Note: If files were already uploaded with incorrect MIME types, re-run with `--ignore-times` to force-update remote metadata.)*

Create `jupyter_src/sync_gdrive.sh` using environment variables so no Google Drive folder IDs are ever hardcoded in Git:

```bash
#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PARENT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PARENT_DIR"

# Load optional local .env (ignored by Git) if present
if [ -f ".env" ]; then
    set -a
    # shellcheck source=/dev/null
    source ".env"
    set +a
fi

RCLONE_REMOTE="${RCLONE_REMOTE:-gdrive}"
GDRIVE_FOLDER_ID="${GDRIVE_FOLDER_ID:-}"
# Single-locale: "jupyter_jupyter/en" (flat in Drive) | Multi-locale: "jupyter_jupyter" (en/ & ja/ folders)
JUPYTER_SRC_DIR="${JUPYTER_SRC_DIR:-jupyter_jupyter/en}"
# Default to non-destructive "copy" (preserves Drive File IDs and never deletes remote files).
# Opt into deletion mirroring explicitly via GDRIVE_SYNC_MODE=sync (always preview with --dry-run first!).
GDRIVE_SYNC_MODE="${GDRIVE_SYNC_MODE:-copy}"

if ! command -v rclone &> /dev/null; then
    echo "Error: rclone is not installed. See https://rclone.org/install/" >&2
    exit 1
fi
if [ -z "$GDRIVE_FOLDER_ID" ]; then
    echo "Error: GDRIVE_FOLDER_ID is not set (export it or define it in .env)." >&2
    exit 1
fi
if [ ! -d "$JUPYTER_SRC_DIR" ]; then
    echo "Error: Source directory '$JUPYTER_SRC_DIR' does not exist. Run ./jupyter_src/build_jupyter.sh first." >&2
    exit 1
fi
if [ "$GDRIVE_SYNC_MODE" != "copy" ] && [ "$GDRIVE_SYNC_MODE" != "sync" ]; then
    echo "Error: GDRIVE_SYNC_MODE must be 'copy' or 'sync', got '$GDRIVE_SYNC_MODE'." >&2
    exit 1
fi

echo "Syncing .ipynb notebooks ($GDRIVE_SYNC_MODE): $JUPYTER_SRC_DIR -> ${RCLONE_REMOTE}: (folder=$GDRIVE_FOLDER_ID)"
rclone "$GDRIVE_SYNC_MODE" \
    "$JUPYTER_SRC_DIR" \
    "${RCLONE_REMOTE}:" \
    --drive-root-folder-id="${GDRIVE_FOLDER_ID}" \
    --include "*.ipynb" \
    -M --metadata-set Content-Type=application/vnd.google.colaboratory \
    --stats-one-line \
    -v \
    "$@"
```

> **Why Keep `--include "*.ipynb"` Even With `.ipynb`-Only Builds?**
> Even though `drawlib build jupyter` already outputs exclusively `.ipynb` files locally, keeping `--include "*.ipynb"` acts as a **critical safety guardrail on Google Drive**: if you ever run `GDRIVE_SYNC_MODE=sync ./jupyter_src/sync_gdrive.sh` to remove deleted notebooks, `--include "*.ipynb"` ensures `rclone sync` **never deletes** non-notebook files (such as Google Docs notes, Google Sheets, PDFs, or CSV datasets) that teammates or clients have placed in the same shared Drive folder. Always preview destructive syncs first with `GDRIVE_SYNC_MODE=sync ./jupyter_src/sync_gdrive.sh --dry-run`.

Next, customize `jupyter_src/build.sh` so a single `./jupyter_src/build.sh` command compiles `.ipynb` files and automatically syncs to Google Drive—while **consuming `--no-sync`** before forwarding remaining CLI options to `build_jupyter.sh` and safely skipping sync in offline, dry-run, or unconfigured teammate environments:

```bash
#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

SKIP_SYNC="${SKIP_GDRIVE_SYNC:-0}"
IS_DRY_RUN=0
BUILD_ARGS=()

for arg in "$@"; do
    case "$arg" in
        --no-sync)
            SKIP_SYNC=1
            ;;
        --dry-run)
            IS_DRY_RUN=1
            BUILD_ARGS+=("$arg")
            ;;
        *)
            BUILD_ARGS+=("$arg")
            ;;
    esac
done

echo "=== Building Standalone Jupyter Notebooks (.ipynb only) ==="
"$SCRIPT_DIR/build_jupyter.sh" "${BUILD_ARGS[@]}"

if [ "$IS_DRY_RUN" -eq 1 ]; then
    echo "Skipping Google Drive sync (--dry-run)."
    exit 0
fi
if [ "$SKIP_SYNC" = "1" ]; then
    echo "Skipping Google Drive sync (--no-sync / SKIP_GDRIVE_SYNC=1)."
    exit 0
fi
if ! command -v rclone &> /dev/null; then
    echo "Skipping Google Drive sync (rclone not installed)."
    exit 0
fi
if [ -z "${GDRIVE_FOLDER_ID:-}" ] && [ ! -f "$SCRIPT_DIR/../.env" ]; then
    echo "Skipping Google Drive sync (GDRIVE_FOLDER_ID not configured)."
    exit 0
fi

echo "=== Syncing .ipynb Notebooks to Google Drive ==="
"$SCRIPT_DIR/sync_gdrive.sh"
echo "=== Build & Google Drive sync completed! ==="
```

*(If you also want a local HTML preview while authoring, run `./jupyter_src/build_html.sh` and `./jupyter_src/serve.sh` at any time—the HTML site builds into `jupyter_html/` without affecting the clean `jupyter_jupyter/` folder synced to Drive.)*

---

## 5. Step 4: End-User Execution Flow in Google Colab

Once synced, recipients (clients or internal team members) never touch Git, local Python virtual environments, or Drawlib—they work entirely inside their browser:

> **Important — Prerequisite: Recipients Must Have Google Colaboratory Installed in Google Drive:**
> **If a recipient has not installed (connected) the Google Colaboratory app in their Google Drive, they cannot open or run the shared `.ipynb` files in Colab** (double-clicking a notebook will only show raw JSON text preview instead of launching Colab).
> - **One-time browser setup per Google account**: In Google Drive, right-click any `.ipynb` file (or click **+ New** → **More**) → **Open with** → **+ Connect more apps**, search for **`Colaboratory`** in Google Workspace Marketplace, and click **Install**.
> - **Corporate / Google Workspace accounts**: If your organization's Workspace administrator restricts third-party/Marketplace apps or Colab, recipients will need the administrator to allow **Google Colaboratory** in the Admin console (or open the shared folder with a permitted Google account).

```drawlib code=fold align=center file=jupyter_gdrive_colab_user_flow.png caption="Recipient Execution Workflow in Google Drive & Google Colab, One-Time Colab App Setup, Permission Model, and Secrets Access"
from drawlib.canvas import save, setup
from drawlib.icons import code as code_icons, phosphor, workspace
from drawlib.lines import line
from drawlib.shapes import rectangle
from drawlib.styles import Styles
from drawlib.text import text

setup(width=128, height=62)

# Top Panel: 4-Step Recipient Execution Flow
rectangle((64, 41.0), width=122, height=34, style=Styles.MutedDashed.patch(shape_r=2.0))
text(
    (64, 54.4),
    "Recipient Workflow: Opening & Running Shared .ipynb Notebooks in Google Colab",
    style=Styles.DarkBold.patch(text_size=10.6),
)

steps = [
    (18.5, "1. Shared Folder", "Google Drive\nClean .ipynb list\nViewer role", Styles.Neutral, Styles.DarkBold, Styles.Dark, "drive"),
    (49.0, "2. Open in Colab", "Install Colab app\nin Drive (1st time)\n-> Open with Colab", Styles.PrimaryNeutral, Styles.DarkBold, Styles.Dark, "colab"),
    (79.5, "3. Colab Secrets", "Left Key Icon\nAdd credentials +\nToggle Access ON", Styles.Neutral, Styles.DarkBold, Styles.Dark, "key"),
    (110.0, "4. Run Cells", "Shift+Enter top\nto bottom • Base64\ndiagrams inline", Styles.PrimaryFlat, Styles.WhiteBold, Styles.White, "play"),
]

for cx, title, body, st, tst, bst, icon_kind in steps:
    rectangle((cx, 38.2), width=26, height=24.5, style=st.patch(shape_r=1.6))
    if icon_kind == "drive":
        workspace.google_drive((cx, 46.2), width=4.4, style=Styles.Neutral)
    elif icon_kind == "colab":
        code_icons.colab((cx, 46.2), width=4.4, style=Styles.Neutral)
    elif icon_kind == "key":
        phosphor.lock_key((cx, 46.2), width=4.4, style=Styles.PrimaryBold)
    else:
        phosphor.play_circle((cx, 46.2), width=4.4, style=Styles.WhiteBold)
    text((cx, 40.6), title, style=tst.patch(text_size=10.0))
    text((cx, 32.2), body, style=bst.patch(text_size=9.5))

for x0, x1 in ((31.5, 36.0), (62.0, 66.5), (92.5, 97.0)):
    line((x0, 38.2), (x1, 38.2), arrow_head="->", style=Styles.DarkBold)

# Bottom Panel: Permission & Single Source of Truth Guardrails
rectangle((33.5, 11.5), width=61, height=16.5, style=Styles.SecondaryNeutral.patch(shape_r=1.6))
phosphor.shield_check((9.2, 14.5), width=4.6, style=Styles.PrimaryBold)
text((13.0, 15.2), "Viewer Role (Recommended)", style=Styles.DarkBold.patch(text_size=10.2, halign="left"))
text(
    (13.0, 8.6),
    "• Temporary playground run without editing master\n• File -> Save a copy in Drive for personal edits",
    style=Styles.Dark.patch(text_size=9.5, halign="left"),
)

rectangle((96.5, 11.5), width=57, height=16.5, style=Styles.Neutral.patch(shape_r=1.6))
phosphor.file_code((73.8, 14.5), width=4.4, style=Styles.PrimaryBold)
text((77.5, 15.2), "Git Markdown = SSOT", style=Styles.DarkBold.patch(text_size=10.2, halign="left"))
text(
    (77.5, 8.6),
    "• Avoid editing shared .ipynb directly as Editor\n• Next rclone copy overwrites manual Drive edits",
    style=Styles.Dark.patch(text_size=9.5, halign="left"),
)

save()
```

Share these five concise steps with your notebook recipients:

1. **Ensure Google Colaboratory Is Installed in Google Drive (First Time Only)**: Without the Google Colaboratory app connected to the user's Google Drive, Colab cannot be launched from Drive. If you have not connected it yet, right-click any `.ipynb` file (or click **+ New** → **More**) → **Open with** → **+ Connect more apps**, search for **`Colaboratory`**, and install it.
2. **Open the Shared Folder & Launch in Google Colaboratory**: Verify that `.ipynb` files appear with the **orange/yellow Colab infinity icon** in numbered order (`01_...`, `02_...`), then double-click the target `.ipynb` file or select right-click → **Open with** → **Google Colaboratory**.
3. **Run Safely with Viewer Access (or Save a Personal Copy)**:
   - For confidential client or internal folders, grant **Viewer** access to **specific Google accounts or Google Groups** (use *"Anyone with the link (Viewer)"* only for intentionally public showcases). Viewers can execute cells interactively in a temporary session without risking master notebook corruption.
   - To persist execution outputs or customize code, click **File** → **Save a copy in Drive**.
   - *Important for Editors*: Treat the Git Markdown source (`jupyter_src/`) as the **Single Source of Truth**. Any manual edits saved directly onto a shared `.ipynb` by an Editor will be overwritten on the next `rclone copy`.
4. **Configure Colab Secrets (When Using Cloud / API Credentials)**:
   - Open the **Key icon (Secrets)** in Google Colab's left sidebar.
   - Add each required secret name and value, and toggle **Notebook access** to **ON** so `google.colab.userdata.get("<KEY>")` can read it.
5. **Run Cells Top-to-Bottom**: Press `Shift + Enter` (or **Runtime** -> **Run all**). All Drawlib architecture diagrams are embedded as Base64 Data URIs and render immediately with zero extra installation.
   - *External data & cross-links*: Base64 embedding makes diagrams self-contained, but if Python code cells read large CSV/Parquet files, mount Drive (`google.colab.drive.mount('/content/drive')`) or fetch them from GCS/BigQuery/APIs. Likewise, prefer numbered filenames (`01_...`, `02_...`) instead of relative Markdown links (`./02_next.md`), which do not resolve to Drive File IDs inside Colab.

---

## 6. Optional: Automated CI/CD Publishing (GitHub Actions)

To publish updated `.ipynb` notebooks automatically whenever changes merge to `main`, create a dedicated Google Cloud **Service Account**, share **only the single target Google Drive folder** with that service account's email as **Editor** (least privilege), and run `drawlib build jupyter` followed by `rclone copy` in GitHub Actions:

```yaml
name: Publish Jupyter Notebooks to Google Drive

on:
  push:
    branches: [main]
    paths:
      - "jupyter_src/**"

permissions:
  contents: read

jobs:
  publish-notebooks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up uv & Python
        uses: astral-sh/setup-uv@v5

      - name: Install rclone
        run: curl -fsSL https://rclone.org/install.sh | sudo bash

      - name: Build standalone .ipynb notebooks
        run: uv run drawlib build jupyter jupyter_src/ -o jupyter_jupyter/

      - name: Sync .ipynb notebooks to Google Drive
        env:
          GDRIVE_SA_JSON: ${{ secrets.GDRIVE_SERVICE_ACCOUNT_JSON }}
          GDRIVE_FOLDER_ID: ${{ secrets.GDRIVE_FOLDER_ID }}
          RCLONE_CONFIG_GDRIVE_TYPE: drive
          RCLONE_CONFIG_GDRIVE_SCOPE: drive
        run: |
          SA_FILE="$(mktemp)"
          trap 'rm -f "$SA_FILE"' EXIT
          printf '%s' "$GDRIVE_SA_JSON" > "$SA_FILE"
          chmod 600 "$SA_FILE"
          export RCLONE_CONFIG_GDRIVE_SERVICE_ACCOUNT_FILE="$SA_FILE"
          rclone copy jupyter_jupyter/en gdrive: \
            --drive-root-folder-id="${GDRIVE_FOLDER_ID}" \
            --include "*.ipynb" \
            -M --metadata-set Content-Type=application/vnd.google.colaboratory \
            -v
```

> **Enterprise Security, Quota & Caching Tips:**
> - **Service Account Storage Quota on Personal My Drive**: Service accounts do not have personal Google Drive storage quota; uploading new files into a personal My Drive folder with a service account can fail with `storageQuotaExceeded`. Use a **Google Workspace Shared Drive** (with `RCLONE_CONFIG_GDRIVE_TEAM_DRIVE`) or OAuth user/WIF credentials for personal Drive folders.
> - **Organizations Blocking Service Account Keys**: If your Google Cloud organization enforces `iam.disableServiceAccountKeyCreation`, authenticate via **Workload Identity Federation** (`google-github-actions/auth`) to mint short-lived OAuth access tokens instead of storing a static JSON key in GitHub Secrets.
> - **Speed Up CI Builds**: Persist Drawlib's 2-tier cache (`.drawlib/` and `~/.cache/drawlib/`) with `actions/cache@v4`—see [Caching Architecture & CI/CD](./caching_and_cicd.md) for the complete cache configuration.
