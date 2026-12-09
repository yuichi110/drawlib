# Copyright (c) 2026 Yuichi Ito (yuichi@yuichi.com)
#
# This software is licensed under the Apache License, Version 2.0.
# For more information, please visit: https://github.com/yuichi110/drawlib
#
# This software is provided "as is", without warranty of any kind,
# express or implied, including but not limited to the warranties of
# merchantability, fitness for a particular purpose and noninfringement.

"""Automated dry-run and structure verification tests for official docs_src/jupyter notebooks."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from drawlib.tools import build_html, build_jupyter, build_pdf

PROJECT_ROOT = Path(__file__).resolve().parents[3]
JUPYTER_SRC_DIR = PROJECT_ROOT / "docs_src" / "jupyter"


def test_official_jupyter_docs_dry_run(tmp_path: Path) -> None:
    """Verify all official EN/JA notebooks in docs_src/jupyter execute cleanly in dry-run mode."""
    if not JUPYTER_SRC_DIR.is_dir():
        pytest.skip("docs_src/jupyter not present in clean-room container.")
    out_dir = tmp_path / "jupyter_out"
    build_jupyter(str(JUPYTER_SRC_DIR), output_dir=str(out_dir), dry_run=True, execute=True)


def test_official_jupyter_docs_build_outputs(tmp_path: Path) -> None:
    """Verify build_jupyter (.ipynb only) and build_html (HTML + bundled .ipynb) for docs_src/jupyter."""
    if not JUPYTER_SRC_DIR.is_dir():
        pytest.skip("docs_src/jupyter not present in clean-room container.")
    # 1. Standalone .ipynb-only build via build_jupyter()
    ipynb_only_dir = tmp_path / "docs_jupyter_ipynb"
    build_jupyter(str(JUPYTER_SRC_DIR), output_dir=str(ipynb_only_dir), execute=True)
    assert not (ipynb_only_dir / "index.html").exists()
    assert not (ipynb_only_dir / "images").exists()
    for lang in ("en", "ja"):
        assert len(list((ipynb_only_dir / lang).glob("*.ipynb"))) == 6
        assert len(list((ipynb_only_dir / lang).glob("*.html"))) == 0

    # 2. Full HTML preview + bundled .ipynb via build_html()
    out_dir = tmp_path / "docs_jupyter_html"
    build_html(str(JUPYTER_SRC_DIR), output_dir=str(out_dir))

    for lang in ("en", "ja"):
        lang_dir = out_dir / lang
        assert lang_dir.is_dir()
        ipynb_files = sorted(lang_dir.glob("*.ipynb"))
        assert len(ipynb_files) == 6
        for ipynb_path in ipynb_files:
            nb = json.loads(ipynb_path.read_text(encoding="utf-8"))
            assert nb["nbformat"] == 4
            assert nb["nbformat_minor"] == 5
            assert len(nb["cells"]) >= 4
            # First cell has self-contained official Open in Colab SVG badge AND Base64 Hero diagram
            assert nb["cells"][0]["cell_type"] == "markdown"
            first_md = "".join(nb["cells"][0]["source"])
            assert "colab.research.google.com/github/yuichi110/drawlib/blob/main/docs/jupyter/" in first_md
            assert "data:image/svg+xml;base64," in first_md
            assert "colab-badge.svg" not in first_md
            assert '<img src="data:image/png;base64,' in first_md
            # Second cell is explicit !pip install -q drawlib code cell authored in Markdown
            assert nb["cells"][1]["cell_type"] == "code"
            setup_src = "".join(nb["cells"][1]["source"])
            assert "!pip install -q drawlib" in setup_src
            # Zero external image URLs or cell attachments across all Markdown cells
            all_md_src = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown")
            assert "https://www.drawlib.com/jupyter/images/" not in all_md_src
            for cell in nb["cells"]:
                assert "attachments" not in cell
                if cell["cell_type"] == "code":
                    assert cell["outputs"] == []
                    assert cell["execution_count"] is None

            # Companion HTML preview must contain rendered Out[n] figures
            html_path = ipynb_path.with_suffix(".html")
            assert html_path.is_file()
            html_text = html_path.read_text(encoding="utf-8")
            assert "nb-output-figure" in html_text, f"{html_path.name} missing rendered output figure in HTML"

    # 3. Merged PDF report via build_pdf() (verify Page 1 Agenda + 6 chapters in ASCII order per locale)
    captured_pdfs: dict[str, str] = {}

    def _fake_pdf(html_content: str, output_path: str, timestamp: bool = False) -> None:
        _ = timestamp
        captured_pdfs[output_path] = html_content
        Path(output_path).write_bytes(b"%PDF-1.4\n%mock\n")

    with patch("drawlib._builder.doc_builder.compiler.jupyter.export_html_to_pdf", side_effect=_fake_pdf):
        pdf_en = build_pdf(str(JUPYTER_SRC_DIR), str(tmp_path / "official_jupyter.pdf"), workers=1)

    assert Path(pdf_en) == tmp_path / "official_jupyter_en.pdf"
    pdf_ja = str(tmp_path / "official_jupyter_ja.pdf")
    assert set(captured_pdfs.keys()) == {pdf_en, pdf_ja}
    for lang, path_str, toc_heading in (
        ("en", pdf_en, "<h2>Table of Contents</h2>"),
        ("ja", pdf_ja, "<h2>目次</h2>"),
    ):
        html_body = captured_pdfs[path_str].split("<body", 1)[1]
        assert "Drawlib Interactive Notebooks" in html_body, f"Missing project title in {lang} PDF"
        assert toc_heading in html_body
        assert html_body.count('class="pdf-chapter jupyter-pdf-chapter"') == 6
        assert "drawlib-code-fold" not in html_body
        assert 'loading="lazy"' not in html_body
        assert "nb-toolbar" not in html_body
