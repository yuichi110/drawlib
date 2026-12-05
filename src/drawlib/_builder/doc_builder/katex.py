# Copyright (c) 2026 Yuichi Ito (yuichi@yuichi.com)
#
# This software is licensed under the Apache License, Version 2.0.
# For more information, please visit: https://github.com/yuichi110/drawlib
#
# This software is provided "as is", without warranty of any kind,
# express or implied, including but not limited to the warranties of
# merchantability, fitness for a particular purpose and noninfringement.

"""Bundled KaTeX asset management and HTML head injection helpers."""

from __future__ import annotations

import html as html_lib
import importlib.resources
import os
import shutil
from pathlib import Path

KATEX_INLINE_CLASS = "drawlib-math-inline"
KATEX_DISPLAY_CLASS = "drawlib-math-display"
_KATEX_SENTINEL = "katex.min.js"


def get_katex_assets_dir() -> str:
    """Return the absolute path to the bundled KaTeX assets directory."""
    res = importlib.resources.files("drawlib._templates").joinpath("assets", "katex")
    return str(res)


def has_math_elements(html_text: str) -> bool:
    """Return True if the HTML string contains any rendered Drawlib math placeholders."""
    return KATEX_INLINE_CLASS in html_text or KATEX_DISPLAY_CLASS in html_text


def copy_katex_assets(dest_dir: str) -> str:
    """Copy bundled KaTeX JS, CSS, LICENSE, and WOFF2 fonts to ``dest_dir``.

    Args:
        dest_dir (str): Destination directory path (e.g. ``<out_dir>/_assets/katex``).

    Returns:
        str: Absolute path to ``dest_dir``.
    """
    src_dir = get_katex_assets_dir()
    dest_abs = os.path.abspath(dest_dir)
    if not os.path.isdir(src_dir):
        raise FileNotFoundError(f"Bundled KaTeX assets directory not found: '{src_dir}'")

    os.makedirs(dest_abs, exist_ok=True)
    for fname in ("katex.min.js", "katex.min.css", "LICENSE"):
        src_file = os.path.join(src_dir, fname)
        if os.path.isfile(src_file):
            shutil.copy2(src_file, os.path.join(dest_abs, fname))

    src_fonts = os.path.join(src_dir, "fonts")
    dest_fonts = os.path.join(dest_abs, "fonts")
    if os.path.isdir(src_fonts):
        os.makedirs(dest_fonts, exist_ok=True)
        for font_name in os.listdir(src_fonts):
            if font_name.endswith(".woff2"):
                shutil.copy2(os.path.join(src_fonts, font_name), os.path.join(dest_fonts, font_name))

    return dest_abs


def build_katex_head_html(katex_base_href: str) -> str:
    """Build HTML ``<link>`` and ``<script>`` tags to render Drawlib math elements with KaTeX.

    Args:
        katex_base_href (str): Relative URL or ``file://`` URI to the KaTeX assets directory
            (without trailing slash).

    Returns:
        str: HTML snippet suitable for injection before ``</head>``.
    """
    base = katex_base_href.rstrip("/")
    esc_css = html_lib.escape(f"{base}/katex.min.css", quote=True)
    esc_js = html_lib.escape(f"{base}/katex.min.js", quote=True)
    selector = f".{KATEX_INLINE_CLASS}, .{KATEX_DISPLAY_CLASS}"
    return (
        f'    <link rel="stylesheet" href="{esc_css}">\n'
        f'    <script defer src="{esc_js}"></script>\n'
        "    <script>\n"
        "        document.addEventListener('DOMContentLoaded', function() {\n"
        "            if (window.__DRAWLIB_SKIP_KATEX__ || typeof katex === 'undefined') return;\n"
        f"            document.querySelectorAll('{selector}').forEach(function(el) {{\n"
        "                var tex = el.getAttribute('data-math');\n"
        "                if (tex === null) return;\n"
        f"                var isDisplay = el.classList.contains('{KATEX_DISPLAY_CLASS}');\n"
        "                katex.render(tex, el, { displayMode: isDisplay, throwOnError: false });\n"
        "            });\n"
        "        });\n"
        "    </script>\n"
        "    <style>\n"
        f"        .{KATEX_DISPLAY_CLASS} {{\n"
        "            overflow-x: auto; overflow-y: hidden; margin: 1em 0; text-align: center;\n"
        "        }\n"
        "    </style>"
    )


def inject_katex_into_html(html_text: str, katex_base_href: str) -> str:
    """Inject KaTeX assets into ``<head>`` if math elements exist and KaTeX is not already loaded."""
    if not has_math_elements(html_text) or _KATEX_SENTINEL in html_text:
        return html_text
    if "</head>" not in html_text:
        return html_text
    head_snippet = build_katex_head_html(katex_base_href)
    return html_text.replace("</head>", f"{head_snippet}\n</head>", 1)


def get_katex_file_uri() -> str:
    """Return a ``file://`` URI pointing to the bundled KaTeX assets directory."""
    return Path(get_katex_assets_dir()).resolve().as_uri()


def prepare_html_with_katex(html_text: str, out_dir_abs: str, dest_abs: str) -> str:
    """Ensure KaTeX assets exist under ``<out_dir_abs>/_assets/katex`` and inject tags if math exists."""
    if not has_math_elements(html_text):
        return html_text
    katex_dir = os.path.join(os.path.abspath(out_dir_abs), "_assets", "katex")
    if not os.path.isfile(os.path.join(katex_dir, "katex.min.js")):
        copy_katex_assets(katex_dir)
    rel_katex_href = os.path.relpath(katex_dir, os.path.dirname(os.path.abspath(dest_abs))).replace(os.sep, "/")
    return inject_katex_into_html(html_text, rel_katex_href)
