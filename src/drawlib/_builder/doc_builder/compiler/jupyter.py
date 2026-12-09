# Copyright (c) 2026 Yuichi Ito (yuichi@yuichi.com)
#
# This software is licensed under the Apache License, Version 2.0.
# For more information, please visit: https://github.com/yuichi110/drawlib
#
# This software is provided "as is", without warranty of any kind,
# express or implied, including but not limited to the warranties of
# merchantability, fitness for a particular purpose and noninfringement.

"""Jupyter / Google Colab (.ipynb compiler, HTML preview bundle, and AI Dry-Run engine) for drawlib."""

from __future__ import annotations

import html
import importlib.resources
import os
import re
import tempfile
from typing import Any, Literal

from drawlib._builder._common import (
    BlockRenderJob,
    BuildImageCache,
    FileBuildProgress,
    I18nConfig,
    JupyterConfig,
    LlmsLink,
    LlmsSection,
    ProjectManifest,
    SitemapEntry,
    build_block_render_job,
    build_page_seo_metadata,
    collect_standard_document_block_jobs,
    ensure_seo_og_image_copied,
    extract_markdown_description,
    find_project_manifest,
    load_project_manifest,
    prerender_document_blocks,
    render_seo_head_tags,
    resolve_build_workers,
    resolve_localized_description,
    resolve_public_page_url,
    resolve_styles_and_utils,
    upgrade_alternate_links,
    write_llms_txt,
    write_robots_txt,
    write_sitemap_xml,
)
from drawlib._builder.doc_builder.compiler.base import (
    copy_directory_assets,
    extract_title,
    resolve_doc_locale_and_root,
    resolve_multi_locale_dest,
    validate_markdown_images,
    validate_markdown_links,
)
from drawlib._builder.doc_builder.compiler.html import (
    resolve_favicon_href,
    resolve_logo_hrefs,
)
from drawlib._builder.doc_builder.exporter_html import render_html_document, render_pdf_document
from drawlib._builder.doc_builder.exporter_jupyter import (
    NotebookExecutionResult,
    NotebookSegment,
    build_ipynb_dict,
    execute_notebook_cells,
    parse_notebook_segments,
    render_notebook_body_html,
    write_ipynb_file,
)
from drawlib._builder.doc_builder.exporter_pdf import export_html_to_pdf
from drawlib._builder.doc_builder.i18n import (
    build_language_switcher_context,
    rebase_html_relative_urls,
    validate_i18n_project,
)
from drawlib._builder.doc_builder.katex import prepare_html_with_katex
from drawlib._builder.doc_builder.processor import DrawlibBlockProcessor
from drawlib._builder.doc_builder.progress import check_document_output_duplicates
from drawlib._templates import get_css, get_html_readme, localize_css_for_language
from drawlib._templates.langs import get_language_config


def _resolve_default_jupyter_out_dir(input_abs: str, output_dir: str | None) -> str:
    """Resolve output Jupyter directory path, defaulting to ``<parent>/<base>_jupyter``."""
    if output_dir:
        return os.path.abspath(output_dir)
    dir_name = os.path.basename(input_abs.rstrip(os.sep))
    base_name = dir_name[:-4] if dir_name.endswith("_src") and len(dir_name) > 4 else (dir_name or "jupyter")
    return os.path.join(os.path.dirname(input_abs), f"{base_name}_jupyter")


def _resolve_jupyter_template_and_css(
    input_abs: str,
    style_name: str = "default",
) -> tuple[str, str, tempfile.TemporaryDirectory[str] | None]:
    """Resolve ``(template_path, css_content, temp_dir_holder)`` for a Jupyter project."""
    cand_tmpl = os.path.join(input_abs, "template.html")
    cand_css = os.path.join(input_abs, "style.css")

    raw_css = ""
    if os.path.isfile(cand_css):
        with open(cand_css, "r", encoding="utf-8") as f:
            raw_css = f.read()
    else:
        try:
            raw_css = get_css(name=style_name, target="jupyter", lang="en")
        except ValueError:
            raw_css = get_css(name="default", target="html", lang="en")

    if os.path.isfile(cand_tmpl):
        return cand_tmpl, raw_css, None

    tmp_holder = tempfile.TemporaryDirectory(prefix="drawlib_jupyter_tmpl_")
    res = importlib.resources.files("drawlib._templates")
    try:
        tmpl_text = res.joinpath("project", "jupyter", "template.html.template").read_text(encoding="utf-8")
    except FileNotFoundError:
        tmpl_text = res.joinpath("project", "site", "template.html.template").read_text(encoding="utf-8")
    fallback_tmpl = os.path.join(tmp_holder.name, "template.html")
    with open(fallback_tmpl, "w", encoding="utf-8") as f:
        f.write(tmpl_text)
    return fallback_tmpl, raw_css, tmp_holder


def _render_markdown_mode_drawlib_segments(
    segments: list[NotebookSegment],
    *,
    processor: DrawlibBlockProcessor,
    source_abs: str,
    progress: FileBuildProgress | None = None,
    cache_images_dir: str | None = None,
    static_frame: Literal["first", "last"] | int | None = None,
) -> None:
    """Render all ``cell_mode == 'markdown'`` Drawlib diagram segments to their target image files."""
    file_dir = os.path.dirname(source_abs)
    exec_dir = file_dir
    if (
        processor.project_root
        and not os.path.exists(os.path.join(file_dir, "_assets"))
        and os.path.exists(os.path.join(processor.project_root, "_assets"))
    ):
        exec_dir = processor.project_root

    md_segs = [seg for seg in segments if seg.kind == "drawlib" and seg.cell_mode == "markdown" and seg.target_img_path]
    total_steps = len(md_segs)

    orig_cwd = os.getcwd()
    try:
        if os.path.isdir(exec_dir):
            os.chdir(exec_dir)
        for step_idx, seg in enumerate(md_segs, start=1):
            if seg.target_img_path is None:
                continue
            block_no_cache = bool(seg.drawlib_options and seg.drawlib_options.no_cache)
            cache_target = (
                os.path.join(cache_images_dir, os.path.basename(seg.target_img_path))
                if cache_images_dir is not None
                else None
            )
            processor.render_block_to_file(
                code=seg.source,
                target_file_path=seg.target_img_path,
                source_filename=source_abs,
                cache_target_file=cache_target,
                no_cache=block_no_cache,
            )
            if static_frame is not None:
                block_static_frame = (
                    seg.drawlib_options.static_frame
                    if (seg.drawlib_options and seg.drawlib_options.static_frame is not None)
                    else static_frame
                )
                from drawlib._slide.compiler import _flatten_slide_animation_in_place  # noqa: PLC0415

                _flatten_slide_animation_in_place(seg.target_img_path, block_static_frame)
            if progress is not None:
                progress.update(step_idx, total_steps, done=False)
    finally:
        os.chdir(orig_cwd)


def _build_single_jupyter_file(
    src_abs: str,
    output_path: str | None,
    *,
    image_format: str,
    styles_path: str | None,
    utils_path: str | None,
    no_cache: bool,
    execute: bool | None,
    dry_run: bool,
) -> str:
    """Compile or dry-run a single ``.md`` notebook file into a self-contained ``.ipynb``."""
    ext = os.path.splitext(src_abs)[1].lower()
    if ext not in {".md", ".markdown"}:
        raise ValueError(f'Single-file Jupyter build requires a Markdown (.md) file, got "{src_abs}".')

    with open(src_abs, "r", encoding="utf-8") as f:
        content = f.read()

    validate_markdown_links(src_abs, content)
    validate_markdown_images(src_abs, content)

    lang, manifest, proj_root = resolve_doc_locale_and_root(src_abs)
    loc_styles, loc_utils = resolve_styles_and_utils(os.path.dirname(src_abs), styles_path, utils_path)
    jupyter_cfg = manifest.jupyter if (manifest is not None and manifest.jupyter is not None) else JupyterConfig()
    eff_execute = True if dry_run else (execute if execute is not None else jupyter_cfg.execute)
    doc_base_name = os.path.splitext(os.path.basename(src_abs))[0]

    with tempfile.TemporaryDirectory(prefix="drawlib_jupyter_single_") as tmp_dir:
        if dry_run:
            ipynb_dest = os.path.join(tmp_dir, f"{doc_base_name}.ipynb")
        elif output_path:
            out_abs = os.path.abspath(output_path)
            if out_abs.lower().endswith(".ipynb"):
                ipynb_dest = out_abs
            else:
                ipynb_dest = os.path.join(out_abs, f"{doc_base_name}.ipynb")
        else:
            ipynb_dest = os.path.join(os.path.dirname(src_abs), f"{doc_base_name}.ipynb")

        # Always render intermediate diagrams into tmp_dir so only the self-contained .ipynb is written.
        # Use a deterministic canonical cache directory so repeated builds hit .drawlib/cache.db.
        canonical_cache_dir = os.path.join(
            os.path.dirname(os.path.abspath(src_abs if dry_run else ipynb_dest)),
            f"{doc_base_name}_images",
        )
        segments = parse_notebook_segments(
            content,
            doc_base_name=doc_base_name,
            output_dir=tmp_dir,
            default_format=image_format,
            default_drawlib_cell_mode=jupyter_cfg.drawlib_cell_mode,
            require_file=True,
        )

        processor = DrawlibBlockProcessor(
            styles_path=loc_styles,
            utils_path=loc_utils,
            no_cache=no_cache,
            project_root=proj_root,
        )
        _render_markdown_mode_drawlib_segments(
            segments,
            processor=processor,
            source_abs=src_abs,
            cache_images_dir=canonical_cache_dir,
        )

        exec_result: NotebookExecutionResult | None = None
        if eff_execute:
            exec_result = execute_notebook_cells(
                segments,
                source_path=src_abs,
                styles_path=loc_styles,
                utils_path=loc_utils,
                project_root=proj_root,
                doc_base_name=doc_base_name,
                output_dir=None,
            )

        if dry_run:
            cell_cnt = exec_result.executed_cell_count if exec_result is not None else 0
            print(f"[Dry-Run] Verified '{src_abs}' ({cell_cnt} code cell(s) executed).")
            return src_abs

        rel_nb = f"{lang}/{doc_base_name}.ipynb" if (manifest and manifest.is_i18n) else f"{doc_base_name}.ipynb"
        colab_url = jupyter_cfg.build_colab_url(rel_nb)
        ipynb_dict = build_ipynb_dict(
            segments,
            colab_url=colab_url,
            notebook_name=os.path.basename(ipynb_dest),
            source_dir=os.path.dirname(src_abs),
            project_root=proj_root,
        )
        write_ipynb_file(ipynb_dict, ipynb_dest)
        return ipynb_dest


def _validate_jupyter_project_dir(
    abs_in: str,
    image_format: str,
) -> tuple[ProjectManifest, I18nConfig, JupyterConfig, list[str], dict[str, list[str]]]:
    """Validate a ``type = 'jupyter'`` project directory and return resolved config and locale files."""
    manifest = load_project_manifest(abs_in)
    if manifest is None:
        found = find_project_manifest(abs_in, max_up=3)
        if found is not None:
            proj_root, _ = found
            raise ValueError(
                f'Input directory "{abs_in}" is a subdirectory inside project "{proj_root}". '
                f'Please pass the project root directory "{proj_root}" containing "drawlib.toml".'
            )
        raise ValueError(
            f'Missing required "drawlib.toml" in "{abs_in}". '
            'Run "drawlib init project jupyter" to initialize a Jupyter/Colab project.'
        )

    if manifest.project.type != "jupyter":
        raise ValueError(
            f'Input directory "{abs_in}" has project type "{manifest.project.type}" in drawlib.toml; '
            'expected type = "jupyter".'
        )
    if manifest.i18n is None:
        raise ValueError(f'Invalid "{abs_in}/drawlib.toml": "[i18n]" configuration is required.')

    i18n_cfg: I18nConfig = manifest.i18n
    jupyter_cfg: JupyterConfig = manifest.jupyter or JupyterConfig()
    locale_files = validate_i18n_project(
        abs_in,
        i18n_cfg,
        project_type="jupyter",
        default_format=image_format,
    )
    default_lang = i18n_cfg.default_lang
    ordered_langs = [default_lang] + [lc for lc in i18n_cfg.langs if lc != default_lang]
    return manifest, i18n_cfg, jupyter_cfg, ordered_langs, locale_files


def build_jupyter(
    input_path: str,
    output_dir: str | None = None,
    *,
    image_format: str = "png",
    styles_path: str | None = None,
    utils_path: str | None = None,
    no_cache: bool = False,
    execute: bool | None = None,
    dry_run: bool = False,
    workers: int | Literal["auto"] = "auto",
) -> str:
    """Compile a ``jupyter`` project directory or single ``.md`` file into self-contained ``.ipynb`` notebooks.

    Emits ``<output_dir>/<lang>/**/*.ipynb`` only (no HTML preview, CSS, or external ``images/`` files).
    To generate the 2-column HTML preview site bundled alongside downloadable ``.ipynb`` notebooks,
    use ``build_html()`` / ``drawlib build html``.

    Args:
        input_path: Project root directory containing ``drawlib.toml`` or a single ``.md`` file.
        output_dir: Target output directory (defaults to ``<base>_jupyter``) or ``.ipynb`` path in single-file mode.
        image_format: Default diagram image format ('png' or 'webp'). Defaults to 'png'.
        styles_path: Optional path to custom ``styles.py``.
        utils_path: Optional path to custom ``utils.py``.
        no_cache: If True, disable reading/writing the SQLite build image cache.
        execute: Whether to sequentially dry-run code cells in-process (defaults to ``[jupyter].execute``).
        dry_run: If True, execute and verify all cells/diagrams in a temporary directory without writing output.
        workers: Number of parallel rendering worker processes ('auto' or int >= 1).

    Returns:
        str: Absolute path of generated output directory (or file path in single-file mode).
    """
    abs_in = os.path.abspath(input_path)
    if not os.path.exists(abs_in):
        raise ValueError(f'Input path "{abs_in}" does not exist.')

    if os.path.isfile(abs_in):
        return _build_single_jupyter_file(
            abs_in,
            output_dir,
            image_format=image_format,
            styles_path=styles_path,
            utils_path=utils_path,
            no_cache=no_cache,
            execute=execute,
            dry_run=dry_run,
        )

    eff_workers = resolve_build_workers(workers)
    manifest, i18n_cfg, jupyter_cfg, ordered_langs, locale_files = _validate_jupyter_project_dir(abs_in, image_format)
    eff_execute = True if dry_run else (execute if execute is not None else jupyter_cfg.execute)

    if dry_run:
        with tempfile.TemporaryDirectory(prefix="drawlib_jupyter_dryrun_") as tmp_out:
            _compile_jupyter_locales(
                input_abs=abs_in,
                out_dir_abs=tmp_out,
                manifest=manifest,
                i18n_cfg=i18n_cfg,
                jupyter_cfg=jupyter_cfg,
                ordered_langs=ordered_langs,
                locale_files=locale_files,
                image_format=image_format,
                styles_path=styles_path,
                utils_path=utils_path,
                no_cache=no_cache,
                execute=eff_execute,
                dry_run=True,
                emit_html=False,
                css_mode="external",
                workers=eff_workers,
            )
        return abs_in

    out_dir_abs = _resolve_default_jupyter_out_dir(abs_in, output_dir)
    if out_dir_abs == abs_in:
        raise ValueError(
            f'Refusing to build Jupyter project in-place inside source directory "{abs_in}". '
            "Please specify a separate output directory."
        )

    _compile_jupyter_locales(
        input_abs=abs_in,
        out_dir_abs=out_dir_abs,
        manifest=manifest,
        i18n_cfg=i18n_cfg,
        jupyter_cfg=jupyter_cfg,
        ordered_langs=ordered_langs,
        locale_files=locale_files,
        image_format=image_format,
        styles_path=styles_path,
        utils_path=utils_path,
        no_cache=no_cache,
        execute=eff_execute,
        dry_run=False,
        emit_html=False,
        css_mode="external",
        workers=eff_workers,
    )
    return out_dir_abs


def build_jupyter_html(
    input_path: str,
    output_dir: str,
    *,
    image_format: str = "png",
    styles_path: str | None = None,
    utils_path: str | None = None,
    no_cache: bool = False,
    execute: bool | None = None,
    css_mode: str = "external",
    workers: int | Literal["auto"] = "auto",
) -> str:
    """Compile a ``jupyter`` project directory into a 2-column HTML preview site with bundled ``.ipynb`` files.

    Invoked by ``build_html()`` when ``drawlib.toml`` declares ``[project].type = "jupyter"``.
    """
    abs_in = os.path.abspath(input_path)
    out_dir_abs = os.path.abspath(output_dir)
    if out_dir_abs == abs_in:
        raise ValueError(
            f'Refusing to build Jupyter HTML in-place inside source directory "{abs_in}". '
            "Please specify a separate output directory."
        )

    eff_workers = resolve_build_workers(workers)
    manifest, i18n_cfg, jupyter_cfg, ordered_langs, locale_files = _validate_jupyter_project_dir(abs_in, image_format)
    eff_execute = execute if execute is not None else jupyter_cfg.execute

    _compile_jupyter_locales(
        input_abs=abs_in,
        out_dir_abs=out_dir_abs,
        manifest=manifest,
        i18n_cfg=i18n_cfg,
        jupyter_cfg=jupyter_cfg,
        ordered_langs=ordered_langs,
        locale_files=locale_files,
        image_format=image_format,
        styles_path=styles_path,
        utils_path=utils_path,
        no_cache=no_cache,
        execute=eff_execute,
        dry_run=False,
        emit_html=True,
        css_mode=css_mode,
        workers=eff_workers,
    )
    return out_dir_abs


def _compile_jupyter_locales(
    *,
    input_abs: str,
    out_dir_abs: str,
    manifest: ProjectManifest,
    i18n_cfg: I18nConfig,
    jupyter_cfg: JupyterConfig,
    ordered_langs: list[str],
    locale_files: dict[str, list[str]],
    image_format: str,
    styles_path: str | None,
    utils_path: str | None,
    no_cache: bool,
    execute: bool,
    dry_run: bool,
    emit_html: bool,
    css_mode: str,
    workers: int,
) -> None:
    """Compile all locales for a ``jupyter`` project (``.ipynb``-only or HTML + ``.ipynb`` bundle)."""
    write_html = emit_html and not dry_run
    tmpl_file = ""
    raw_css = ""
    tmp_holder: tempfile.TemporaryDirectory[str] | None = None
    render_tmp_holder: tempfile.TemporaryDirectory[str] | None = None
    if write_html:
        tmpl_file, raw_css, tmp_holder = _resolve_jupyter_template_and_css(input_abs, manifest.project.style)
        render_root_abs = out_dir_abs
    else:
        render_tmp_holder = tempfile.TemporaryDirectory(prefix="drawlib_jupyter_render_")
        render_root_abs = render_tmp_holder.name

    try:
        all_disp_names: list[str] = []
        max_blocks = 0
        locale_css_paths: dict[str, str | None] = {}

        for lang in ordered_langs:
            lang_out_dir = os.path.join(out_dir_abs, lang)
            if write_html and css_mode != "embed":
                lang_css_out = os.path.join(lang_out_dir, "style.css")
                os.makedirs(os.path.dirname(lang_css_out), exist_ok=True)
                with open(lang_css_out, "w", encoding="utf-8") as cf:
                    cf.write(localize_css_for_language(raw_css, lang=lang))
                locale_css_paths[lang] = lang_css_out
            else:
                locale_css_paths[lang] = None

            lang_tasks: list[tuple[str, str, bool]] = []
            lang_disp: list[str] = []
            lang_shared_dirs: list[str | None] = []
            for rel_path in locale_files[lang]:
                src_abs = os.path.join(input_abs, lang, *rel_path.split("/"))
                rel_stem, _ = os.path.splitext(rel_path)
                dest_abs = os.path.join(render_root_abs, lang, f"{rel_stem}.html")
                shared_dir = os.path.join(render_root_abs, "images", *rel_stem.split("/"))
                disp = f"/{lang}/{rel_path}"
                all_disp_names.append(disp)
                lang_tasks.append((src_abs, dest_abs, True))
                lang_disp.append(disp)
                lang_shared_dirs.append(shared_dir)

            loc_max = check_document_output_duplicates(
                tasks=lang_tasks,
                display_names=lang_disp,
                image_format=image_format,
                embed_images=False,
                shared_images_dirs=lang_shared_dirs,
            )
            max_blocks = max(max_blocks, loc_max)

        total_files = len(all_disp_names) + (1 if write_html else 0)
        name_width = max((len(n) for n in [*all_disp_names, "/index.html"]), default=0)
        image_width = len(str(max(max_blocks, 0)))
        cache = BuildImageCache(enabled=not no_cache)
        locale_styles_utils: dict[str, tuple[str | None, str | None]] = {
            lc: resolve_styles_and_utils(os.path.join(input_abs, lc), styles_path, utils_path) for lc in ordered_langs
        }

        if workers > 1 and jupyter_cfg.drawlib_cell_mode == "markdown":
            jobs: list[BlockRenderJob] = []
            for lang in ordered_langs:
                loc_styles, loc_utils = locale_styles_utils[lang]
                lang_render_dir = os.path.join(render_root_abs, lang)
                for rel_path in locale_files[lang]:
                    src_abs = os.path.join(input_abs, lang, *rel_path.split("/"))
                    rel_stem, _ = os.path.splitext(rel_path)
                    dest_abs = os.path.join(lang_render_dir, f"{rel_stem}.html")
                    shared_dir = os.path.join(render_root_abs, "images", *rel_stem.split("/"))
                    canonical_cache_dir = os.path.join(out_dir_abs, "images", *rel_stem.split("/"))
                    raw_jobs = collect_standard_document_block_jobs(
                        src_abs=src_abs,
                        dest_abs=dest_abs,
                        is_md=True,
                        image_format=image_format,
                        embed_images=False,
                        styles_path=loc_styles,
                        utils_path=loc_utils,
                        project_root=input_abs,
                        shared_images_dir=shared_dir,
                        require_file=True,
                        no_cache_global=no_cache,
                    )
                    if write_html:
                        jobs.extend(raw_jobs)
                    else:
                        for raw_job in raw_jobs:
                            target_base = os.path.basename(raw_job.target_abs_path or raw_job.cache_target_file)
                            jobs.append(
                                build_block_render_job(
                                    code=raw_job.code,
                                    source_filename=raw_job.source_filename,
                                    working_dir=raw_job.working_dir,
                                    line_number=raw_job.line_number,
                                    target_abs_path=raw_job.target_abs_path,
                                    cache_target_file=os.path.join(canonical_cache_dir, target_base),
                                    image_format=raw_job.image_format,
                                    styles_path=loc_styles,
                                    utils_path=loc_utils,
                                    project_root=input_abs,
                                    no_cache_global=no_cache,
                                    no_cache_block=(not raw_job.read_cache and not no_cache),
                                )
                            )
            prerender_document_blocks(jobs, cache=cache, workers=workers)

        if write_html:
            for lang in ordered_langs:
                copy_directory_assets(os.path.join(input_abs, lang), os.path.join(out_dir_abs, lang))
            for sub in ("_assets", "assets"):
                cand_assets = os.path.join(input_abs, sub)
                if os.path.isdir(cand_assets):
                    copy_directory_assets(cand_assets, os.path.join(out_dir_abs, sub))

        global_step = 0
        default_lang = i18n_cfg.default_lang
        default_first_html = ""
        default_first_lang_dir = os.path.join(out_dir_abs, default_lang)
        site_title = manifest.project.title.strip() or "Drawlib Notebooks"
        rel_htmls_by_lang: dict[str, list[str]] = {lc: [] for lc in ordered_langs}
        llms_sections: list[LlmsSection] = []

        for lang in ordered_langs:
            lang_out_dir = os.path.join(out_dir_abs, lang)
            lang_render_dir = os.path.join(render_root_abs, lang)
            loc_styles, loc_utils = locale_styles_utils[lang]
            lang_cfg = get_language_config(lang)
            processor = DrawlibBlockProcessor(
                styles_path=loc_styles,
                utils_path=loc_utils,
                no_cache=no_cache,
                cache=cache,
                project_root=input_abs,
            )

            # Pre-extract titles for sidebar navigation across all notebooks in this locale
            nb_entries: list[tuple[str, str, str]] = []
            for rel_path in locale_files[lang]:
                src_abs = os.path.join(input_abs, lang, *rel_path.split("/"))
                with open(src_abs, "r", encoding="utf-8") as f:
                    md_raw = f.read()
                rel_stem, _ = os.path.splitext(rel_path)
                rel_html = f"{rel_stem}.html"
                nb_title = extract_title(md_raw, os.path.basename(src_abs))
                nb_entries.append((rel_path, rel_html, nb_title))

            llms_links: list[LlmsLink] = []
            first_rendered_html = ""
            has_explicit_index = False

            for rel_path, rel_html, nb_title in nb_entries:
                global_step += 1
                src_abs = os.path.join(input_abs, lang, *rel_path.split("/"))
                rel_stem, _ = os.path.splitext(rel_path)
                if rel_stem == "index":
                    has_explicit_index = True
                dest_html_abs = os.path.join(lang_out_dir, *rel_html.split("/"))
                dest_ipynb_abs = os.path.join(lang_out_dir, *(f"{rel_stem}.ipynb").split("/"))
                render_dest_dir = os.path.dirname(os.path.join(lang_render_dir, *rel_html.split("/")))
                shared_dir = os.path.join(render_root_abs, "images", *rel_stem.split("/"))
                canonical_cache_dir = None if write_html else os.path.join(out_dir_abs, "images", *rel_stem.split("/"))
                doc_base_name = os.path.basename(rel_stem)

                with open(src_abs, "r", encoding="utf-8") as f:
                    content = f.read()

                validate_markdown_links(src_abs, content)
                validate_markdown_images(src_abs, content)

                segments = parse_notebook_segments(
                    content,
                    doc_base_name=doc_base_name,
                    output_dir=render_dest_dir,
                    shared_images_dir=shared_dir,
                    default_format=image_format,
                    default_drawlib_cell_mode=jupyter_cfg.drawlib_cell_mode,
                    require_file=True,
                )

                md_drawlib_count = sum(
                    1 for s in segments if s.kind == "drawlib" and s.cell_mode == "markdown"
                )
                progress = FileBuildProgress(
                    global_step,
                    total_files,
                    file_name=f"/{lang}/{rel_path}",
                    name_width=name_width,
                    image_width=image_width,
                )
                progress.update(0, md_drawlib_count, done=False)

                _render_markdown_mode_drawlib_segments(
                    segments,
                    processor=processor,
                    source_abs=src_abs,
                    progress=progress,
                    cache_images_dir=canonical_cache_dir,
                )

                exec_result: NotebookExecutionResult | None = None
                if execute:
                    exec_result = execute_notebook_cells(
                        segments,
                        source_path=src_abs,
                        styles_path=loc_styles,
                        utils_path=loc_utils,
                        project_root=input_abs,
                        doc_base_name=doc_base_name,
                        output_dir=os.path.dirname(dest_html_abs) if write_html else None,
                        shared_images_dir=shared_dir if write_html else None,
                    )

                progress.update(md_drawlib_count, md_drawlib_count, done=True)
                if dry_run:
                    continue

                rel_nb_in_out = f"{lang}/{rel_stem}.ipynb"
                colab_url = jupyter_cfg.build_colab_url(rel_nb_in_out)
                ipynb_dict = build_ipynb_dict(
                    segments,
                    colab_url=colab_url,
                    notebook_name=os.path.basename(dest_ipynb_abs),
                    source_dir=os.path.dirname(src_abs),
                    project_root=input_abs,
                )
                write_ipynb_file(ipynb_dict, dest_ipynb_abs)

                if not write_html:
                    continue

                ipynb_href = os.path.basename(dest_ipynb_abs)
                body_html = render_notebook_body_html(
                    segments,
                    execution_result=exec_result,
                    ipynb_href=ipynb_href,
                    colab_url=colab_url,
                )

                cur_dir = os.path.dirname(dest_html_abs)
                nav_items: list[dict[str, Any]] = []
                for _, item_rel_html, item_title in nb_entries:
                    item_target = os.path.join(lang_out_dir, *item_rel_html.split("/"))
                    item_href = os.path.relpath(item_target, cur_dir).replace(os.sep, "/")
                    nav_items.append(
                        {
                            "title": item_title,
                            "url": item_href,
                            "active": (item_rel_html == rel_html),
                            "is_external": False,
                        }
                    )

                css_path = locale_css_paths[lang]
                css_href = os.path.relpath(css_path, cur_dir).replace(os.sep, "/") if css_path else None
                index_target = os.path.join(lang_out_dir, "index.html")
                index_url = os.path.relpath(index_target, cur_dir).replace(os.sep, "/")
                favicon_href = resolve_favicon_href(input_abs, out_dir_abs, dest_html_abs)
                logo_href, logo_dark_href = resolve_logo_hrefs(input_abs, out_dir_abs, dest_html_abs)
                languages, alternate_links = build_language_switcher_context(
                    config=i18n_cfg,
                    out_dir_abs=out_dir_abs,
                    rel_html_path=rel_html,
                    current_dest_abs=dest_html_abs,
                    active_lang=lang,
                )

                page_desc = extract_markdown_description(content) or resolve_localized_description(manifest, lang)
                seo_meta_html: str | None = None
                if manifest.seo is not None:
                    if alternate_links and manifest.seo.site_url:
                        alternate_links = upgrade_alternate_links(
                            alternate_links,
                            manifest.seo.site_url,
                            out_dir_abs,
                            dest_html_abs,
                        )
                    page_seo = build_page_seo_metadata(
                        manifest=manifest,
                        out_dir_abs=out_dir_abs,
                        dest_abs=dest_html_abs,
                        lang=lang,
                        page_title=nb_title,
                        site_title=site_title,
                        page_description=page_desc,
                        prefer_manifest_description=False,
                    )
                    seo_meta_html = render_seo_head_tags(page_seo) if page_seo is not None else None
                    pub_url = (
                        resolve_public_page_url(manifest.seo.site_url, f"{lang}/{rel_html}")
                        if manifest.seo.site_url
                        else f"/{lang}/{rel_html}"
                    )
                    llms_links.append(
                        LlmsLink(
                            title=nb_title,
                            url=pub_url,
                            description=page_desc,
                        )
                    )

                rel_htmls_by_lang[lang].append(rel_html)
                rendered_html = render_html_document(
                    body_html=body_html,
                    title=nb_title,
                    custom_css_path=None,
                    css_href=css_href,
                    nav_items=nav_items,
                    nav_sections=None,
                    template_path=tmpl_file,
                    index_url=index_url,
                    site_title=site_title,
                    favicon_href=favicon_href,
                    logo_href=logo_href,
                    logo_dark_href=logo_dark_href,
                    html_lang=lang_cfg.code,
                    html_dir=lang_cfg.direction,
                    font_link_html=lang_cfg.font_link_html,
                    languages=languages,
                    alternate_links=alternate_links,
                    css_lang=lang,
                    seo_meta_html=seo_meta_html,
                    css_target="jupyter",
                )
                rendered_html = prepare_html_with_katex(rendered_html, out_dir_abs, dest_html_abs)
                os.makedirs(os.path.dirname(dest_html_abs), exist_ok=True)
                with open(dest_html_abs, "w", encoding="utf-8") as out_f:
                    out_f.write(rendered_html)

                if not first_rendered_html:
                    first_rendered_html = rendered_html

            if write_html and not has_explicit_index and first_rendered_html:
                lang_index_abs = os.path.join(lang_out_dir, "index.html")
                with open(lang_index_abs, "w", encoding="utf-8") as idx_f:
                    idx_f.write(first_rendered_html)
                if "index.html" not in rel_htmls_by_lang[lang]:
                    rel_htmls_by_lang[lang].insert(0, "index.html")

            if lang == default_lang:
                default_first_html = first_rendered_html
            if llms_links:
                llms_sections.append(LlmsSection(title=f"Notebooks ({lang})", links=llms_links))

        if not write_html:
            return

        # Write root /index.html rebased from <default_lang>/index.html
        global_step += 1
        root_progress = FileBuildProgress(
            global_step,
            total_files,
            file_name="/index.html",
            name_width=name_width,
            image_width=image_width,
        )
        root_progress.update(0, 0, done=False)
        root_index_abs = os.path.join(out_dir_abs, "index.html")
        rebased_root_html = rebase_html_relative_urls(
            default_first_html,
            from_dir=default_first_lang_dir,
            to_dir=out_dir_abs,
            skip_prefixes=(),
        )
        os.makedirs(out_dir_abs, exist_ok=True)
        with open(root_index_abs, "w", encoding="utf-8") as rf:
            rf.write(rebased_root_html)
        root_progress.update(0, 0, done=True)

        readme_out = os.path.join(out_dir_abs, "README.md")
        with open(readme_out, "w", encoding="utf-8") as rmf:
            rmf.write(get_html_readme())

        if manifest.seo is not None:
            ensure_seo_og_image_copied(input_abs, out_dir_abs, manifest.seo)
            has_sitemap = False
            if manifest.seo.sitemap and manifest.seo.site_url:
                sitemap_entries: list[SitemapEntry] = []
                for lc in ordered_langs:
                    for rel_h in rel_htmls_by_lang.get(lc, []):
                        sitemap_entries.append(
                            SitemapEntry(
                                loc=resolve_public_page_url(manifest.seo.site_url, f"{lc}/{rel_h}"),
                                alternates=(),
                            )
                        )
                if sitemap_entries:
                    write_sitemap_xml(out_dir_abs, sitemap_entries)
                    has_sitemap = True
            if manifest.seo.robots:
                write_robots_txt(out_dir_abs, manifest.seo.site_url, include_sitemap=has_sitemap)
            if manifest.seo.llms_txt and llms_sections:
                write_llms_txt(
                    out_dir_abs,
                    title=site_title,
                    summary=resolve_localized_description(manifest, default_lang),
                    sections=llms_sections,
                )
    finally:
        if tmp_holder is not None:
            tmp_holder.cleanup()
        if render_tmp_holder is not None:
            render_tmp_holder.cleanup()


_JUPYTER_PDF_EXTRA_CSS = """\
/* Jupyter Report PDF Layout Overrides */
.jupyter-pdf-document .main-content {
    max-width: 100% !important;
    margin: 0 !important;
    padding: 0 !important;
}

.jupyter-pdf-document .jupyter-pdf-cover {
    padding: 1.25rem 0 0.5rem 0;
}

.jupyter-pdf-document .jupyter-pdf-header {
    padding-bottom: 1.25rem;
    margin-bottom: 1.75rem;
    border-bottom: 2px solid var(--rtd-brand-color);
}

.jupyter-pdf-document .jupyter-pdf-title {
    font-size: 2rem;
    line-height: 1.25;
    margin: 0 0 0.65rem 0;
    padding-bottom: 0;
    border-bottom: none;
    color: var(--rtd-heading-color);
}

.jupyter-pdf-document .jupyter-pdf-description {
    margin: 0;
    font-size: 0.98rem;
    line-height: 1.6;
    color: var(--rtd-muted-color);
}

.jupyter-pdf-document .pdf-toc {
    padding: 0.25rem 0;
}

.jupyter-pdf-document .pdf-toc h2 {
    font-size: 1.3rem;
    color: var(--rtd-heading-color);
    margin-top: 0;
    margin-bottom: 0.85rem;
    padding-bottom: 0;
    border-bottom: none;
}

.jupyter-pdf-document .pdf-toc ul {
    list-style: none;
    padding: 0;
    margin: 0;
}

.jupyter-pdf-document .pdf-toc li {
    padding: 0.55rem 0;
    border-bottom: 1px dashed var(--rtd-border-color);
    font-size: 0.98rem;
}

.jupyter-pdf-document .pdf-toc li:last-child {
    border-bottom: none;
}

.jupyter-pdf-document .pdf-toc a {
    color: var(--rtd-text-color);
    text-decoration: none;
    font-weight: 500;
}

.jupyter-pdf-document .pdf-toc code {
    font-size: 0.88em;
    padding: 0.1em 0.35em;
    border-radius: 4px;
    background-color: var(--rtd-surface-bg);
}

.jupyter-pdf-document .jupyter-notebook {
    display: block;
    margin-bottom: 0;
}

.jupyter-pdf-document .nb-toolbar,
.jupyter-pdf-document details.drawlib-code-details,
.jupyter-pdf-document details.drawlib-code-fold {
    display: none !important;
}

.jupyter-pdf-document .nb-cell {
    display: block;
    margin-bottom: 0.95rem;
}

.jupyter-pdf-document .nb-cell:last-child {
    margin-bottom: 0;
}

.jupyter-pdf-document .nb-code-cell {
    overflow: visible !important;
    box-shadow: none !important;
    border-radius: 8px;
    break-inside: auto;
    page-break-inside: auto;
}

.jupyter-pdf-document .nb-code-cell-compact {
    break-inside: avoid;
    page-break-inside: avoid;
}

.jupyter-pdf-document .nb-input {
    display: flex;
    align-items: stretch;
    border-radius: 7px 7px 0 0;
    break-inside: auto;
    page-break-inside: auto;
}

.jupyter-pdf-document .nb-input-compact {
    break-inside: avoid;
    page-break-inside: avoid;
}

.jupyter-pdf-document .nb-input:only-child {
    border-radius: 7px;
}

.jupyter-pdf-document .nb-output {
    display: flex;
    align-items: stretch;
    border-radius: 0 0 7px 7px;
    break-inside: auto;
    page-break-inside: auto;
}

.jupyter-pdf-document .nb-output-compact {
    break-inside: avoid;
    page-break-inside: avoid;
}

.jupyter-pdf-document .nb-prompt {
    flex: 0 0 5.1rem;
    padding: 0.65rem 0.5rem;
    font-size: 0.7rem;
    white-space: nowrap;
}

.jupyter-pdf-document .nb-input .nb-prompt {
    border-top-left-radius: 7px;
}

.jupyter-pdf-document .nb-input:only-child .nb-prompt {
    border-bottom-left-radius: 7px;
}

.jupyter-pdf-document .nb-output .nb-prompt {
    border-bottom-left-radius: 7px;
}

.jupyter-pdf-document .nb-code-area pre,
.jupyter-pdf-document .nb-source pre {
    padding: 0.65rem 0.85rem !important;
    font-size: 0.74rem !important;
    line-height: 1.45 !important;
    break-inside: auto;
    page-break-inside: auto;
}

.jupyter-pdf-document .nb-output-area {
    display: block;
    padding: 0.65rem 0.85rem;
}

.jupyter-pdf-document .nb-stream-stdout,
.jupyter-pdf-document .nb-execute-result {
    margin-bottom: 0.5rem !important;
    padding: 0.5rem 0.75rem !important;
    font-size: 0.74rem !important;
    line-height: 1.45 !important;
    overflow: visible !important;
    white-space: pre-wrap !important;
    word-break: break-word !important;
    break-inside: auto;
    page-break-inside: auto;
}

.jupyter-pdf-document .nb-output-area > :last-child {
    margin-bottom: 0 !important;
}

.jupyter-pdf-document .drawlib-figure {
    margin: 1.1rem 0;
    padding: 0.9rem;
    box-shadow: none !important;
    break-inside: avoid;
    page-break-inside: avoid;
}

.jupyter-pdf-document .drawlib-figure img {
    max-width: 100%;
    max-height: 210mm;
    width: auto;
    height: auto;
    object-fit: contain;
}

.jupyter-pdf-document .nb-output-figure {
    margin: 0.35rem 0 !important;
    text-align: center;
    break-inside: avoid;
    page-break-inside: avoid;
}

.jupyter-pdf-document .nb-output-figure img {
    max-width: 100%;
    max-height: 200mm;
    width: auto;
    height: auto;
    object-fit: contain;
}

.jupyter-pdf-document .nb-markdown-cell details:not(.drawlib-code-details):not(.drawlib-code-fold) {
    margin: 0.85rem 0;
    padding: 0.75rem 1rem;
    border: 1px solid var(--rtd-border-color);
    border-left: 3px solid var(--rtd-brand-color);
    border-radius: 6px;
    background-color: var(--rtd-surface-bg);
    overflow: visible !important;
    break-inside: auto;
    page-break-inside: auto;
}

.jupyter-pdf-document .nb-markdown-cell details:not(.drawlib-code-details):not(.drawlib-code-fold) > summary {
    display: list-item !important;
    font-weight: 600;
    color: var(--rtd-heading-color);
    margin-bottom: 0.45rem;
    break-after: avoid;
    page-break-after: avoid;
}

.jupyter-pdf-document .nb-markdown-cell details:not(.drawlib-code-details):not(.drawlib-code-fold) > :last-child {
    margin-bottom: 0;
}
"""


def _compose_jupyter_pdf_css(proj_root: str, style_name: str, lang: str) -> str:
    """Synthesize self-contained CSS for Jupyter PDF rendering with A4 print overrides."""
    cand_css = os.path.join(proj_root, "style.css")
    if os.path.isfile(cand_css):
        with open(cand_css, "r", encoding="utf-8") as cf:
            base_css = localize_css_for_language(cf.read(), lang=lang)
    else:
        try:
            base_css = get_css(name=style_name, target="jupyter", lang=lang)
        except ValueError:
            base_css = get_css(name="default", target="jupyter", lang=lang)

    res = importlib.resources.files("drawlib._templates")
    parts: list[str] = [base_css]
    if ".jupyter-notebook" not in base_css:
        parts.append(res.joinpath("css", "targets", "jupyter.css").read_text(encoding="utf-8"))
    parts.append(res.joinpath("css", "targets", "pdf.css").read_text(encoding="utf-8"))
    parts.append(_JUPYTER_PDF_EXTRA_CSS)
    return "\n\n".join(parts)


def _format_pdf_inline_code(text: str) -> str:
    """Escape HTML in a heading/TOC label and format inline backtick spans as ``<code>``."""
    escaped = html.escape(text)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)


def _build_jupyter_pdf_cover_html(
    *,
    report_title: str,
    description: str,
    toc_title: str,
    toc_entries: list[tuple[str, str]],
    page_break: bool,
) -> str:
    """Build Page 1 project title header and auto-generated Agenda TOC for a Jupyter PDF."""
    esc_title = _format_pdf_inline_code(report_title)
    esc_toc_title = html.escape(toc_title)
    header_lines = [
        '  <header class="jupyter-pdf-header">',
        f'    <h1 class="jupyter-pdf-title">{esc_title}</h1>',
    ]
    if description.strip():
        header_lines.append(f'    <p class="jupyter-pdf-description">{html.escape(description.strip())}</p>')
    header_lines.append("  </header>")

    toc_items = "\n".join(
        f'      <li><a href="#{html.escape(anc, quote=True)}">{_format_pdf_inline_code(nb_title)}</a></li>'
        for anc, nb_title in toc_entries
    )
    toc_block = (
        '  <nav class="pdf-toc jupyter-pdf-toc">\n'
        f"    <h2>{esc_toc_title}</h2>\n"
        "    <ul>\n"
        f"{toc_items}\n"
        "    </ul>\n"
        "  </nav>"
    )
    break_attr = ' style="page-break-after: always; break-after: page;"' if page_break else ""
    return (
        f'<section class="jupyter-pdf-cover"{break_attr}>\n'
        + "\n".join(header_lines)
        + f"\n{toc_block}\n</section>"
    )


def _rewrite_jupyter_pdf_chapter_links(
    chapter_html: str,
    chapter_anchors: dict[str, str],
    current_rel_dir: str,
) -> str:
    """Rewrite relative cross-notebook links (.md/.html/.ipynb) to merged PDF chapter anchors."""

    def _repl(match: re.Match[str]) -> str:
        href_target = match.group(1)
        clean_target = href_target.split("?")[0].split("#")[0]
        joined = os.path.normpath(os.path.join(current_rel_dir, clean_target)).replace("\\", "/")
        if joined.startswith("./"):
            joined = joined[2:]
        if joined in chapter_anchors:
            return f'href="#{chapter_anchors[joined]}"'
        base_target = os.path.basename(clean_target)
        if base_target in chapter_anchors:
            return f'href="#{chapter_anchors[base_target]}"'
        return match.group(0)

    return re.sub(
        r'href=["\'](?!https?://|//|#)([^"\']+\.(?:md|html|ipynb))(#[^"\']*)?["\']',
        _repl,
        chapter_html,
        flags=re.IGNORECASE,
    )


def build_jupyter_pdf(
    input_dir_abs: str,
    output_file: str | None = None,
    *,
    base_name: str,
    title: str | None = None,
    page_break: bool = True,
    generate_index: bool = True,
    styles_path: str | None = None,
    utils_path: str | None = None,
    no_cache: bool = False,
    timestamp: bool = False,
    static_frame: Literal["first", "last"] | int = "last",
    workers: int = 1,
) -> str:
    """Compile all locales of a ``jupyter`` project into merged ``<base>_<lang>.pdf`` reports.

    Invoked by ``build_pdf()`` when ``drawlib.toml`` declares ``[project].type = "jupyter"``.
    Markdown notebooks are merged in ASCII ascending order with page breaks between files,
    an auto-generated Page 1 title & Agenda TOC, expanded Markdown ``<details>`` sections,
    and omitted ``drawlib`` ``code=fold`` source blocks.

    Returns:
        str: Absolute path of the default-locale PDF file.
    """
    abs_in = os.path.abspath(input_dir_abs)
    manifest, i18n_cfg, jupyter_cfg, ordered_langs, locale_files = _validate_jupyter_project_dir(abs_in, "png")
    default_parent = os.path.dirname(abs_in)
    cache = BuildImageCache(enabled=not no_cache)
    locale_styles_utils: dict[str, tuple[str | None, str | None]] = {
        lc: resolve_styles_and_utils(os.path.join(abs_in, lc), styles_path, utils_path) for lc in ordered_langs
    }

    with tempfile.TemporaryDirectory(prefix="drawlib_jupyter_pdf_") as render_root_abs:
        all_disp_names: list[str] = []
        max_blocks = 0
        for lang in ordered_langs:
            lang_tasks: list[tuple[str, str, bool]] = []
            lang_disp: list[str] = []
            lang_shared_dirs: list[str | None] = []
            for rel_path in locale_files[lang]:
                src_abs = os.path.join(abs_in, lang, *rel_path.split("/"))
                rel_stem, _ = os.path.splitext(rel_path)
                dest_abs = os.path.join(render_root_abs, lang, f"{rel_stem}.html")
                shared_dir = os.path.join(render_root_abs, "images", *rel_stem.split("/"))
                disp = f"/{lang}/{rel_path}"
                all_disp_names.append(disp)
                lang_tasks.append((src_abs, dest_abs, True))
                lang_disp.append(disp)
                lang_shared_dirs.append(shared_dir)

            loc_max = check_document_output_duplicates(
                tasks=lang_tasks,
                display_names=lang_disp,
                image_format="png",
                embed_images=False,
                shared_images_dirs=lang_shared_dirs,
            )
            max_blocks = max(max_blocks, loc_max)

        cache_target_root = os.path.join(default_parent, f"{base_name}_pdf_images")
        if workers > 1 and jupyter_cfg.drawlib_cell_mode == "markdown":
            jobs: list[BlockRenderJob] = []
            for lang in ordered_langs:
                loc_styles, loc_utils = locale_styles_utils[lang]
                lang_render_dir = os.path.join(render_root_abs, lang)
                for rel_path in locale_files[lang]:
                    src_abs = os.path.join(abs_in, lang, *rel_path.split("/"))
                    rel_stem, _ = os.path.splitext(rel_path)
                    dest_abs = os.path.join(lang_render_dir, f"{rel_stem}.html")
                    shared_dir = os.path.join(render_root_abs, "images", *rel_stem.split("/"))
                    canonical_cache_dir = os.path.join(cache_target_root, *rel_stem.split("/"))
                    raw_jobs = collect_standard_document_block_jobs(
                        src_abs=src_abs,
                        dest_abs=dest_abs,
                        is_md=True,
                        image_format="png",
                        embed_images=False,
                        styles_path=loc_styles,
                        utils_path=loc_utils,
                        project_root=abs_in,
                        shared_images_dir=shared_dir,
                        require_file=True,
                        no_cache_global=no_cache,
                    )
                    for raw_job in raw_jobs:
                        target_base = os.path.basename(raw_job.target_abs_path or raw_job.cache_target_file)
                        jobs.append(
                            build_block_render_job(
                                code=raw_job.code,
                                source_filename=raw_job.source_filename,
                                working_dir=raw_job.working_dir,
                                line_number=raw_job.line_number,
                                target_abs_path=raw_job.target_abs_path,
                                cache_target_file=os.path.join(canonical_cache_dir, target_base),
                                image_format=raw_job.image_format,
                                styles_path=loc_styles,
                                utils_path=loc_utils,
                                project_root=abs_in,
                                no_cache_global=no_cache,
                                no_cache_block=(not raw_job.read_cache and not no_cache),
                            )
                        )
            prerender_document_blocks(jobs, cache=cache, workers=workers)

        total_files = len(all_disp_names)
        name_width = max((len(n) for n in all_disp_names), default=0)
        image_width = len(str(max(max_blocks, 0)))
        global_step = 0
        generated_paths: dict[str, str] = {}

        for lang in ordered_langs:
            rel_files = locale_files[lang]
            loc_styles, loc_utils = locale_styles_utils[lang]
            lang_cfg = get_language_config(lang)
            processor = DrawlibBlockProcessor(
                styles_path=loc_styles,
                utils_path=loc_utils,
                no_cache=no_cache,
                cache=cache,
                project_root=abs_in,
            )

            chapter_anchors: dict[str, str] = {}
            ordered_anchors: list[str] = []
            for c_idx, rel_path in enumerate(rel_files, start=1):
                rel_stem, _ = os.path.splitext(rel_path)
                stem_base = os.path.basename(rel_stem)
                slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", stem_base).strip("-").lower() or f"notebook-{c_idx}"
                anchor_id = f"chapter-{c_idx}-{slug}"
                ordered_anchors.append(anchor_id)
                chapter_anchors[rel_path] = anchor_id
                chapter_anchors[f"{rel_stem}.html"] = anchor_id
                chapter_anchors[f"{rel_stem}.ipynb"] = anchor_id
                chapter_anchors.setdefault(os.path.basename(rel_path), anchor_id)
                chapter_anchors.setdefault(f"{stem_base}.md", anchor_id)
                chapter_anchors.setdefault(f"{stem_base}.html", anchor_id)
                chapter_anchors.setdefault(f"{stem_base}.ipynb", anchor_id)

            chapters_html: list[str] = []
            toc_entries: list[tuple[str, str]] = []

            for c_idx, (rel_path, anchor_id) in enumerate(zip(rel_files, ordered_anchors), start=1):
                global_step += 1
                src_abs = os.path.join(abs_in, lang, *rel_path.split("/"))
                rel_stem, _ = os.path.splitext(rel_path)
                render_dest_dir = os.path.dirname(os.path.join(render_root_abs, lang, f"{rel_stem}.html"))
                shared_dir = os.path.join(render_root_abs, "images", *rel_stem.split("/"))
                canonical_cache_dir = os.path.join(cache_target_root, *rel_stem.split("/"))
                doc_base_name = os.path.basename(rel_stem)

                with open(src_abs, "r", encoding="utf-8") as f:
                    content = f.read()

                validate_markdown_links(src_abs, content)
                validate_markdown_images(src_abs, content)

                nb_title = extract_title(content, os.path.basename(src_abs))
                toc_entries.append((anchor_id, nb_title))

                segments = parse_notebook_segments(
                    content,
                    doc_base_name=doc_base_name,
                    output_dir=render_dest_dir,
                    shared_images_dir=shared_dir,
                    default_format="png",
                    default_drawlib_cell_mode=jupyter_cfg.drawlib_cell_mode,
                    require_file=True,
                )

                md_drawlib_count = sum(
                    1 for s in segments if s.kind == "drawlib" and s.cell_mode == "markdown"
                )
                progress = FileBuildProgress(
                    global_step,
                    total_files,
                    file_name=f"/{lang}/{rel_path}",
                    name_width=name_width,
                    image_width=image_width,
                )
                progress.update(0, md_drawlib_count, done=False)

                _render_markdown_mode_drawlib_segments(
                    segments,
                    processor=processor,
                    source_abs=src_abs,
                    progress=progress,
                    cache_images_dir=canonical_cache_dir,
                    static_frame=static_frame,
                )

                exec_result: NotebookExecutionResult | None = None
                if jupyter_cfg.execute:
                    exec_result = execute_notebook_cells(
                        segments,
                        source_path=src_abs,
                        styles_path=loc_styles,
                        utils_path=loc_utils,
                        project_root=abs_in,
                        doc_base_name=doc_base_name,
                        output_dir=None,
                    )

                progress.update(md_drawlib_count, md_drawlib_count, done=True)

                nb_body_html = render_notebook_body_html(
                    segments,
                    execution_result=exec_result,
                    include_toolbar=False,
                    for_pdf=True,
                    source_dir=os.path.dirname(src_abs),
                    project_root=abs_in,
                )
                current_rel_dir = os.path.dirname(rel_path)
                nb_body_html = _rewrite_jupyter_pdf_chapter_links(
                    nb_body_html,
                    chapter_anchors,
                    current_rel_dir,
                )

                break_style = (
                    ' style="page-break-before: always; break-before: page;"'
                    if (page_break and c_idx > 1)
                    else ""
                )
                esc_anchor = html.escape(anchor_id, quote=True)
                chapters_html.append(
                    f'<section id="{esc_anchor}" class="pdf-chapter jupyter-pdf-chapter"{break_style}>\n'
                    f"{nb_body_html}\n"
                    "</section>"
                )

            resolved_title = (
                (title.strip() if title else "")
                or manifest.project.title.strip()
                or (toc_entries[0][1] if toc_entries else "")
                or "Drawlib Notebooks"
            )
            body_parts: list[str] = []
            if generate_index and toc_entries:
                cover_html = _build_jupyter_pdf_cover_html(
                    report_title=resolved_title,
                    description=resolve_localized_description(manifest, lang),
                    toc_title=lang_cfg.toc_title,
                    toc_entries=toc_entries,
                    page_break=page_break,
                )
                body_parts.append(cover_html)
            body_parts.extend(chapters_html)
            combined_body = "\n\n".join(body_parts)

            composed_css = _compose_jupyter_pdf_css(abs_in, manifest.project.style, lang=lang)
            full_html = render_pdf_document(
                body_html=combined_body,
                title=resolved_title,
                template_path=None,
                lang=lang,
                css_content_override=composed_css,
                body_class="pdf-document jupyter-pdf-document",
            )

            dest_abs = resolve_multi_locale_dest(default_parent, base_name, output_file, lang, ".pdf")
            os.makedirs(os.path.dirname(dest_abs), exist_ok=True)
            export_html_to_pdf(full_html, dest_abs, timestamp=timestamp)
            generated_paths[lang] = dest_abs

    return generated_paths[i18n_cfg.default_lang]


def build_single_jupyter_pdf(
    src_abs: str,
    output_file: str | None = None,
    *,
    manifest: ProjectManifest,
    proj_root: str,
    lang: str,
    title: str | None = None,
    page_break: bool = True,
    generate_index: bool = False,
    styles_path: str | None = None,
    utils_path: str | None = None,
    no_cache: bool = False,
    timestamp: bool = False,
    static_frame: Literal["first", "last"] | int = "last",
) -> str:
    """Compile a single Markdown notebook inside a ``jupyter`` project into a PDF report."""
    with open(src_abs, "r", encoding="utf-8") as f:
        content = f.read()

    validate_markdown_links(src_abs, content)
    validate_markdown_images(src_abs, content)

    search_dir = os.path.dirname(src_abs)
    loc_styles, loc_utils = resolve_styles_and_utils(search_dir, styles_path, utils_path)
    jupyter_cfg = manifest.jupyter or JupyterConfig()
    doc_base_name = os.path.splitext(os.path.basename(src_abs))[0]
    nb_title = extract_title(content, os.path.basename(src_abs))

    if output_file:
        if os.path.isdir(output_file) or output_file.endswith((os.sep, "/")):
            dest_abs = os.path.abspath(os.path.join(output_file, f"{doc_base_name}.pdf"))
        else:
            dest_abs = os.path.abspath(output_file)
    else:
        dest_abs = os.path.join(search_dir, f"{doc_base_name}.pdf")

    with tempfile.TemporaryDirectory(prefix="drawlib_jupyter_pdf_single_") as tmp_dir:
        canonical_cache_dir = os.path.join(os.path.dirname(dest_abs), f"{doc_base_name}_pdf_images")
        segments = parse_notebook_segments(
            content,
            doc_base_name=doc_base_name,
            output_dir=tmp_dir,
            default_format="png",
            default_drawlib_cell_mode=jupyter_cfg.drawlib_cell_mode,
            require_file=True,
        )
        processor = DrawlibBlockProcessor(
            styles_path=loc_styles,
            utils_path=loc_utils,
            no_cache=no_cache,
            project_root=proj_root,
        )
        _render_markdown_mode_drawlib_segments(
            segments,
            processor=processor,
            source_abs=src_abs,
            cache_images_dir=canonical_cache_dir,
            static_frame=static_frame,
        )

        exec_result: NotebookExecutionResult | None = None
        if jupyter_cfg.execute:
            exec_result = execute_notebook_cells(
                segments,
                source_path=src_abs,
                styles_path=loc_styles,
                utils_path=loc_utils,
                project_root=proj_root,
                doc_base_name=doc_base_name,
                output_dir=None,
            )

        nb_body_html = render_notebook_body_html(
            segments,
            execution_result=exec_result,
            include_toolbar=False,
            for_pdf=True,
            source_dir=search_dir,
            project_root=proj_root,
        )

    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", doc_base_name).strip("-").lower() or "notebook-1"
    anchor_id = f"chapter-1-{slug}"
    esc_anchor = html.escape(anchor_id, quote=True)
    chapter_section = f'<section id="{esc_anchor}" class="pdf-chapter jupyter-pdf-chapter">\n{nb_body_html}\n</section>'

    resolved_title = (
        (title.strip() if title else "")
        or nb_title
        or manifest.project.title.strip()
        or "Drawlib Notebook"
    )
    body_parts: list[str] = []
    if generate_index:
        lang_cfg = get_language_config(lang)
        cover_title = (title.strip() if title else "") or manifest.project.title.strip() or nb_title
        body_parts.append(
            _build_jupyter_pdf_cover_html(
                report_title=cover_title,
                description=resolve_localized_description(manifest, lang),
                toc_title=lang_cfg.toc_title,
                toc_entries=[(anchor_id, nb_title)],
                page_break=page_break,
            )
        )
    body_parts.append(chapter_section)
    combined_body = "\n\n".join(body_parts)

    composed_css = _compose_jupyter_pdf_css(proj_root, manifest.project.style, lang=lang)
    full_html = render_pdf_document(
        body_html=combined_body,
        title=resolved_title,
        template_path=None,
        lang=lang,
        css_content_override=composed_css,
        body_class="pdf-document jupyter-pdf-document",
    )

    os.makedirs(os.path.dirname(dest_abs), exist_ok=True)
    export_html_to_pdf(full_html, dest_abs, timestamp=timestamp)
    return dest_abs
