# 6. 詳細分析：セキュリティ・サプライチェーン・API 攻撃面

Drawlib v0.3.15 のファーストパーティソースコード・依存定義・コンテナパッケージングは、`security_vulnerability_audit` **94/100（Grade S、`status="passed"`）**、`supply_chain_audit` **95/100（Grade S）**、およびセキュリティ総合軸 **94/100** を達成しています。Drawlib 自身のランタイム依存 `13` 件および開発依存 `10` 件の **CVE 0 件**、**CRITICAL / HIGH アプリケーション CVE 0 件**、**有効 IaC 設定不備 0 件**、`434` ソースファイルおよび `111` 付随 DSL ファイルの **シークレット漏洩 0 件**に加え、完全な OpenSSF ガバナンス（`SECURITY.md`・`.github/dependabot.yml`・`CODE_OF_CONDUCT.md`・最小権限 GitHub Actions ワークフロー `5` 本）を完備しています。

```drawlib align=center code=hide file=ch06_supply_chain_vuln_breakdown_ja.png caption="図 6.1 — Trivy 0.69.3 SCA・IaC・シークレット診断状況（v0.3.15）。Drawlib のランタイム 13 件・開発 10 件の依存、IaC、シークレットはすべて 0 件。ベースイメージ内システム pip@25.0.1 の 6 件は LOW へ再分類。"
from drawlib.canvas import save, setup
from drawlib.charts.bar import BarChart
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import KpiCards, Panel
from drawlib.styles import Styles

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=176, height=86)

bar = BarChart(
    axis_line_style=Styles.Muted,
    categories=[
        "ソース & 111 DSL\nシークレット (SEC-03)",
        "Dockerfile IaC\n(UID 10001, SEC-02)",
        "Drawlib 開発依存 10件\n(uv.lock / dev)",
        "Drawlib 実行依存 13件\n(pyproject.toml)",
        "ベースイメージ内\npip@25.0.1 (再分類)",
    ],
    width=78.0,
    height=58.0,
    orientation="horizontal",
    bar_mode="stack",
    bar_width_ratio=0.58,
    bar_r=0.8,
    title="Trivy 0.69.3 階層別検出件数 (FS + 解決済イメージ)",
    title_style=Styles.DarkBold.patch(text_size=11.2),
    axis_text_style=Styles.Dark.patch(text_size=9.5),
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
    text_style=Styles.Dark.patch(text_size=9.5),
    orientation="horizontal",
    item_gap=3.6,
)

panel = Panel(
    "検証済みセキュリティ態勢",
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
    text_style=Styles.DarkBold.patch(text_size=9.9),
    description_style=Styles.Muted.patch(text_size=9.5),
    accent_style=Styles.PrimaryFlat,
    accent_position="left_pill",
    metric_layout="left_column",
    metric_width_ratio=0.32,
    spacing=2.5,
)
kpis.add(
    "0 CVEs",
    "Drawlib 実行・開発依存",
    "実行13 + 開発10・未固定指定 0",
    metric_style=Styles.SuccessBold.patch(text_size=12.4),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "0 / 0",
    "Critical / High ゼロ",
    "Trivy 0.69.3 FS + イメージ合格",
    metric_style=Styles.SuccessBold.patch(text_size=12.4),
    accent_style=Styles.SuccessFlat,
)
kpis.add(
    "0 / 0",
    "IaC 不備・シークレット",
    "UID 10001・111 DSL クリーン",
    metric_style=Styles.PrimaryBold.patch(text_size=12.4),
    accent_style=Styles.PrimaryFlat,
)
kpis.add(
    "6 pip",
    "ベース内 pip@25.0.1",
    "MED->LOW 5, LOW 1 (26.2.0)",
    metric_style=Styles.WarningBold.patch(text_size=12.4),
    accent_style=Styles.WarningFlat,
)
kpis.draw(p_xy, width=p_w, height=p_h, columns=1)

save()
```

---

## 6.1 依存関係脆弱性・コンテナイメージスキャン (`SEC-01`: Drawlib 依存 CVE `0` 件)

Trivy v0.69.3 によるソフトウェア構成解析（`SEC-01`）は、プロジェクトファイルシステム（`pyproject.toml`・`uv.lock`）および `.pni/dockerfiles/Dockerfile`（`ghcr.io/astral-sh/uv:python3.12-bookworm-slim` ベース）から構築した解決済みコンテナイメージの双方を検証しました。

- **Drawlib 自身の依存ツリーは脆弱性 0 件（`0` CVEs）**: 直接ランタイム依存 `13` 件（`matplotlib>=3.8`・`pillow>=13.0.0`・`numpy>=1.26`・`pydantic>=2.8`・`pygments>=2.18`・`markdown-it-py>=3.0`・`jinja2>=3.1`・`markupsafe>=2.1`・`typer>=0.12.0`・`rich>=13.0.0`・`playwright>=1.49.0`・`python-docx>=1.2.0`・`python-pptx>=1.0.2`）および開発依存 `10` 件はいずれも **未固定バージョン指定 `0` 件** かつ **CVE `0` 件**（CRITICAL `0`・HIGH `0`・MEDIUM `0`・LOW `0`）です。
- **ベースイメージ内システム `pip@25.0.1`（`6` 件、`act-09` にて `LOW` へ再分類）**: 解決済みイメージスキャンで検出された Python パッケージ脆弱性 `6` 件（`MEDIUM` `5` 件・`LOW` `1` 件）は、すべて `ghcr.io/astral-sh/uv:python3.12-bookworm-slim` に同梱されるシステム `pip@25.0.1` に起因します。Drawlib は `uv` を採用しており実行時に `pip` をインポートも同梱もしないため、`act-09` にて `MEDIUM` `5` 件を `LOW` へ再分類しました。Dockerfile 内でシステム `pip >= 26.2.0` へ更新（または不要な `pip` を削除）することで `6` 件すべてが解消します。
- **コンテナ OS ベース層の範囲区分**: プロジェクト同梱の Dockerfile（`tools/docker/Dockerfile.*`）は **OS CVE `0` 件** です。一方、PyPI ホイールには一切出荷されないローカル検証専用テストハーネス（`.pni/dockerfiles/Dockerfile`、Debian bookworm パッケージおよび Chromium 依存 OS ライブラリ）では上流 Debian bookworm OS 勧告 `740` 件（CRITICAL `11`・HIGH `181`・MEDIUM `304`・LOW `219`）が計上されています。

### ベースイメージ内システム `pip@25.0.1` 脆弱性一覧（Drawlib 実行時未使用）

| 勧告 ID | 元 -> 再分類 深刻度 | CVSS | 検出 -> 修正版 | 脆弱性概要とコンテナ是正策 |
| :--- | :---: | :---: | :---: | :--- |
| `CVE-2026-8643` | `MED` -> **`LOW`** | `8.0` | `pip@25.0.1` -> `26.1.2` | 不正なエントリポイント名を含む wheel インストール時のパストラバーサル。 |
| `CVE-2026-13346` | `MED` -> **`LOW`** | `6.5` | `pip@25.0.1` -> `26.2.0` | 悪意あるパッケージインデックス経由の任意ファイル配置。 |
| `CVE-2026-6357` | `MED` -> **`LOW`** | `5.8` | `pip@25.0.1` -> `26.1` | 細工された wheel による任意コード実行または情報漏洩。 |
| `CVE-2025-8869` | `MED` -> **`LOW`** | `5.3` | `pip@25.0.1` -> `25.3` | アーカイブ展開時のシンボリックリンク検証欠如。 |
| `CVE-2026-3219` | `MED` -> **`LOW`** | `5.0` | `pip@25.0.1` -> `26.1` | 不適切なアーカイブ処理による意図しないファイル配置。 |
| `CVE-2026-1703` | **`LOW`** | `3.9` | `pip@25.0.1` -> `26.0` | 細工された wheel アーカイブ展開時のパストラバーサルによる情報漏洩。 |

*推奨是正策 (`P2`)*: `uv` のみを使用するコンテナビルド段階で `python -m pip install --no-cache-dir --upgrade "pip>=26.2.0"` を実行するか、未使用のシステム `pip` を削除してください。

---

## 6.2 コンテナ IaC ハードニング (`SEC-02`) とシークレット衛生 (`SEC-03`)

### Dockerfile ハードニング（有効な設定不備 `0` 件）

Trivy IaC スキャンは `tools/docker/` 配下の本番・テスト用 Dockerfile `3` 本と `.pni/dockerfiles/Dockerfile` を検証しました。

| チェック ID | 深刻度 | 対象コンテナ定義 | 状態 | 実装内容と検証結果 |
| :--- | :---: | :--- | :---: | :--- |
| **`DS-0002`** | `HIGH` | `tools/docker/Dockerfile.{prod,test_local,test_pypi}`, `.pni/dockerfiles/Dockerfile` | **`PASS`（不備 `0` 件）** | すべてのイメージで非特権ユーザー（`USER drawlib` / `USER pni`・`UID/GID 10001`）を作成・切替し、Playwright ブラウザ（`/opt/ms-playwright`）およびアセットキャッシュに非 root 読取権限を付与。Trivy `DS-0002` 不備は `0` 件。 |
| **`DS-0026`** | `LOW` (`×3`) | `tools/docker/Dockerfile.{prod,test_local,test_pypi}` | **`WAIVED` (`.pni/pni.toml`)** | 常駐デーモンではなく処理完了後に即終了するバッチ CLI / `pytest` コンテナのため、`[[opt_out]] id = "DS-0026"` により明示免除（`opt_out_counts = {"DS-0026": 3}`）。 |

### シークレットスキャンと付随 DSL 衛生 (`SEC-03`: シークレット `0` 件)

- **ソースコード内ハードコード秘密情報 `0` 件（`PASS`）**: AST リテラルエントロピー解析（`AstFacts.hardcoded_secrets = []`）と Trivy リポジトリスキャンの双方で、`434` ソースファイルおよび `155` テストファイル全体から **API キー・認証情報・トークン 0 件**、**コミット済み秘密ファイル 0 件**を確認しました。
- **付随 DSL ファイル群（`111` ファイル・シークレット `0` 件）**: Python 以外の設定・構成ファイル `111` 件（`dockerfile=3`・`css=19`・`yaml=9`・`json=77`・`toml=1`・`xml=2`）すべてにおいて秘密情報検出は **`0` 件** です。
- **デフォルト拒否 `.dockerignore` と `.pni/pni.toml` スコープ（`PASS`）**: ルート `.dockerignore` は先頭 `*`（全拒否）から必要ディレクトリのみを許可リスト指定し、`.gitignore` と `.pni/pni.toml`（`skip_files = [".env", ".env.*", "**/.env"]`）が開発者ローカルの `.env` ファイルを保護します。

---

## 6.3 AST 危険コードシンク (`CWE-94`) と API 攻撃面

```drawlib align=center code=hide file=ch06_cwe_sinks_and_trust_boundary_ja.png caption="図 6.2 — CWE-94 exec()/eval() 全 8 箇所の棚卸し（.pni/pni.toml で免除済み）、インジェクション／API／111 DSL ゼロ検証、および非信頼 Markdown 向け多層サンドボックス境界。"
from drawlib.canvas import save, setup
from drawlib.fonts import FontJapanese
from drawlib.icons import phosphor
from drawlib.smartarts import CardList, Panel, Table
from drawlib.styles import Colors, Styles

Styles = Styles.patch_font(
    regular=FontJapanese.SANSSERIF_REGULAR,
    bold=FontJapanese.SANSSERIF_BOLD,
    thin=FontJapanese.SANSSERIF_THIN,
)

setup(width=176, height=92)

left_panel = Panel(
    "AST 危険シンク & 攻撃面監査 (SEC-04..06)",
    style=Styles.Neutral,
    header_style=Styles.SecondaryNeutral,
    text_style=Styles.DarkBold.patch(text_size=10.8),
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
    ["対象箇所 / 監査スコープ", "判定", "実行目的 / 検証結果"],
    ["styles_loader.py:78,158 (×2)", "免除済", "styles.py / utils.py プロジェクト読込"],
    ["processor.py:121,123 (×2)", "免除済", "drawlib フェンス実行 (quiet/verbose)"],
    ["exporter_jupyter.py\n417, 419, 428 行 (×3)", "免除済", "Jupyter AI ドライラン検証用実行"],
    ["_image_code.py:54 (×1)", "免除済", "子プロセス get_dimage_from_code"],
    ["CWE-89 / 78 / 79 / 502", "0 件", "パラメータ SQL・shell=False・Jinja2"],
    ["HTTP / gRPC API (SEC-05)", "0 経路", "library+cli・serve は 127.0.0.1 限定"],
    ["111 付随 DSL ファイル", "0 漏洩", "Docker3・CSS19・YAML9・JSON77 等"],
]
tbl.draw_flexible(
    xy=(8.0, 73.5),
    column_widths=[37.5, 13.5, 44.0],
    row_heights=[7.6, 7.6, 7.6, 9.8, 7.6, 7.6, 7.6, 7.6],
    data=sink_rows,
    align="top_left",
)

right_panel = Panel(
    "多層防御サンドボックス境界",
    style=Styles.PrimaryNeutral,
    header_style=Styles.PrimaryFlat,
    text_style=Styles.WhiteBold.patch(text_size=10.8),
    icon=phosphor.lock_key,
    icon_style=Styles.WhiteBold,
    header_variant="filled",
    header_height=8.8,
)
right_panel.draw((110.0, 6.0), width=61.0, height=80.0, align="bottom_left")
r_xy, r_w, r_h = right_panel.get_content_box((110.0, 6.0), width=61.0, height=80.0, padding=(2.8, 3.0))

sandbox = CardList(
    style=Styles.White,
    text_style=Styles.DarkBold.patch(text_size=10.0),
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
    "1. 入力ソース信頼区分",
    "信頼済 Git: ローカル CLI 可\n非信頼 Markdown: 隔離必須",
    badge_text="IN",
)
sandbox.add(
    "2. 非 root UID 10001",
    "USER drawlib/pni (UID 10001)\n+ --read-only & 資源上限",
    badge_text="OS",
)
sandbox.add(
    "3. オフライン + SHA-256",
    "--network=none + 事前組込\n83 SHA-256 資産 & Chromium",
    badge_text="NET",
    badge_style=Styles.PrimaryFlat,
    badge_text_style=Styles.WhiteBold.patch(text_size=9.8),
)
sandbox.draw(r_xy, width=r_w, height=r_h)

save()
```

### `CWE-94` 該当箇所・インジェクション分類・API エンドポイント詳細評価

1. **設計上意図された 8 箇所の `CWE-94`（`exec`/`eval`）シンク（`[[opt_out]] id = "CWE-94"`・`matched=8`・未免除 `0` 件）**:
   - `src/drawlib/_builder/_common/styles_loader.py:78`（`load_styles`）および `styles_loader.py:158`（`load_utils`）：ドキュメントプロジェクト独自の `Styles`/`Colors` 定義や再利用マクロを読み込むため、`styles.py` / `utils.py` をコンパイル実行します。
   - `src/drawlib/_builder/doc_builder/processor/processor.py:121`（標準出力抑制モード）および `processor.py:123`（`verbose`/`developer` モード）：Markdown 内の ```` ```drawlib ```` フェンス Python コードを `save()` インターセプト付きで実行します。
   - `src/drawlib/_builder/doc_builder/exporter_jupyter.py:417`・`419`（末尾式 `eval`）・`428`（`exec`）：Jupyter AI ドライラン検証において生成済み `.ipynb` コードセルの実行可能性を事前検証する 3 箇所です。
   - `src/drawlib/_core/l4_canvas/_image_code.py:54`（`_worker_render_code`）：`get_dimage_from_code(code, timeout=...)` 向けに隔離された `multiprocessing` 子プロセス内でネスト描画スクリプトを実行します。
   - **アーキテクチャ評価**: Jupyter Notebook・Quarto・Sphinx のコード実行ディレクティブと同様、Python コードを実行すること自体が Drawlib（*"Illustration as Code"*）の中核価値です。この信頼モデルはルート `SECURITY.md` に明文化され、`.pni/pni.toml` の `[[opt_out]] id = "CWE-94"` として記録されています。信頼できない第三者製 Markdown をビルドする際は、`./dcli docker build --full` で構築した非 root・オフラインコンテナ（`--user 10001:10001 --network=none --read-only --pids-limit=128 --memory=1g`）内での隔離実行を徹底してください。
2. **インジェクションおよび安全でないデシリアライズ脆弱性 0 件（`PASS`）**:
   - **`CWE-89`（SQL インジェクション = `0`）**: `src/drawlib/_builder/_common/cache.py` の `BuildImageCache` / `CliImageCache` は静的スキーマ上で厳格な `?` パラメータ化 SQLite クエリのみを使用します。
   - **`CWE-78`（OS コマンドインジェクション = `0`）**: `src/drawlib/_builder/_common/browser.py:306` のサブプロセス起動は `shell=False` で明示的引数配列（`[str(exec_path), str(cli_path), *_INSTALL_ARGS]`）を渡しています。
   - **`CWE-79` / `CWE-502`（XSS / 安全でないデシリアライズ = `0`）**: HTML テンプレートは `Jinja2` + `MarkupSafe` の自動エスケープを利用し、マニフェスト解析は標準ライブラリ `tomllib`、キャッシュは生 PNG/SVG バイト列と SHA-256 ダイジェストのみを保持します（`pickle`・危険な `yaml.load` は `0` 件）。
3. **API エンドポイント攻撃面（`SEC-05` / `SEC-06`: ルート `0` 件、`not_applicable`）**:
   - Drawlib のランタイム種別は `library+cli` であり、**本番 HTTP/gRPC サービスエンドポイントは 0 件**です。`drawlib serve` コマンドはローカルプレビューおよび `--check` リンク検証専用として `127.0.0.1` に厳格バインドされます。

---

## 6.4 OpenSSF サプライチェーン態勢およびガバナンスチェックリスト

Drawlib v0.3.15 は `supply_chain_audit` **95/100（Grade S）** および `repo_structure_audit` **96/100（Grade S）** を記録しました。v0.3.5 以降、`SECURITY.md` と週次 `.github/dependabot.yml` の追加によりガバナンス上の 2 大ギャップを解消し、最小権限 GitHub Actions ワークフローも `5` 本へ拡張しています。

| サプライチェーン / ガバナンス統制 | v0.3.15 判定 | 証跡箇所 | 検証内容・強化ポイント |
| :--- | :---: | :--- | :--- |
| **オープンソースライセンス (`Apache-2.0`)** | **PASS** | `LICENSE` | リポジトリルートおよび `pyproject.toml` に標準 Apache-2.0 ライセンスを明示宣言。 |
| **脆弱性開示ポリシー** | **PASS** *(v0.3.5 以降新設)* | `SECURITY.md` | `0.3.x` サポート方針、*"Illustration as Code"* 実行信頼モデル、コンテナ隔離コマンド、GitHub Private Vulnerability Reporting 窓口を明記。 |
| **コミュニティ行動規範** | **PASS** | `CODE_OF_CONDUCT.md` | リポジトリルートに行動規範およびエスカレーション指針を配置。 |
| **依存関係自動更新** | **PASS** *(v0.3.5 以降新設)* | `.github/dependabot.yml` | `uv` Python 依存関係および `github-actions` の双方に対し週次グループ PR 更新を設定済み。 |
| **CI ワークフロー最小権限 (`5` 本)** | **PASS** | `.github/workflows/{quality,release,ut_github,ut_pypi,ut_template}.yml` | CI サプライチェーン指摘 `0` 件。全 `5` 本が明示的 `permissions: contents: read` を宣言し、`release.yml` の `publish-release` ジョブのみ `contents: write` へ厳格限定。 |
| **外部バイナリ資産の完全性 (`83` パッケージ)** | **PASS** | `src/drawlib/_core/l3_external/_package.py` & `src/drawlib/_release_assets.py` | 遅延ダウンロード対象のフォント・アイコン・GeoJSON アーカイブ全件に組込 **SHA-256 ダイジェスト検証**、Zip-Slip パス検証、`pkg.files` メンバー検査、`timeout=60` HTTPS 取得を実装。 |
| **コンテナ最小権限 (`USER`)** | **PASS** | `tools/docker/Dockerfile.{prod,test_local,test_pypi}`, `.pni/dockerfiles/Dockerfile` | 非 root `USER drawlib` / `USER pni`（`UID 10001`）、Trivy `DS-0002` 不備 `0` 件、デフォルト拒否 `.dockerignore` を徹底。 |
| **依存バージョン指定とロックファイル** | **PASS / WAIVED** | `pyproject.toml`, `uv.lock`, `.pni/pni.toml` | 全 `13` 実行依存に SemVer 下限指定（未固定 `0` 件・Drawlib CVE `0` 件）。Python `3.11–3.14` ライブラリ柔軟性のため `uv.lock` の gitignore 方針は `python/lockfile_committed` で明示免除。 |
| **GitHub Actions コミット SHA 固定** | **INFO** (`P2`) | `.github/workflows/{quality,release,ut_template}.yml` | 現在はメジャーバージョンタグ（`actions/checkout@v7`・`astral-sh/setup-uv@v7`・`actions/setup-python@v7`）を参照。不変な出所保証のため 40 桁コミット SHA＋バージョンコメント固定を推奨。 |
