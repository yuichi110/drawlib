# Google Drive + Colab 共有ガイド (`rclone`)

機密性の高い顧客向け納品物・クローズド案件・社内チーム配布など、GitHub の公開リポジトリを使えないケースでは、Drawlib の **`.ipynb` 専用ビルド（`drawlib build jupyter`）** と **`rclone`** を組み合わせることで、自己完結型の `.ipynb` ノートブックを **Google Drive 共有フォルダへ自動公開し、利用者が Google Colab でそのまま実行するワークフロー** を構築できます。

```drawlib code=fold align=center file=jupyter_gdrive_colab_pipeline.png caption="Git Markdown ソースから .ipynb 専用ビルド・rclone copy（Colab MIME-Type 指定）・Google Drive 共有フォルダを経て Google Colab で実行するクローズド公開パイプライン"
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

## 1. 概要とこの方式のメリット

> **補足 — なぜ OneDrive や他のクラウドストレージではなく Google Drive なのか？**
> - **Google Drive + Google Colab**: Google Colaboratory（無料のブラウザ実行型 Jupyter SaaS）とネイティブに連携しています。受取人側で **Google Drive に Google Colaboratory アプリを初回接続（インストール）済み** であれば、共有フォルダから「アプリで開く → Google Colaboratory」を選ぶだけで、**ローカル PC への Python や VS Code の環境構築を一切行わずに** ブラウザ上ですぐにコードを実行できます。
> - **Microsoft OneDrive / SharePoint や一般的なクラウドストレージ**: 基本的に単なる「ファイル置き場（ストレージ）」にしかなりません。受取人側でローカルの Python / VS Code 環境を用意するか、ファイルをローカルへダウンロードして別環境へ手動アップロードし直す必要があります。
>
> そのため、本ガイドでは「ローカル Python 環境構築ゼロ・ブラウザ完結での実行」を実現できる **Google Drive + Google Colaboratory** の組み合わせにフォーカスして解説します。

顧客向けの分析プレイブック・社内研修教材・検証手順書などを配布する際、機密保持やセキュリティポリシーの都合で GitHub の公開リポジトリを利用できないケースは多くあります。環境依存の FUSE マウントではなく、OS・CI を問わず動作する **`rclone`** と Drawlib の `jupyter` プロジェクトを組み合わせることで、安全かつ再現性の高いクローズド配布フローを実現できます。

- **`.ipynb` のみのクリーンな出力（`drawlib build jupyter`）＋顧客向けレポート PDF（`drawlib build pdf`）**: Drawlib は単一の `drawlib.toml` から、`drawlib build jupyter`（**`.ipynb` のみ**を `jupyter_jupyter/<lang>/**/*.ipynb` に出力、HTML/CSS/外部画像なし）、`drawlib build html`（2 カラム HTML プレビュー＋同梱 `.ipynb` を `jupyter_html/` に出力）、`drawlib build pdf`（1 ページ目自動目次＋章間改ページ付きの結合 A4 レポート PDF `jupyter_<lang>.pdf` を出力）、`drawlib build image`（図解 PNG を `jupyter_images/` に抽出）を明確に使い分けられます。Google Drive 共有時は `build_jupyter.sh` で `.ipynb` のみのクリーンなフォルダを同期しつつ、Colab を開かずに閲覧したい非エンジニア顧客向けに `build_pdf.sh` のレポート PDF を併せて共有することもできます。
- **`.ipynb` 単体で 100% 自己完結**: `cell=markdown` の ```` ```drawlib ```` 図解およびローカル Markdown 画像（`_assets/...`）はすべて **Base64 Data URI**（`<img src="data:image/...;base64,..." />`）として `.ipynb` 内に自動埋め込みされるため、外部画像サーバー不要で Google Colab 上にそのまま表示されます。
- **利用者の実行セルを Drawlib 非依存にできる**: `drawlib_cell_mode = "markdown"`（既定）により、アーキテクチャ解説図の生成にのみ Drawlib を使い、利用者が Colab 上で実行する Python セルは標準ライブラリ・Pandas・クラウド SDK 等だけで完結させられます（利用者側での `pip install drawlib` は不要）。
- **共有リンクを壊さずに最新化（`rclone copy`）**: `rclone copy` による上書き更新では Google Drive 上の **File ID が維持** されるため、顧客やチームへ共有済みのリンク URL を変更することなく継続的に最新化できます。

> **公開サンプル（ライブ共有フォルダ）:**
> 本ガイドの手順で実際に Google Drive へ同期・公開されているサンプルフォルダです。リンクを開き、Google Colaboratory で実行する体験をお試しいただけます（※ご利用の Google Drive に Google Colaboratory アプリがインストールされている必要があります）：
> - **FastAPI 入門ハンズオン (Google Drive / Colab)**: [Google Drive 共有フォルダを開く](https://drive.google.com/drive/folders/1dPZ0bikr9EY2VXQX2OCHhL3He9jxX2kH?usp=drive_link)

*（`jupyter` プロジェクトの基本構造・デュアルコードブロック構文・`setup(..., cwd=True)` については、[Jupyter ノートブックプロジェクトガイド](./project_jupyter.md) を参照してください。）*

---

## 2. Step 1: `rclone` のインストールと Google Drive リモート設定

### 2.1. `rclone` のインストール

作業端末（または CI ランナー）へ [`rclone`](https://rclone.org/) をインストールします。

```bash
# macOS (Homebrew):
brew install rclone

# Linux (公式インストールスクリプト):
curl https://rclone.org/install.sh | sudo bash

# Windows (winget):
winget install Rclone.Rclone
# バージョン確認（-M --metadata-set Content-Type 対応のため rclone v1.64 以上を推奨）:
rclone version
```

### 2.2. Google Cloud で専用の OAuth クライアント ID を作成する（強く推奨）

> **重要 — 独自の無料 OAuth クライアント ID の作成を推奨:**
> `rclone` 組み込みの共有 `client_id` は 2026 年中に廃止予定であり、現在は利用集中により `403 rateLimitExceeded`（クォータ超過）エラーが高確率で発生します。自分の Google Cloud プロジェクトで無料の OAuth クライアントを作成して設定することを強く推奨します（※課金設定・クレジットカード登録は不要です）。

1. [Google Cloud Console](https://console.cloud.google.com/) でプロジェクトを作成（または既存の個人用・社内プロジェクトを選択）します。
2. 左メニュー **「API とサービス」→「ライブラリ」** から **Google Drive API** を検索し、**「有効にする」** をクリックします。
3. 左メニュー **「Google Auth Platform」（または「OAuth 同意画面」）** で初期設定を行います：
   - **対象（User Type）**: **外部** を選択し、アプリ名（例: `rclone-sync`）と連絡先メールアドレスを入力して **「作成」** を完了します。
   - 作成完了後、左メニュー **「対象（Audience）」**（または OAuth 同意画面の下部）を開き、**「テストユーザー」→「+ ADD USERS」** から同期作業で使用する自身の Google アカウントのメールアドレスを追加します（※これを行わないと認証時に `403 Access Blocked` になります）。
4. 左メニュー **「クライアント」（または「認証情報」）→「クライアントを作成」** を開きます：
   - アプリケーションの種類: **デスクトップ アプリ**
   - 作成後に表示される **クライアント ID** と **クライアント シークレット** を控えます。

### 2.3. Google Drive の公開用フォルダと `rclone config` の設定

1. Google Drive 上に共有用の親フォルダ（例: `rclone-root`）を作成し、URL 末尾のフォルダ ID（`https://drive.google.com/drive/folders/<FOLDER_ID>`）を控えます。
2. ターミナルで `rclone config` を実行し、対話形式でリモート（例: `gdrive`）を作成します：

```bash
rclone config
```

| プロンプト | 入力値・ポイント |
| :--- | :--- |
| `n/s/q>` | `n`（New remote） |
| `name>` | `gdrive`（任意の名前） |
| `Storage>` | `drive`（Google Drive） |
| `client_id>` | 手順 2.2 で作成した **クライアント ID** |
| `client_secret>` | 手順 2.2 で作成した **クライアント シークレット** |
| `scope>` | `1`（Full access all files — 既存共有フォルダへの書き込みに必要） |
| `service_account_file>` | `<Enter>`（空欄） |
| `Edit advanced config?` | `n`（後述の `sync_gdrive.sh` / `.env` でプロジェクトごとに `--drive-root-folder-id="<FOLDER_ID>"` を渡す運用を推奨。これにより 1 つの `gdrive` リモートを複数案件で使い回せます。単一フォルダ専用に固定したい場合のみ `y` で `root_folder_id>` を設定） |
| `Use web browser to automatically authenticate...` | `y`（ブラウザが開いたら Google アカウントでログインして許可。「このアプリは確認されていません」が出た場合は「詳細」→「移動」で許可） |
| `Configure this as a Shared Drive (Team Drive)?` | `n`（※Google Workspace 共有ドライブ直下をリモートルートにする場合のみ `y`） |
| `Keep this "gdrive" remote?` | `y` → `q` で終了 |

3. 接続確認を行います：

```bash
# 接続確認:
rclone lsd gdrive: -v --retries 1 --low-level-retries 1

# 公開先 Google Drive フォルダ内のファイル一覧を取得（終了コード 0 になれば OK）:
rclone lsf gdrive: --drive-root-folder-id="<FOLDER_ID>"
```

**パス指定（`gdrive:Client/Notebooks`）ではなく `--drive-root-folder-id="<FOLDER_ID>"` を使う理由**:
- **フォルダ名変更に強い**: Google Drive 側でフォルダ名を変更・移動しても同期が壊れません。
- **親フォルダへの誤書き込み防止**: 書き込みスコープを対象 `<FOLDER_ID>` 配下に厳密に閉じ込められます。
- **配置場所を問わず統一運用可能**: マイドライブ配下・共有アイテム・共有ドライブ配下のいずれでも同じインターフェースで扱えます。

> **補足 — Google Drive 上の同名ファイル重複への対処:** Google Drive は同一フォルダ内に同名ファイルを複数置ける仕様です。過去に手動アップロードした `.ipynb` が重複している場合は、自動同期前に `rclone dedupe gdrive: --drive-root-folder-id="<FOLDER_ID>" --dry-run` で重複がないか確認しておくと安全です。

---

## 3. Step 2: Drawlib `jupyter` プロジェクトの設定（`.ipynb` 専用ビルド）

単一言語または多言語の `jupyter` プロジェクトを初期化します。

```bash
# 単一言語プロジェクトを作成（jupyter_src/ja/ を生成）:
uv run drawlib init project jupyter -l ja -s google

# または日英バイリンガルプロジェクトを作成（jupyter_src/en/ と jupyter_src/ja/ を生成）:
uv run drawlib init project jupyter -l en,ja -s google
```

Google Drive 共有向けに `jupyter_src/drawlib.toml` を設定します。

```toml
[project]
name = "jupyter"
type = "jupyter"
title = "顧客向けデータ分析プレイブック"
description = "Google Drive 共有フォルダ経由で配布する Google Colab ノートブック集。"
style = "google"

[i18n]
default_lang = "ja"
langs = ["ja"]

[jupyter]
# Google Drive 共有時は colab_base_url を未設定（空）にします！
# GitHub URL が入っていると Drive 上の .ipynb 先頭にリンク切れの "Open in Colab" バッジが埋め込まれます。
# colab_base_url = ""

drawlib_cell_mode = "markdown"  # ```drawlib を Base64 埋め込み済みの解説図解として出力
execute = false                 # 標準 Python のローカル Dry-Run 用は true、google.colab / 対話認証を含む場合は false
```

**Google Drive + Colab 運用での設定ポイント:**
- **`colab_base_url` は未設定（空）にする**: `colab_base_url` を指定すると `.ipynb` 先頭にその URL への `Open in Colab` バッジが自動挿入されます。Drive 共有方式では外部リンクが不要（かつリンク切れの原因）になるため必ずコメントアウトしてください。
- **`execute = true` と `execute = false` の使い分け（および `--dry-run` の挙動差）**:
  - 標準 Python のみで完結するノートブックは `execute = true` にすると、ビルド時に全コードセルの例外ゼロ・`[Geometry Warning]` ゼロを自動検証できます。
  - `google.colab`（`userdata`・`auth`・`drive.mount`）や対話的クラウド認証を含むノートブックは `execute = false` にします。**`execute = false` でも `cell=markdown` の ```` ```drawlib ```` 図解レンダリングと `[Geometry Warning]` 検査は通常通り実行されます。**
  - なお、`drawlib build jupyter --dry-run` は **`execute = false` でもコードセル実行を強制** します。Colab 専用ノートブックでもローカル `--dry-run` を通したい場合は、以下のようにフォールバックを書いておくと便利です。

```python
import os

try:
    from google.colab import userdata

    API_KEY = userdata.get("MY_API_KEY")
except ImportError:
    API_KEY = os.environ.get("MY_API_KEY", "dry-run-placeholder")
```

- **各ノートブック冒頭で `!pip install` を毎回明示（Colab プリインストール済みも含む）**: Google Colab では `.ipynb` ファイルごとに独立した VM ランタイムが起動するため、前の章（例: 2 枚目）で導入したパッケージは別の章（3 枚目）へ引き継がれません。また、ローカル Jupyter / VS Code での実行互換性や将来の Colab 環境更新に備え、`fastapi`・`httpx`・`pydantic`・`pandas`・`numpy` 等のように Colab に標準プリインストールされているパッケージであっても、そのノートの実行セルで使う非標準ライブラリはすべて冒頭で `!pip install -q ...` を明記してください（Python 標準ライブラリと、`cell=markdown` 図解専用の `drawlib` は不要です）。
- **図解が多い場合の軽量化（`-f webp`）**: PNG の Base64 埋め込みで `.ipynb` ファイルサイズが大きくなると Colab での読み込みが重くなることがあります。`drawlib build jupyter -f webp` を使うと画質を保ったままファイルサイズを大幅に削減できます。
- **単一言語（フラット配置）vs 多言語（言語別フォルダ）**: `drawlib build jupyter` は常に `jupyter_jupyter/<lang>/*.ipynb` を出力します。単一言語（例: `langs = ["ja"]`）なら同期元を `jupyter_jupyter/ja` にすると Google Drive フォルダ直下に `.ipynb` がフラットに並び、多言語（`langs = ["en", "ja"]`）なら `jupyter_jupyter` を指定すると Drive 側で自動的に `en/`・`ja/` フォルダが切られます。
- **リネーム・削除済みの古い `.ipynb` を残さない小技**: ソースの `.md` を削除・改名した際にローカル出力先へ古い `.ipynb` が残らないよう、`jupyter_src/build_jupyter.sh` で `--dry-run` およびカスタム `-o` 指定時以外に限り出力ディレクトリをクリーンにしてからビルドします。

```bash
# jupyter_src/build_jupyter.sh 内（$DRAWLIB_CMD build jupyter 呼び出し前）:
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

認証情報・フォルダ ID・ビルド生成物は Git 管理外にするため、リポジトリの `.gitignore` に以下を追記します。

```text
# ビルド生成物（Git ではなく Google Drive へ同期配信）
jupyter_jupyter/
jupyter_html/
jupyter_images/

# ローカル環境変数および rclone / GCP 認証情報 — 絶対にコミットしない！
.env
.env.local
rclone.conf
*-service-account*.json
```

---

## 4. Step 3: `sync_gdrive.sh` と `build.sh` の自動連携

> **注意 — macOS / Linux からの必須設定（`-M --metadata-set Content-Type=application/vnd.google.colaboratory`）:**
> macOS や Linux からオプションなしで `rclone copy` / `rclone sync` を行うと、`.ipynb` が `application/octet-stream` または `application/json` としてアップロードされ、Google Drive の「アプリで開く」候補や Google Colab の「Google ドライブ」ファイル選択ダイアログに表示されません（`No results` になります）。
> 必ず **`-M --metadata-set Content-Type=application/vnd.google.colaboratory`**（`rclone >= 1.64` 推奨）を指定して Google Colab 形式の MIME タイプを明示してください。
> *(※ すでに通常アップロード済みのファイルへ MIME タイプを上書き反映したい場合は `--ignore-times` を付けて再実行してください。)*

フォルダ ID をリポジトリへハードコードせず環境変数（または Git 管理外の `.env`）から読み込む `jupyter_src/sync_gdrive.sh` を作成します。

```bash
#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PARENT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PARENT_DIR"

# Git 管理外のローカル .env があれば読み込み
if [ -f ".env" ]; then
    set -a
    # shellcheck source=/dev/null
    source ".env"
    set +a
fi

RCLONE_REMOTE="${RCLONE_REMOTE:-gdrive}"
GDRIVE_FOLDER_ID="${GDRIVE_FOLDER_ID:-}"
# 単一言語: "jupyter_jupyter/ja"（Drive 直下にフラット配置）| 多言語: "jupyter_jupyter"（en/・ja/ 階層）
JUPYTER_SRC_DIR="${JUPYTER_SRC_DIR:-jupyter_jupyter/ja}"
# 既定は非破壊の "copy"（File ID 維持・Drive 側の既存ファイル誤削除防止）。
# 削除ミラーリングは明示的に GDRIVE_SYNC_MODE=sync を指定（事前に必ず --dry-run で確認！）。
GDRIVE_SYNC_MODE="${GDRIVE_SYNC_MODE:-copy}"

if ! command -v rclone &> /dev/null; then
    echo "Error: rclone がインストールされていません。https://rclone.org/install/ を参照してください。" >&2
    exit 1
fi
if [ -z "$GDRIVE_FOLDER_ID" ]; then
    echo "Error: GDRIVE_FOLDER_ID が未設定です（環境変数または .env に設定してください）。" >&2
    exit 1
fi
if [ ! -d "$JUPYTER_SRC_DIR" ]; then
    echo "Error: 同期元ディレクトリ '$JUPYTER_SRC_DIR' が見つかりません。先に ./jupyter_src/build_jupyter.sh を実行してください。" >&2
    exit 1
fi
if [ "$GDRIVE_SYNC_MODE" != "copy" ] && [ "$GDRIVE_SYNC_MODE" != "sync" ]; then
    echo "Error: GDRIVE_SYNC_MODE には 'copy' または 'sync' を指定してください（指定値: '$GDRIVE_SYNC_MODE'）。" >&2
    exit 1
fi

echo "Google Drive へ .ipynb を同期中 ($GDRIVE_SYNC_MODE): $JUPYTER_SRC_DIR -> ${RCLONE_REMOTE}: (folder=$GDRIVE_FOLDER_ID)"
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

> **`.ipynb` 専用ビルドなのに `--include "*.ipynb"` を残す理由（安全装置）:**
> `drawlib build jupyter` の出力自体はすでに `.ipynb` のみですが、`rclone` 側にも `--include "*.ipynb"` を付けておくことで **Drive 側の他ファイルを保護する安全装置** になります。将来 `GDRIVE_SYNC_MODE=sync ./jupyter_src/sync_gdrive.sh` で削除同期を行う場合でも、`--include "*.ipynb"` があれば顧客やメンバーが同じ共有フォルダへ置いた Google ドキュメント・スプレッドシート・PDF・CSV データを誤削除しません。なお、`sync` 実行前は必ず `GDRIVE_SYNC_MODE=sync ./jupyter_src/sync_gdrive.sh --dry-run` で削除対象を確認してください。

続いて `jupyter_src/build.sh` を拡張し、`.ipynb` ビルド完了後に `sync_gdrive.sh` を自動呼び出しします。**`--no-sync` は `build.sh` 側で消費してから残り引数のみを `build_jupyter.sh` へ転送**し、`--dry-run`・オフライン・未設定環境では安全にスキップするガードを入れます。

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

echo "=== 単体 Jupyter ノートブック (.ipynb のみ) をビルド ==="
"$SCRIPT_DIR/build_jupyter.sh" "${BUILD_ARGS[@]}"

if [ "$IS_DRY_RUN" -eq 1 ]; then
    echo "Google Drive 同期をスキップします (--dry-run)。"
    exit 0
fi
if [ "$SKIP_SYNC" = "1" ]; then
    echo "Google Drive 同期をスキップします (--no-sync / SKIP_GDRIVE_SYNC=1)。"
    exit 0
fi
if ! command -v rclone &> /dev/null; then
    echo "Google Drive 同期をスキップします (rclone 未インストール)。"
    exit 0
fi
if [ -z "${GDRIVE_FOLDER_ID:-}" ] && [ ! -f "$SCRIPT_DIR/../.env" ]; then
    echo "Google Drive 同期をスキップします (GDRIVE_FOLDER_ID 未設定)。"
    exit 0
fi

echo "=== Google Drive 共有フォルダへ .ipynb を同期 ==="
"$SCRIPT_DIR/sync_gdrive.sh"
echo "=== ビルドおよび Google Drive 同期が完了しました！ ==="
```

*（執筆中にローカルのブラウザで HTML プレビューを確認したい場合は、いつでも `./jupyter_src/build_html.sh` と `./jupyter_src/serve.sh` を実行できます。出力先は `jupyter_html/` に分離されるため、Drive 同期用の `jupyter_jupyter/` には影響しません。）*

---

## 5. Step 4: 利用者（顧客・チームメンバー）側の Google Colab 実行フロー

Google Drive へ同期されたノートブックは、利用者側に Git やローカル Python 環境・Drawlib のセットアップを一切求めず、ブラウザだけで完結して実行できます。

> **重要（利用者の必須前提）— Google Drive に Google Colaboratory アプリが未インストールだと Colab を使えません:**
> **利用者側の Google Drive に Google Colaboratory アプリがインストール（接続）されていない場合、共有フォルダ内の `.ipynb` を Colab で開いて実行することができません**（ダブルクリックしても JSON の生テキストプレビューが表示されるだけになります）。
> - **Google アカウントごとに初回 1 回のみ必要なブラウザ操作**: Google Drive 上で任意の `.ipynb` を右クリック（または左上の **「+ 新規」→「その他」**）→ **「アプリで開く」→「+ アプリを追加（その他のアプリを接続）」** を開き、Google Workspace Marketplace で **`Colaboratory`** を検索してインストールしてください。
> - **法人・学校の Google Workspace アカウントの場合**: 管理者が Marketplace アプリや Colab の利用を制限しているとインストールできないため、Google Workspace 管理者による許可（または利用可能な Google アカウントでの閲覧）が必要です。

```drawlib code=fold align=center file=jupyter_gdrive_colab_user_flow.png caption="利用者側の Google Drive での Colab アプリ接続（初回）からシークレット設定・セル実行までのステップと権限・SSOT ガイドライン"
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

配布先の利用者には、以下の 5 ステップを案内します。

1. **Google Drive に Google Colaboratory アプリをインストール（初回のみ必須）**: 利用者の Google Drive に Colaboratory が接続されていないと Colab を起動できません。未導入の場合は、Google Drive で任意の `.ipynb` を右クリック（または **「+ 新規」→「その他」**）→ **「アプリで開く」→「+ アプリを追加（その他のアプリを接続）」** から **`Colaboratory`** を検索してインストールします。
2. **Google Drive の共有フォルダを開き Google Colaboratory で起動**: `.ipynb` ファイルが **Colab アイコン**（橙黄色のインフィニティマーク）で連番（`01_...`、`02_...`）通り並んでいることを確認し、対象の `.ipynb` をダブルクリック、または右クリック → **「アプリで開く」→「Google Colaboratory」** を選択します。
3. **閲覧者（Viewer）権限で一時実行、またはマイドライブへコピー保存**:
   - 機密案件・顧客配布では、共有フォルダの権限は原則 **対象アカウントまたは Google グループを指定した「閲覧者（Viewer）」** を推奨します（「リンクを知っている全員（閲覧者）」は公開サンプル用途に限定してください）。閲覧者権限でも Colab 上でそのまま対話的にセルを実行でき、原本が不用意に上書きされる心配がありません。
   - 実行結果を残したり独自にコードを編集したい場合は、Colab メニューの **「ファイル」→「ドライブにコピーを保存」** を使用します。
   - *編集者（Editor）向けの注意*: 編集の正本（Single Source of Truth）はあくまで Git 管理下の Markdown ソース（`jupyter_src/`）です。Colab 上で共有フォルダ内の `.ipynb` を直接編集しても、次回の `rclone copy` で上書きされる点に注意してください。
4. **シークレット設定（クラウド認証や API キーを使うノートブックの場合）**:
   - Colab 左サイドバーの **鍵アイコン（シークレット）** を開きます。
   - 必要なシークレット名と値を登録し、**「ノートブックからのアクセス」トグルを ON** にします（コードセルから `google.colab.userdata.get("<KEY>")` で安全に読み込めます）。
5. **上からセルを順次実行**: `Shift + Enter`（または **「ランタイム」→「すべてのセルを実行」**）で実行します。Drawlib の説明図は Base64 埋め込み済みのため、追加インストール不要でそのまま鮮明に表示されます。
   - *外部データやノートブック間リンクの補足*: 図解画像は `.ipynb` 単体で完結しますが、コードセルが読み込む CSV / Parquet 等のデータファイルは `google.colab.drive.mount('/content/drive')` や GCS / BigQuery / API 経由で取得する設計にしてください。また、Markdown 内の相対リンク（`./02_next.md`）は Colab 上では Drive の File ID へ解決されないため、ファイル名連番（`01_...`、`02_...`）で順に案内する構成が適しています。

---

## 6. 補足: CI（GitHub Actions）からの自動公開

`main` ブランチへのマージをトリガーに `.ipynb` のビルドと Google Drive 同期を完全自動化したい場合は、Google Cloud の **サービスアカウント** を作成し、**公開先の Google Drive 共有フォルダ 1 つだけに対して「編集者」権限で共有**（最小権限）した上で、GitHub Actions から `drawlib build jupyter` → `rclone copy` を実行します。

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
          rclone copy jupyter_jupyter/ja gdrive: \
            --drive-root-folder-id="${GDRIVE_FOLDER_ID}" \
            --include "*.ipynb" \
            -M --metadata-set Content-Type=application/vnd.google.colaboratory \
            -v
```

> **エンタープライズ環境向けのセキュリティ・クォータ・キャッシュ補足:**
> - **個人のマイドライブに対するサービスアカウントの容量クォータ制限**: サービスアカウント自身には個人の Google Drive ストレージ容量が割り当てられないため、個人のマイドライブ配下へ新規ファイルを書き込むと `storageQuotaExceeded` エラーになることがあります。サービスアカウント運用には **Google Workspace 共有ドライブ（Shared Drive）**（`RCLONE_CONFIG_GDRIVE_TEAM_DRIVE` 指定）を利用するか、個人ドライブ向けには OAuth ユーザー認証 / Workload Identity Federation を使用してください。
> - **サービスアカウントキー作成が禁止されている組織**: Google Cloud 組織ポリシーで `iam.disableServiceAccountKeyCreation` が有効な場合は、静的 JSON キーを GitHub Secrets に置く代わりに **Workload Identity Federation**（`google-github-actions/auth`）で短命な OAuth アクセストークンを発行して連携する構成を検討してください。
> - **CI ビルドの高速化**: Drawlib の 2 層キャッシュ（`.drawlib/` および `~/.cache/drawlib/`）を `actions/cache@v4` で永続化する手順は、[キャッシュ機構と CI/CD](./caching_and_cicd.md) を参照してください。
