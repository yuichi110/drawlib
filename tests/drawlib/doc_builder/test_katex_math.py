# Copyright (c) 2026 Yuichi Ito (yuichi@yuichi.com)
#
# This software is licensed under the Apache License, Version 2.0.
# For more information, please visit: https://github.com/yuichi110/drawlib
#
# This software is provided "as is", without warranty of any kind,
# express or implied, including but not limited to the warranties of
# merchantability, fitness for a particular purpose and noninfringement.

"""Unit and integration tests for KaTeX math parsing and asset injection."""

from __future__ import annotations

import os
from pathlib import Path

from docx import Document

from drawlib._builder.doc_builder.compiler.docx import build_docx
from drawlib._builder.doc_builder.compiler.html import build_html
from drawlib._builder.doc_builder.katex import (
    KATEX_DISPLAY_CLASS,
    KATEX_INLINE_CLASS,
    get_katex_assets_dir,
    has_math_elements,
    prepare_html_with_katex,
)
from drawlib._builder.doc_builder.parser_md import parse_markdown_to_html
from drawlib._slide.compiler import build_slide


def test_parse_inline_math_and_underscore_preservation() -> None:
    """Inline math preserves underscores without turning them into <em> tags."""
    html = parse_markdown_to_html("Energy is $E = mc^2$ and indices are $a_1 + b_2$.")
    assert f'<span class="{KATEX_INLINE_CLASS}" data-math="E = mc^2">$E = mc^2$</span>' in html
    assert f'<span class="{KATEX_INLINE_CLASS}" data-math="a_1 + b_2">$a_1 + b_2$</span>' in html
    assert "<em>" not in html


def test_parse_inline_math_avoids_currency_and_code_false_positives() -> None:
    """Currency, shell variables, escaped $, and inline code must not trigger math."""
    md = (
        "Prices are $100 and $200, shell var $HOME, spaced $ x + y $, "
        r"escaped \$x\$, and code `$a_1 + b_2$`."
    )
    html = parse_markdown_to_html(md)
    assert not has_math_elements(html)
    assert "$100" in html
    assert "$200" in html
    assert "$HOME" in html


def test_parse_block_and_fenced_math() -> None:
    """Display math (single-line, multi-line, and ```math fence) renders protected divs."""
    md = (
        "$$x^2 + y^2 = z^2$$\n\n"
        "$$\n\\int_0^1 f(x)\\,dx\n$$\n\n"
        "```math\n\\sum_{i=1}^{n} i = \\frac{n(n+1)}{2}\n```\n"
    )
    html = parse_markdown_to_html(md)
    assert html.count(f'<div class="{KATEX_DISPLAY_CLASS}"') == 3
    assert "x^2 + y^2 = z^2" in html
    assert "\\int_0^1 f(x)\\,dx" in html
    assert "\\sum_{i=1}^{n} i" in html


def test_parse_math_escapes_html_characters() -> None:
    """Special HTML characters inside math are safely escaped."""
    html = parse_markdown_to_html("Check $a < b & c > d$.")
    assert 'data-math="a &lt; b &amp; c &gt; d"' in html
    assert "$a &lt; b &amp; c &gt; d$" in html


def test_bundled_katex_assets_present() -> None:
    """Bundled KaTeX directory contains JS, CSS, LICENSE, and WOFF2 fonts."""
    katex_dir = get_katex_assets_dir()
    assert os.path.isfile(os.path.join(katex_dir, "katex.min.js"))
    assert os.path.isfile(os.path.join(katex_dir, "katex.min.css"))
    assert os.path.isfile(os.path.join(katex_dir, "LICENSE"))
    fonts_dir = os.path.join(katex_dir, "fonts")
    assert os.path.isdir(fonts_dir)
    woff2_files = [f for f in os.listdir(fonts_dir) if f.endswith(".woff2")]
    assert len(woff2_files) >= 15


def test_prepare_html_with_katex_only_when_math_exists(tmp_path: Path) -> None:
    """KaTeX assets and tags are injected only when math elements exist."""
    out_dir = tmp_path / "site_out"
    out_dir.mkdir()
    page_path = out_dir / "en" / "index.html"
    page_path.parent.mkdir(parents=True)

    plain_html = "<html><head></head><body><p>Hello $100</p></body></html>"
    res_plain = prepare_html_with_katex(plain_html, str(out_dir), str(page_path))
    assert res_plain == plain_html
    assert not (out_dir / "_assets" / "katex").exists()

    math_html = f'<html><head></head><body><span class="{KATEX_INLINE_CLASS}" data-math="x">$x$</span></body></html>'
    res_math = prepare_html_with_katex(math_html, str(out_dir), str(page_path))
    assert "../_assets/katex/katex.min.css" in res_math
    assert "../_assets/katex/katex.min.js" in res_math
    assert "__DRAWLIB_SKIP_KATEX__" in res_math
    assert (out_dir / "_assets" / "katex" / "katex.min.js").is_file()
    assert (out_dir / "_assets" / "katex" / "fonts" / "KaTeX_Main-Regular.woff2").is_file()


def test_build_html_auto_injects_katex_per_page(tmp_path: Path) -> None:
    """Site HTML build injects KaTeX only on pages containing math."""
    src_dir = tmp_path / "site_src"
    en_dir = src_dir / "en"
    en_dir.mkdir(parents=True)
    (src_dir / "drawlib.toml").write_text(
        '[project]\nname = "math-site"\ntype = "site"\ntitle = "Math Site"\n\n'
        '[i18n]\ndefault_lang = "en"\nlangs = ["en"]\n',
        encoding="utf-8",
    )
    (src_dir / "template.html").write_text(
        "<!DOCTYPE html><html><head><title>{{ title }}</title></head><body>{{ body | safe }}</body></html>",
        encoding="utf-8",
    )
    (src_dir / "style.css").write_text("body { color: #222; }\n", encoding="utf-8")
    (en_dir / "navbar.md").write_text("- [Home](index.md)\n- [Formulas](formulas.md)\n", encoding="utf-8")
    (en_dir / "index.md").write_text("# Home\n\nNo math here, just $100.\n", encoding="utf-8")
    (en_dir / "formulas.md").write_text("# Formulas\n\nPythagoras: $a^2 + b^2 = c^2$.\n", encoding="utf-8")

    out_dir = tmp_path / "site_html"
    build_html(str(src_dir), output_dir=str(out_dir), workers=1)

    index_html = (out_dir / "en" / "index.html").read_text(encoding="utf-8")
    formulas_html = (out_dir / "en" / "formulas.html").read_text(encoding="utf-8")
    assert "katex.min.js" not in index_html
    assert "katex.min.js" in formulas_html
    assert (out_dir / "_assets" / "katex" / "katex.min.js").is_file()


def test_build_slide_injects_katex_when_math_used(tmp_path: Path) -> None:
    """Slide HTML build copies KaTeX assets and injects tags when slides contain math."""
    src_dir = tmp_path / "slide_src"
    en_dir = src_dir / "en"
    en_dir.mkdir(parents=True)
    (src_dir / "drawlib.toml").write_text(
        '[project]\nname = "math-slide"\ntype = "slide"\ntitle = "Math Slide"\n\n'
        '[i18n]\ndefault_lang = "en"\nlangs = ["en"]\n',
        encoding="utf-8",
    )
    (en_dir / "01_intro.md").write_text("# Slide 1\n\nFormula:\n\n$$E = mc^2$$\n", encoding="utf-8")

    out_dir = tmp_path / "slide_html"
    build_slide(str(src_dir), output_dir=str(out_dir), workers=1)

    slide_html = (out_dir / "en" / "index.html").read_text(encoding="utf-8")
    assert "../_assets/katex/katex.min.js" in slide_html
    assert (out_dir / "_assets" / "katex" / "katex.min.js").is_file()


def test_build_docx_preserves_math_as_plain_latex(tmp_path: Path) -> None:
    """DOCX export falls back cleanly to plain LaTeX text without breaking underscores."""
    src_dir = tmp_path / "doc_src"
    en_dir = src_dir / "en"
    en_dir.mkdir(parents=True)
    (src_dir / "drawlib.toml").write_text(
        '[project]\nname = "math-doc"\ntype = "doc"\ntitle = "Math Doc"\n\n'
        '[i18n]\ndefault_lang = "en"\nlangs = ["en"]\n',
        encoding="utf-8",
    )
    (en_dir / "01_math.md").write_text(
        "# Math Fallback\n\nInline $a_1 + b_2$ and block:\n\n$$x_0 + y_1 = z_2$$\n",
        encoding="utf-8",
    )

    out_docx = tmp_path / "math-doc.docx"
    actual_docx = Path(build_docx(str(src_dir), output_file=str(out_docx), workers=1))
    assert actual_docx.is_file()

    doc = Document(str(actual_docx))
    full_text = "\n".join(p.text for p in doc.paragraphs)
    assert "$a_1 + b_2$" in full_text
    assert "$$x_0 + y_1 = z_2$$" in full_text
