# Copyright (c) 2026 Yuichi Ito (yuichi@yuichi.com)
#
# This software is licensed under the Apache License, Version 2.0.
# For more information, please visit: https://github.com/yuichi110/drawlib
#
# This software is provided "as is", without warranty of any kind,
# express or implied, including but not limited to the warranties of
# merchantability, fitness for a particular purpose and noninfringement.

"""Typer sub-application for `drawlib build` commands."""

from __future__ import annotations

import sys
import traceback
from typing import Annotated, Literal

import typer
from rich.console import Console

from drawlib._cli._help import HELP_EPILOG
from drawlib._core.l1_core import drawlib_settings

build_app = typer.Typer(
    name="build",
    help="Compile documentation source directories or execute standalone Python drawing scripts.",
    epilog=HELP_EPILOG,
    no_args_is_help=True,
    context_settings={"help_option_names": ["-h", "--help"]},
)

console = Console()


def _handle_build_error(prefix: str, exc: Exception) -> None:
    """Print formatted error message and exit with status code 1."""
    print(f"{prefix}: {exc}", file=sys.stderr)
    if drawlib_settings.get_logging_mode() in {"verbose", "developer"}:
        traceback.print_exc()
    raise typer.Exit(code=1)


_WORKERS_HELP = (
    "Number of parallel worker processes for diagram rendering ('auto' or positive integer; 1 = sequential)."
)
_STATIC_FRAME_HELP = "Frame ('first', 'last', or integer index) extracted from animated diagrams."


@build_app.command("image", epilog=HELP_EPILOG)
def cmd_build_image(
    input_path: Annotated[
        str,
        typer.Argument(metavar="INPUT", help="Target Python file (.py) or directory containing Python drawing code."),
    ],
    output: Annotated[
        str | None,
        typer.Option("-o", "--output", help="Output image file path or output directory path."),
    ] = None,
    format: Annotated[
        Literal["png", "webp", "gif", "jpg", "pdf"] | None,
        typer.Option("-f", "--format", help="Output image format override (png, webp, gif, jpg, pdf)."),
    ] = None,
    styles: Annotated[
        str | None,
        typer.Option("-s", "--styles", help="Path to Python styles script (e.g. styles.py)."),
    ] = None,
    utils: Annotated[
        str | None,
        typer.Option("-u", "--utils", help="Path to Python utils script (e.g. utils.py)."),
    ] = None,
    grid: Annotated[
        bool,
        typer.Option("-g", "--grid", help="Save companion *_grid.<ext> images with coordinate grid overlaid."),
    ] = False,
    disable_auto_clear: Annotated[
        bool,
        typer.Option(
            "--disable-auto-clear",
            help="Disable clearing canvas per executing drawing code files.",
        ),
    ] = False,
    enable_auto_initialize: Annotated[
        bool,
        typer.Option(
            "--enable-auto-initialize",
            help="Enable initializing canvas per executing drawing code files.",
        ),
    ] = False,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Disable reading and writing the SQLite build image cache."),
    ] = False,
    workers: Annotated[
        str,
        typer.Option("-w", "--workers", help=_WORKERS_HELP),
    ] = "auto",
) -> None:
    """Execute a Python drawing script (.py) or directory containing scripts to generate images."""
    try:
        from drawlib._builder._common import resolve_build_workers  # noqa: PLC0415
        from drawlib._builder.image_builder import build_image  # noqa: PLC0415

        eff_workers = resolve_build_workers(workers)
        executed = build_image(
            input_path=input_path,
            output_path=output,
            format=format,
            styles_path=styles,
            utils_path=utils,
            grid=grid,
            disable_auto_clear=disable_auto_clear,
            enable_auto_initialize=enable_auto_initialize,
            no_cache=no_cache,
            workers=eff_workers,
        )
        print(f"Successfully executed image build for {len(executed)} target(s).")
    except Exception as e:
        _handle_build_error("Build Image Error", e)


@build_app.command("markdown", epilog=HELP_EPILOG)
def cmd_build_markdown(
    input_dir: Annotated[
        str,
        typer.Argument(metavar="DIR", help="Directory containing Markdown (.md) source files."),
    ],
    output: Annotated[
        str | None,
        typer.Option("-o", "--output", help="Output Markdown directory path."),
    ] = None,
    format: Annotated[
        Literal["png", "webp"],
        typer.Option("-f", "--format", help="Image output format for drawlib blocks: png or webp."),
    ] = "png",
    styles: Annotated[
        str | None,
        typer.Option("-s", "--styles", help="Path to Python styles script (e.g. styles.py)."),
    ] = None,
    utils: Annotated[
        str | None,
        typer.Option("-u", "--utils", help="Path to Python utils script (e.g. utils.py)."),
    ] = None,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Disable reading and writing the SQLite build image cache."),
    ] = False,
    workers: Annotated[
        str,
        typer.Option("-w", "--workers", help=_WORKERS_HELP),
    ] = "auto",
) -> None:
    """Compile a directory containing Markdown files with drawlib code blocks into rendered Markdown."""
    try:
        from drawlib._builder._common import resolve_build_workers  # noqa: PLC0415
        from drawlib._builder.doc_builder import build_markdown  # noqa: PLC0415

        eff_workers = resolve_build_workers(workers)
        out_file = build_markdown(
            input_dir=input_dir,
            output_dir=output,
            image_format=format,
            styles_path=styles,
            utils_path=utils,
            no_cache=no_cache,
            workers=eff_workers,
        )
        print(f"Successfully compiled Markdown document(s): {out_file}")
    except Exception as e:
        _handle_build_error("Build Markdown Error", e)


@build_app.command("html", epilog=HELP_EPILOG)
def cmd_build_html(
    input_dir: Annotated[
        str,
        typer.Argument(metavar="DIR", help="Directory containing documentation source files."),
    ],
    output: Annotated[
        str | None,
        typer.Option("-o", "--output", help="Output HTML directory path."),
    ] = None,
    format: Annotated[
        Literal["png", "webp"],
        typer.Option("-f", "--format", help="Image output format for drawlib blocks: png or webp."),
    ] = "png",
    styles: Annotated[
        str | None,
        typer.Option("-s", "--styles", help="Path to Python styles script (e.g. styles.py)."),
    ] = None,
    utils: Annotated[
        str | None,
        typer.Option("-u", "--utils", help="Path to Python utils script (e.g. utils.py)."),
    ] = None,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Disable reading and writing the SQLite build image cache."),
    ] = False,
    workers: Annotated[
        str,
        typer.Option("-w", "--workers", help=_WORKERS_HELP),
    ] = "auto",
) -> None:
    """Compile a Markdown/HTML documentation directory (site, doc, catalog, or jupyter) into a static HTML site."""
    try:
        from drawlib._builder._common import resolve_build_workers  # noqa: PLC0415
        from drawlib._builder.doc_builder import build_html  # noqa: PLC0415

        eff_workers = resolve_build_workers(workers)
        out_file = build_html(
            input_dir=input_dir,
            output_dir=output,
            image_format=format,
            styles_path=styles,
            utils_path=utils,
            no_cache=no_cache,
            workers=eff_workers,
        )
        print(f"Successfully compiled HTML document(s): {out_file}")
    except Exception as e:
        _handle_build_error("Build HTML Error", e)


def _format_multi_locale_build_summary(input_path: str, output: str | None, default_out: str, ext: str) -> str:
    """Return comma-separated paths for all locales when building a doc, slide, or jupyter directory."""
    import os  # noqa: PLC0415

    if not os.path.isdir(input_path):
        return default_out
    from drawlib._builder._common import load_project_manifest  # noqa: PLC0415
    from drawlib._builder.doc_builder.compiler.base import resolve_multi_locale_dest  # noqa: PLC0415

    input_abs = os.path.abspath(input_path)
    manifest = load_project_manifest(input_abs)
    if manifest is None or manifest.i18n is None or manifest.project.type not in {"doc", "slide", "jupyter"}:
        return default_out

    out_root, out_ext = os.path.splitext(default_out)
    default_suffix = f"_{manifest.i18n.default_lang}"
    if out_ext.lower() == ext.lower() and out_root.endswith(default_suffix):
        prefix = out_root[: -len(default_suffix)]
        return ", ".join(f"{prefix}_{lc}{out_ext}" for lc in manifest.i18n.langs)

    dir_name = os.path.basename(input_abs.rstrip(os.sep))
    base_name = dir_name[:-4] if dir_name.endswith("_src") else dir_name
    if not base_name:
        if manifest.project.type == "slide":
            base_name = "slide"
        elif manifest.project.type == "jupyter":
            base_name = "jupyter"
        else:
            base_name = "document"
    default_parent = os.path.dirname(input_abs)
    paths = [resolve_multi_locale_dest(default_parent, base_name, output, lc, ext) for lc in manifest.i18n.langs]
    return ", ".join(paths)


@build_app.command("pdf", epilog=HELP_EPILOG)
def cmd_build_pdf(
    input_path: Annotated[
        str,
        typer.Argument(
            metavar="INPUT",
            help="Directory containing doc/slide/jupyter project, or a single Markdown (.md) / HTML file.",
        ),
    ],
    output: Annotated[
        str | None,
        typer.Option(
            "-o",
            "--output",
            help="Output PDF file path (or base path/directory for doc/slide/jupyter projects).",
        ),
    ] = None,
    page_break: Annotated[
        bool,
        typer.Option("--page-break/--no-page-break", help="Insert CSS page breaks between merged chapters/notebooks."),
    ] = True,
    generate_index: Annotated[
        bool | None,
        typer.Option(
            "--generate-index/--no-generate-index",
            help=(
                "Generate a Table of Contents (doc: between 1st & 2nd chapters, default off; "
                "jupyter: auto-generated on page 1 with [project].title, default on)."
            ),
        ),
    ] = None,
    title: Annotated[
        str | None,
        typer.Option("--title", help="Document title override for the merged PDF."),
    ] = None,
    static_frame: Annotated[
        str,
        typer.Option("--static-frame", help=_STATIC_FRAME_HELP),
    ] = "last",
    styles: Annotated[
        str | None,
        typer.Option("-s", "--styles", help="Path to Python styles script (e.g. styles.py)."),
    ] = None,
    utils: Annotated[
        str | None,
        typer.Option("-u", "--utils", help="Path to Python utils script (e.g. utils.py)."),
    ] = None,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Disable reading and writing the SQLite build image cache."),
    ] = False,
    timestamp: Annotated[
        bool,
        typer.Option(
            "--timestamp",
            help="Include current build timestamp in PDF metadata instead of normalizing it.",
        ),
    ] = False,
    workers: Annotated[
        str,
        typer.Option("-w", "--workers", help=_WORKERS_HELP),
    ] = "auto",
) -> None:
    """Compile a doc, slide, or jupyter project (or single Markdown/HTML file) into a print-ready vector PDF."""
    try:
        from drawlib._builder._common import parse_static_frame, resolve_build_workers  # noqa: PLC0415
        from drawlib._builder.doc_builder import build_pdf  # noqa: PLC0415

        eff_workers = resolve_build_workers(workers)
        eff_static_frame = parse_static_frame(static_frame)
        out_file = build_pdf(
            input_path=input_path,
            output_file=output,
            page_break=page_break,
            generate_index=generate_index,
            title=title,
            static_frame=eff_static_frame,
            styles_path=styles,
            utils_path=utils,
            no_cache=no_cache,
            timestamp=timestamp,
            workers=eff_workers,
        )
        summary = _format_multi_locale_build_summary(input_path, output, out_file, ".pdf")
        print(f"Successfully compiled PDF document: {summary}")
    except Exception as e:
        _handle_build_error("Build PDF Error", e)


@build_app.command("docx", epilog=HELP_EPILOG)
def cmd_build_docx(
    input_path: Annotated[
        str,
        typer.Argument(
            metavar="INPUT",
            help="Directory containing Markdown chapters or a single Markdown file (.md).",
        ),
    ],
    output: Annotated[
        str | None,
        typer.Option(
            "-o",
            "--output",
            help="Output MS Word (.docx) file path (or base path/directory for multi-locale doc).",
        ),
    ] = None,
    page_break: Annotated[
        bool,
        typer.Option("--page-break/--no-page-break", help="Insert page breaks between merged chapters."),
    ] = True,
    generate_index: Annotated[
        bool,
        typer.Option(
            "--generate-index/--no-generate-index",
            help="Generate an index (Table of Contents) and insert it between the 1st and 2nd documents.",
        ),
    ] = False,
    title: Annotated[
        str | None,
        typer.Option("--title", help="Document title override for the merged Word document."),
    ] = None,
    dpi: Annotated[
        int,
        typer.Option("--dpi", help="Rasterization DPI for embedded drawlib diagrams."),
    ] = 200,
    static_frame: Annotated[
        str,
        typer.Option("--static-frame", help=_STATIC_FRAME_HELP),
    ] = "last",
    styles: Annotated[
        str | None,
        typer.Option("-s", "--styles", help="Path to Python styles script (e.g. styles.py)."),
    ] = None,
    utils: Annotated[
        str | None,
        typer.Option("-u", "--utils", help="Path to Python utils script (e.g. utils.py)."),
    ] = None,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Disable reading and writing the SQLite build image cache."),
    ] = False,
    timestamp: Annotated[
        bool,
        typer.Option(
            "--timestamp",
            help="Include current build timestamp in Word metadata instead of normalizing it.",
        ),
    ] = False,
    workers: Annotated[
        str,
        typer.Option("-w", "--workers", help=_WORKERS_HELP),
    ] = "auto",
) -> None:
    """Compile Markdown chapters or a single Markdown file into an editable MS Word (.docx) document."""
    try:
        from drawlib._builder._common import parse_static_frame, resolve_build_workers  # noqa: PLC0415
        from drawlib._builder.doc_builder import build_docx  # noqa: PLC0415

        eff_workers = resolve_build_workers(workers)
        eff_static_frame = parse_static_frame(static_frame)
        out_file = build_docx(
            input_path=input_path,
            output_file=output,
            page_break=page_break,
            generate_index=generate_index,
            title=title,
            dpi=dpi,
            static_frame=eff_static_frame,
            styles_path=styles,
            utils_path=utils,
            no_cache=no_cache,
            timestamp=timestamp,
            workers=eff_workers,
        )
        summary = _format_multi_locale_build_summary(input_path, output, out_file, ".docx")
        print(f"Successfully compiled Word document: {summary}")
    except Exception as e:
        _handle_build_error("Build Word Error", e)


@build_app.command("slide", epilog=HELP_EPILOG)
def cmd_build_slide(
    input_dir: Annotated[
        str,
        typer.Argument(metavar="DIR", help="Directory containing Markdown (.md) slide files."),
    ],
    output: Annotated[
        str | None,
        typer.Option("-o", "--output", help="Output directory path for the presentation deck."),
    ] = None,
    theme: Annotated[
        str | None,
        typer.Option("-t", "--theme", help="CSS theme preset (google, default, google-dark, default-dark)."),
    ] = None,
    format: Annotated[
        Literal["svg", "webp", "png"],
        typer.Option("-f", "--format", help="Default image format for embedded diagrams: svg, webp, or png."),
    ] = "svg",
    styles: Annotated[
        str | None,
        typer.Option("-s", "--styles", help="Path to Python styles script (e.g. styles.py)."),
    ] = None,
    utils: Annotated[
        str | None,
        typer.Option("-u", "--utils", help="Path to Python utils script (e.g. utils.py)."),
    ] = None,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Disable reading and writing the SQLite build image cache."),
    ] = False,
    workers: Annotated[
        str,
        typer.Option("-w", "--workers", help=_WORKERS_HELP),
    ] = "auto",
) -> None:
    """Compile a directory of Markdown slide files into a standalone HTML presentation deck."""
    try:
        from drawlib._builder._common import resolve_build_workers  # noqa: PLC0415
        from drawlib._slide import build_slide  # noqa: PLC0415

        eff_workers = resolve_build_workers(workers)
        out_file = build_slide(
            input_dir=input_dir,
            output_dir=output,
            theme=theme,
            image_format=format,
            styles_path=styles,
            utils_path=utils,
            no_cache=no_cache,
            workers=eff_workers,
        )
        print(f"Successfully compiled presentation deck: {out_file}")
    except Exception as e:
        _handle_build_error("Build Slide Error", e)


@build_app.command("pptx", epilog=HELP_EPILOG)
def cmd_build_pptx(
    input_dir: Annotated[
        str,
        typer.Argument(metavar="DIR", help="Directory containing Markdown (.md) slide files."),
    ],
    output: Annotated[
        str | None,
        typer.Option(
            "-o",
            "--output",
            help="Output MS PowerPoint (.pptx) file path (or base path/directory for slide projects).",
        ),
    ] = None,
    theme: Annotated[
        str | None,
        typer.Option("-t", "--theme", help="CSS theme preset (google, default, google-dark, default-dark)."),
    ] = None,
    title: Annotated[
        str | None,
        typer.Option("--title", help="Presentation title override for PowerPoint metadata."),
    ] = None,
    dpi: Annotated[
        int,
        typer.Option("--dpi", help="Rasterization DPI for embedded drawlib diagrams."),
    ] = 240,
    static_frame: Annotated[
        str,
        typer.Option("--static-frame", help=_STATIC_FRAME_HELP),
    ] = "last",
    styles: Annotated[
        str | None,
        typer.Option("-s", "--styles", help="Path to Python styles script (e.g. styles.py)."),
    ] = None,
    utils: Annotated[
        str | None,
        typer.Option("-u", "--utils", help="Path to Python utils script (e.g. utils.py)."),
    ] = None,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Disable reading and writing the SQLite build image cache."),
    ] = False,
    timestamp: Annotated[
        bool,
        typer.Option(
            "--timestamp",
            help="Include current build timestamp in PowerPoint metadata instead of normalizing it.",
        ),
    ] = False,
    workers: Annotated[
        str,
        typer.Option("-w", "--workers", help=_WORKERS_HELP),
    ] = "auto",
) -> None:
    """Compile a directory of Markdown slide files into an editable MS PowerPoint (.pptx) deck."""
    try:
        from drawlib._builder._common import parse_static_frame, resolve_build_workers  # noqa: PLC0415
        from drawlib._slide import build_pptx  # noqa: PLC0415

        eff_workers = resolve_build_workers(workers)
        eff_static_frame = parse_static_frame(static_frame)
        out_file = build_pptx(
            input_dir=input_dir,
            output_file=output,
            title=title,
            theme=theme,
            dpi=dpi,
            static_frame=eff_static_frame,
            styles_path=styles,
            utils_path=utils,
            no_cache=no_cache,
            timestamp=timestamp,
            workers=eff_workers,
        )
        summary = _format_multi_locale_build_summary(input_dir, output, out_file, ".pptx")
        print(f"Successfully compiled PowerPoint presentation: {summary}")
    except Exception as e:
        _handle_build_error("Build PowerPoint Error", e)


@build_app.command("jupyter", epilog=HELP_EPILOG)
def cmd_build_jupyter(
    input_path: Annotated[
        str,
        typer.Argument(
            metavar="INPUT",
            help="Jupyter project root directory (containing drawlib.toml) or single Markdown (.md) file.",
        ),
    ],
    output: Annotated[
        str | None,
        typer.Option(
            "-o",
            "--output",
            help="Output directory path (or .ipynb file path for single-file build).",
        ),
    ] = None,
    format: Annotated[
        Literal["png", "webp"],
        typer.Option("-f", "--format", help="Image output format for drawlib blocks: png or webp."),
    ] = "png",
    styles: Annotated[
        str | None,
        typer.Option("-s", "--styles", help="Path to Python styles script (e.g. styles.py)."),
    ] = None,
    utils: Annotated[
        str | None,
        typer.Option("-u", "--utils", help="Path to Python utils script (e.g. utils.py)."),
    ] = None,
    execute: Annotated[
        bool | None,
        typer.Option(
            "--execute/--no-execute",
            help="Execute notebook code cells sequentially in-process to verify zero errors and [Geometry Warning].",
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            help="Execute all notebook cells in-process to verify zero errors without writing output files.",
        ),
    ] = False,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Disable reading and writing the SQLite build image cache."),
    ] = False,
    workers: Annotated[
        str,
        typer.Option("-w", "--workers", help=_WORKERS_HELP),
    ] = "auto",
) -> None:
    """Compile Markdown sources into self-contained Jupyter Notebooks (.ipynb) and run AI Dry-Run cell verification."""
    try:
        from drawlib._builder._common import resolve_build_workers  # noqa: PLC0415
        from drawlib._builder.doc_builder import build_jupyter  # noqa: PLC0415

        eff_workers = resolve_build_workers(workers)
        out_path = build_jupyter(
            input_path=input_path,
            output_dir=output,
            image_format=format,
            styles_path=styles,
            utils_path=utils,
            no_cache=no_cache,
            execute=execute,
            dry_run=dry_run,
            workers=eff_workers,
        )
        if dry_run:
            print(f"Successfully verified Jupyter notebook cell execution (dry-run): {out_path}")
        else:
            print(f"Successfully compiled Jupyter notebook(s): {out_path}")
    except Exception as e:
        _handle_build_error("Build Jupyter Error", e)
