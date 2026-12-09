# Copyright (c) 2026 Yuichi Ito (yuichi@yuichi.com)
#
# This software is licensed under the Apache License, Version 2.0.
# For more information, please visit: https://github.com/yuichi110/drawlib
#
# This software is provided "as is", without warranty of any kind,
# express or implied, including but not limited to the warranties of
# merchantability, fitness for a particular purpose and noninfringement.

"""PDF document compiler for drawlib."""

from __future__ import annotations

import os
import tempfile
from typing import Literal

from drawlib._builder._common import (
    BlockRenderJob,
    BuildImageCache,
    ProjectManifest,
    collect_standard_document_block_jobs,
    find_project_manifest,
    load_project_manifest,
    parse_static_frame,
    prerender_document_blocks,
    resolve_build_workers,
    resolve_styles_and_utils,
)
from drawlib._builder.doc_builder.compiler.base import (
    require_directory,
    resolve_doc_locale_and_root,
    resolve_multi_locale_dest,
    resolve_template_and_css,
)
from drawlib._builder.doc_builder.exporter_pdf import export_html_file_to_pdf, export_html_to_pdf
from drawlib._builder.doc_builder.i18n import validate_i18n_project
from drawlib._builder.doc_builder.merger import build_merged_html, expand_input_files


def _build_i18n_doc_pdfs(
    *,
    input_dir_abs: str,
    manifest: ProjectManifest,
    output_file: str | None,
    base_name: str,
    title: str | None,
    page_break: bool,
    generate_index: bool,
    styles_path: str | None,
    utils_path: str | None,
    no_cache: bool,
    timestamp: bool,
    static_frame: Literal["first", "last"] | int = "last",
    workers: int = 1,
) -> str:
    """Compile all locales of a ``doc`` project into ``<base>_<lang>.pdf`` files."""
    if manifest.i18n is None:
        raise ValueError(f'Expected "[i18n]" configuration in "{input_dir_abs}/drawlib.toml".')

    validate_i18n_project(input_dir_abs, manifest.i18n, project_type="doc")
    template_file, css_file = resolve_template_and_css(input_dir_abs)
    cache = BuildImageCache(enabled=not no_cache)
    default_parent = os.path.dirname(input_dir_abs)
    generated_paths: dict[str, str] = {}
    locale_styles_utils: dict[str, tuple[str | None, str | None]] = {
        lang: resolve_styles_and_utils(os.path.join(input_dir_abs, lang), styles_path, utils_path)
        for lang in manifest.i18n.langs
    }

    if workers > 1:
        pdf_jobs: list[BlockRenderJob] = []
        for lang in manifest.i18n.langs:
            lang_dir_abs = os.path.join(input_dir_abs, lang)
            loc_styles, loc_utils = locale_styles_utils[lang]
            for s_abs in expand_input_files([lang_dir_abs]):
                is_md_doc = s_abs.lower().endswith((".md", ".markdown"))
                pdf_jobs.extend(
                    collect_standard_document_block_jobs(
                        src_abs=s_abs,
                        dest_abs=None,
                        is_md=is_md_doc,
                        image_format="png",
                        embed_images=True,
                        styles_path=loc_styles,
                        utils_path=loc_utils,
                        project_root=input_dir_abs,
                        require_file=True,
                        no_cache_global=no_cache,
                    )
                )
        prerender_document_blocks(pdf_jobs, cache=cache, workers=workers)

    for lang in manifest.i18n.langs:
        lang_dir_abs = os.path.join(input_dir_abs, lang)
        loc_styles, loc_utils = locale_styles_utils[lang]
        merged_html, _ = build_merged_html(
            inputs=[lang_dir_abs],
            title=title,
            page_break=page_break,
            generate_index=generate_index,
            styles_path=loc_styles,
            utils_path=loc_utils,
            css_path=css_file,
            template_path=template_file,
            no_cache=no_cache,
            lang=lang,
            project_root=input_dir_abs,
            cache=cache,
            static_frame=static_frame,
            workers=1,
        )
        dest_abs = resolve_multi_locale_dest(default_parent, base_name, output_file, lang, ".pdf")
        os.makedirs(os.path.dirname(dest_abs), exist_ok=True)
        export_html_to_pdf(merged_html, dest_abs, timestamp=timestamp)
        generated_paths[lang] = dest_abs

    return generated_paths[manifest.i18n.default_lang]


def _build_i18n_slide_pdfs(
    *,
    input_dir_abs: str,
    manifest: ProjectManifest,
    output_file: str | None,
    default_stem: str,
    title: str | None,
    styles_path: str | None,
    utils_path: str | None,
    no_cache: bool,
    timestamp: bool,
    static_frame: Literal["first", "last"] | int = "last",
    workers: int = 1,
) -> str:
    """Compile all locales of a ``slide`` project into ``<stem>_<lang>.pdf`` files."""
    from drawlib._slide import build_slide  # noqa: PLC0415

    if manifest.i18n is None:
        raise ValueError(f'Expected "[i18n]" configuration in "{input_dir_abs}/drawlib.toml".')

    default_base_dir = os.path.dirname(input_dir_abs)
    generated_paths: dict[str, str] = {}

    with tempfile.TemporaryDirectory() as stage_dir:
        build_slide(
            input_dir_abs,
            output_dir=stage_dir,
            title=title,
            static_frame=static_frame,
            styles_path=styles_path,
            utils_path=utils_path,
            no_cache=no_cache,
            workers=workers,
        )
        for lang in manifest.i18n.langs:
            dest_abs = resolve_multi_locale_dest(default_base_dir, default_stem, output_file, lang, ".pdf")
            os.makedirs(os.path.dirname(dest_abs), exist_ok=True)
            locale_index_html = os.path.join(stage_dir, lang, "index.html")
            export_html_file_to_pdf(
                locale_index_html,
                dest_abs,
                timestamp=timestamp,
                prefer_css_page_size=True,
            )
            generated_paths[lang] = dest_abs

    return generated_paths[manifest.i18n.default_lang]


def _compile_single_file_pdf(
    *,
    input_abs: str,
    output_file: str | None,
    title: str | None,
    page_break: bool,
    generate_index: bool,
    styles_path: str | None,
    utils_path: str | None,
    no_cache: bool,
    timestamp: bool,
    static_frame: Literal["first", "last"] | int = "last",
    workers: int = 1,
) -> str:
    """Compile a standalone ``.md`` or ``.html`` file into a vector PDF."""
    ext = os.path.splitext(input_abs)[1].lower()
    if ext not in {".md", ".markdown", ".html", ".htm"}:
        raise ValueError(f'Unsupported input file "{input_abs}". Expected .md or .html.')

    search_dir = os.path.dirname(input_abs)
    doc_lang, manifest, proj_root = resolve_doc_locale_and_root(input_abs)
    if manifest is not None and manifest.project.type == "jupyter" and ext in {".md", ".markdown"}:
        from drawlib._builder.doc_builder.compiler.jupyter import build_single_jupyter_pdf  # noqa: PLC0415

        return build_single_jupyter_pdf(
            src_abs=input_abs,
            output_file=output_file,
            manifest=manifest,
            proj_root=proj_root,
            lang=doc_lang,
            title=title,
            page_break=page_break,
            generate_index=generate_index,
            styles_path=styles_path,
            utils_path=utils_path,
            no_cache=no_cache,
            timestamp=timestamp,
            static_frame=static_frame,
        )

    styles_abs, utils_abs = resolve_styles_and_utils(search_dir, styles_path, utils_path)
    template_file: str | None = None
    css_file: str | None = None
    for cand_dir in (search_dir, proj_root):
        if template_file is None and os.path.isfile(os.path.join(cand_dir, "template.html")):
            template_file = os.path.join(cand_dir, "template.html")
        if css_file is None and os.path.isfile(os.path.join(cand_dir, "style.css")):
            css_file = os.path.join(cand_dir, "style.css")

    merged_html, _ = build_merged_html(
        inputs=[input_abs],
        title=title,
        page_break=page_break,
        generate_index=generate_index,
        styles_path=styles_abs,
        utils_path=utils_abs,
        css_path=css_file,
        template_path=template_file,
        no_cache=no_cache,
        lang=doc_lang,
        project_root=proj_root,
        static_frame=static_frame,
        workers=workers,
    )

    stem = os.path.splitext(os.path.basename(input_abs))[0]
    if output_file:
        if os.path.isdir(output_file) or output_file.endswith((os.sep, "/")):
            dest_abs = os.path.abspath(os.path.join(output_file, f"{stem}.pdf"))
        else:
            dest_abs = os.path.abspath(output_file)
    else:
        dest_abs = os.path.join(search_dir, f"{stem}.pdf")

    os.makedirs(os.path.dirname(dest_abs), exist_ok=True)
    export_html_to_pdf(merged_html, dest_abs, timestamp=timestamp)
    return dest_abs


def build_pdf(
    input_path: str | None = None,
    output_file: str | None = None,
    *,
    input_dir: str | None = None,
    title: str | None = None,
    page_break: bool = True,
    generate_index: bool | None = None,
    static_frame: Literal["first", "last"] | int = "last",
    styles_path: str | None = None,
    utils_path: str | None = None,
    no_cache: bool = False,
    timestamp: bool = False,
    workers: int | Literal["auto"] = "auto",
) -> str:
    """Compile a ``doc``, ``slide``, or ``jupyter`` project, or standalone Markdown/HTML file into vector PDF(s).

    For ``doc``, ``slide``, and ``jupyter`` project directories (``[i18n]`` in ``drawlib.toml``), compiles one
    ``<base>_<lang>.pdf`` per configured locale and returns the ``default_lang`` PDF path.

    Args:
        input_path (Optional[str]): ``doc``, ``slide``, or ``jupyter`` project directory, or standalone
            ``.md``/``.html`` file.
        output_file (Optional[str]): Destination PDF file path (or base path/directory for project builds).
        input_dir (Optional[str]): Alias for input_path.
        title (Optional[str]): Document, presentation, or notebook report title override.
        page_break (bool): Insert CSS page breaks between merged chapters/notebooks. Defaults to True.
        generate_index (Optional[bool]): Generate a Table of Contents. Defaults to False for ``doc``/single files
            (inserted between 1st and 2nd chapters) and True for ``jupyter`` project directories (auto-generated on
            Page 1 with ``[project].title``).
        static_frame (Literal["first", "last"] | int): Frame ('first', 'last', or integer index)
            extracted from animated diagrams.
        styles_path (Optional[str]): Path to custom styles.py script.
        utils_path (Optional[str]): Path to custom utils.py script.
        no_cache (bool): If True, disable reading/writing the SQLite build image cache.
        timestamp (bool): If True, include current build timestamp in PDF metadata.
        workers (int | Literal["auto"]): Number of parallel rendering worker processes ('auto' or int >= 1).

    Returns:
        str: Absolute path of generated PDF file (or default-locale PDF for project directories).

    Raises:
        ValueError: If input_path does not exist, lacks ``drawlib.toml`` for directories, or has an unsupported type.
    """
    eff_workers = resolve_build_workers(workers)
    resolved_static_frame = parse_static_frame(static_frame)
    resolved_input = input_path if input_path is not None else input_dir
    if not resolved_input:
        raise ValueError("No input directory or file specified for build_pdf.")
    if not os.path.exists(resolved_input):
        raise ValueError(f'Input path "{resolved_input}" does not exist.')

    input_abs = os.path.abspath(resolved_input)
    if os.path.isfile(input_abs):
        return _compile_single_file_pdf(
            input_abs=input_abs,
            output_file=output_file,
            title=title,
            page_break=page_break,
            generate_index=bool(generate_index) if generate_index is not None else False,
            styles_path=styles_path,
            utils_path=utils_path,
            no_cache=no_cache,
            timestamp=timestamp,
            static_frame=resolved_static_frame,
            workers=eff_workers,
        )

    input_dir_abs = require_directory(resolved_input, "build_pdf")
    manifest = load_project_manifest(input_dir_abs)
    if manifest is None:
        found = find_project_manifest(input_dir_abs, max_up=3)
        if found is not None:
            proj_root, _ = found
            raise ValueError(
                f'Input directory "{input_dir_abs}" is a subdirectory inside project "{proj_root}". '
                f'Please pass the project root directory "{proj_root}" containing "drawlib.toml".'
            )
        raise ValueError(
            f'Missing required "drawlib.toml" in "{input_dir_abs}". '
            "PDF directory builds require a Drawlib project manifest "
            '(run "drawlib init project doc", "drawlib init project slide", or "drawlib init project jupyter").'
        )

    if manifest.project.type in {"site", "catalog"}:
        raise ValueError(
            f'Input directory "{input_dir_abs}" is a multi-page "{manifest.project.type}" project (drawlib.toml). '
            'Please use "drawlib build html" instead of "drawlib build pdf".'
        )
    if manifest.project.type == "images":
        raise ValueError(
            f'Input directory "{input_dir_abs}" is an "images" script project (drawlib.toml). '
            'Please use "drawlib build image" instead of "drawlib build pdf".'
        )

    dir_name = os.path.basename(input_dir_abs.rstrip(os.sep))
    raw_stem = dir_name[:-4] if dir_name.endswith("_src") else dir_name

    if manifest.project.type == "jupyter":
        from drawlib._builder.doc_builder.compiler.jupyter import build_jupyter_pdf  # noqa: PLC0415

        return build_jupyter_pdf(
            input_dir_abs=input_dir_abs,
            output_file=output_file,
            base_name=raw_stem or "jupyter",
            title=title,
            page_break=page_break,
            generate_index=True if generate_index is None else generate_index,
            styles_path=styles_path,
            utils_path=utils_path,
            no_cache=no_cache,
            timestamp=timestamp,
            static_frame=resolved_static_frame,
            workers=eff_workers,
        )

    if manifest.project.type == "slide":
        return _build_i18n_slide_pdfs(
            input_dir_abs=input_dir_abs,
            manifest=manifest,
            output_file=output_file,
            default_stem=raw_stem or "slide",
            title=title,
            styles_path=styles_path,
            utils_path=utils_path,
            no_cache=no_cache,
            timestamp=timestamp,
            static_frame=resolved_static_frame,
            workers=eff_workers,
        )

    return _build_i18n_doc_pdfs(
        input_dir_abs=input_dir_abs,
        manifest=manifest,
        output_file=output_file,
        base_name=raw_stem or "document",
        title=title,
        page_break=page_break,
        generate_index=bool(generate_index) if generate_index is not None else False,
        styles_path=styles_path,
        utils_path=utils_path,
        no_cache=no_cache,
        timestamp=timestamp,
        static_frame=resolved_static_frame,
        workers=eff_workers,
    )
