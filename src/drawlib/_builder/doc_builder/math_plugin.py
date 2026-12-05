# Copyright (c) 2026 Yuichi Ito (yuichi@yuichi.com)
#
# This software is licensed under the Apache License, Version 2.0.
# For more information, please visit: https://github.com/yuichi110/drawlib
#
# This software is provided "as is", without warranty of any kind,
# express or implied, including but not limited to the warranties of
# merchantability, fitness for a particular purpose and noninfringement.

"""Markdown-it plugin for inline ($...$) and block ($$...$$, ```math) LaTeX math."""

from __future__ import annotations

import html
from collections.abc import Sequence

from markdown_it import MarkdownIt
from markdown_it.renderer import RendererHTML, RendererProtocol
from markdown_it.rules_block import StateBlock
from markdown_it.rules_inline import StateInline
from markdown_it.token import Token
from markdown_it.utils import EnvType, OptionsDict


def _is_valid_inline_delim(state: StateInline, pos: int) -> tuple[bool, bool]:
    """Check whether a '$' delimiter at ``pos`` can open and/or close inline math."""
    max_pos = state.posMax
    prev_char = state.src[pos - 1] if pos > 0 else " "
    next_char = state.src[pos + 1] if pos + 1 < max_pos else " "

    can_open = next_char not in (" ", "\t", "\n", "\r")
    if prev_char in (" ", "\t", "\n", "\r") and next_char in (",", ".", ":", ";", "!", "?", ")", "]"):
        can_open = False
    can_close = prev_char not in (" ", "\t", "\n", "\r")
    if next_char.isdigit():
        can_close = False
    return can_open, can_close


def _find_inline_closing(state: StateInline, start: int) -> int | None:
    """Find closing '$' index for inline math starting at ``start``, or None."""
    max_pos = state.posMax
    match = start + 1
    while match < max_pos:
        ch = state.src[match]
        if ch in ("\n", "`"):
            return None
        if ch == "\\":
            match += 2
            continue
        if ch == "$":
            if match + 1 < max_pos and state.src[match + 1] == "$":
                return None
            _, can_close = _is_valid_inline_delim(state, match)
            return match if (can_close and match > start + 1) else None
        match += 1
    return None


def _math_inline(state: StateInline, silent: bool) -> bool:
    """Parse Pandoc-style inline math ``$...$`` while avoiding currency false positives."""
    pos = state.pos
    max_pos = state.posMax
    if state.src[pos] != "$" or (pos + 1 < max_pos and state.src[pos + 1] == "$"):
        return False

    can_open, _ = _is_valid_inline_delim(state, pos)
    if not can_open:
        return False

    match = _find_inline_closing(state, pos)
    if match is None:
        return False

    if not silent:
        token = state.push("math_inline", "math", 0)
        token.markup = "$"
        token.content = state.src[pos + 1 : match]

    state.pos = match + 1
    return True


def _emit_math_block_token(
    state: StateBlock,
    start_line: int,
    next_line: int,
    content: str,
) -> None:
    """Push a ``math_block`` token and advance block state."""
    state.line = next_line
    token = state.push("math_block", "math", 0)
    token.block = True
    token.content = content
    token.map = [start_line, state.line]
    token.markup = "$$"


def _find_multiline_math_end(state: StateBlock, start_line: int, end_line: int) -> int | None:
    """Find closing '$$' line index for multi-line block math, or None."""
    next_line = start_line
    while next_line + 1 < end_line:
        next_line += 1
        line_start = state.bMarks[next_line] + state.tShift[next_line]
        line_max = state.eMarks[next_line]
        if line_start < line_max and state.sCount[next_line] < state.blkIndent:
            return None
        if state.src[line_start:line_max].strip() == "$$":
            return next_line
    return None


def _math_block(state: StateBlock, start_line: int, end_line: int, silent: bool) -> bool:
    """Parse block math delimited by ``$$ ... $$``."""
    start_pos = state.bMarks[start_line] + state.tShift[start_line]
    max_pos = state.eMarks[start_line]

    if (
        state.sCount[start_line] - state.blkIndent >= 4
        or start_pos + 2 > max_pos
        or state.src[start_pos : start_pos + 2] != "$$"
    ):
        return False

    trimmed_first = state.src[start_pos + 2 : max_pos].strip()
    if trimmed_first.endswith("$$") and len(trimmed_first) > 2:
        inner = trimmed_first[:-2].strip()
        if not inner:
            return False
        if not silent:
            _emit_math_block_token(state, start_line, start_line + 1, inner)
        return True

    if trimmed_first != "":
        return False

    end_match = _find_multiline_math_end(state, start_line, end_line)
    if end_match is None:
        return False

    if not silent:
        content_lines = [state.src[state.bMarks[ln] : state.eMarks[ln]] for ln in range(start_line + 1, end_match)]
        _emit_math_block_token(state, start_line, end_match + 1, "\n".join(content_lines).strip("\n"))
    return True


def render_math_inline_html(latex: str) -> str:
    """Render an inline math LaTeX string as a protected HTML span for KaTeX."""
    escaped = html.escape(latex, quote=True)
    return f'<span class="drawlib-math-inline" data-math="{escaped}">${escaped}$</span>'


def render_math_block_html(latex: str) -> str:
    """Render a display math LaTeX string as a protected HTML div for KaTeX."""
    escaped = html.escape(latex, quote=True)
    return f'<div class="drawlib-math-display" data-math="{escaped}">$${escaped}$$</div>\n'


def _render_math_inline(
    _self: RendererProtocol,
    tokens: Sequence[Token],
    idx: int,
    _options: OptionsDict,
    _env: EnvType,
) -> str:
    return render_math_inline_html(tokens[idx].content)


def _render_math_block(
    _self: RendererProtocol,
    tokens: Sequence[Token],
    idx: int,
    _options: OptionsDict,
    _env: EnvType,
) -> str:
    return render_math_block_html(tokens[idx].content)


def register_math_plugin(md: MarkdownIt) -> None:
    """Register inline ($...$) and block ($$...$$, ```math) math rules on a MarkdownIt instance."""
    md.inline.ruler.after("backticks", "math_inline", _math_inline)
    md.block.ruler.before(
        "fence",
        "math_block",
        _math_block,
        {"alt": ["paragraph", "reference", "blockquote", "list"]},
    )
    md.add_render_rule("math_inline", _render_math_inline)
    md.add_render_rule("math_block", _render_math_block)

    renderer = md.renderer
    if isinstance(renderer, RendererHTML):
        orig_fence = renderer.rules.get("fence")

        def _fence_with_math(
            _self: RendererProtocol,
            tokens: Sequence[Token],
            idx: int,
            options: OptionsDict,
            env: EnvType,
        ) -> str:
            token = tokens[idx]
            if (token.info or "").strip().lower() == "math":
                return render_math_block_html(token.content.strip("\n"))
            if orig_fence is not None:
                return orig_fence(tokens, idx, options, env)
            return renderer.fence(tokens, idx, options, env)

        md.add_render_rule("fence", _fence_with_math)
