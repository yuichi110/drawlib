# Copyright (c) 2026 Yuichi Ito (yuichi@yuichi.com)
#
# This software is licensed under the Apache License, Version 2.0.
# For more information, please visit: https://github.com/yuichi110/drawlib
#
# This software is provided "as is", without warranty of any kind,
# express or implied, including but not limited to the warranties of
# merchantability, fitness for a particular purpose and noninfringement.


"""Canvas implementation module."""

from __future__ import annotations

import contextlib
import io
import json
import os
from collections.abc import Callable
from typing import Any

from matplotlib import pyplot
from matplotlib.text import Text
from PIL import Image

from drawlib._core.l1_core import (
    drawlib_settings,
    ensure_cache_dir_ignores,
    get_script_path,
    get_script_relative_path,
    logger,
    validate_call,
)
from drawlib._core.l2_types import (
    ImageFormat,
)
from drawlib._core.l3_colors import ColorUtils
from drawlib._core.l3_images import Dimage, quantize_pil_for_gif
from drawlib._core.l4_canvas._base import CanvasBase
from drawlib._core.l4_canvas._image import CanvasImageFeature
from drawlib._core.l4_canvas._line import CanvasLineFeature
from drawlib._core.l4_canvas._shapes import CanvasShapeFeature
from drawlib._core.l4_canvas._text import CanvasTextFeature
from drawlib._core.l4_canvas._text_utils import resolve_svg_font_info


class Canvas(
    CanvasShapeFeature,
    CanvasLineFeature,
    CanvasTextFeature,
    CanvasImageFeature,
    CanvasBase,
):
    """Drawlib's canvas class.

    This class provides functionality to draw various shapes, images, lines,
    text, and apply patches on a matplotlib canvas. It supports saving the
    canvas to various image formats.
    """

    def __init__(self) -> None:
        """Initializes a Canvas object.

        Initializes an instance of Canvas by calling the constructors of its
        superclass features: CanvasShapeFeature, CanvasLineFeature,
        CanvasTextFeature, CanvasImageFeature, and CanvasBase.
        """
        super().__init__()

    def _render_with_grid(self, zorder: int, render_fn: Callable[[], None]) -> None:
        """Render the canvas with grid lines overlaid, then remove grid and drawing artists from axes."""
        temp_artists = list(self._artists)
        self._artists.clear()
        self._draw_grid(zorder)
        render_fn()
        self._remove_artists_from_ax()  # remove grid
        self._artists.clear()
        self._artists.extend(temp_artists)
        self._remove_artists_from_ax()  # remove drawing items

    @validate_call
    def show(self) -> None:
        """Show canvas illustration."""
        if self._active_animation is not None:
            logger.warning("Animation cannot be previewed in GUI. Use save() to export as an APNG, WebP, or GIF file.")

        self._set_background()
        zorder = self._draw_items()
        self._remove_margin()

        is_grid = self._grid or drawlib_settings.get_force_grid()
        if not is_grid:
            pyplot.show()
            self._remove_artists_from_ax()
            return

        self._render_with_grid(zorder, pyplot.show)

    @validate_call
    def get_dimage(self) -> Dimage:
        """Get the canvas illustration as a Dimage object in memory.

        Renders the current canvas items in-memory and returns the result
        as a Dimage object without saving to disk.

        Returns:
            Dimage: The rendered canvas image.
        """
        self._set_background()
        zorder = self._draw_items()
        self._remove_margin()

        is_grid = self._grid or self._grid_only or drawlib_settings.get_force_grid()
        buf = io.BytesIO()

        if is_grid:
            self._render_with_grid(zorder, lambda: pyplot.savefig(buf, format="png"))
        else:
            pyplot.savefig(buf, format="png")
            self._remove_artists_from_ax()  # remove drawing items

        buf.seek(0)
        pil_img = Image.open(buf)
        pil_img.load()
        return Dimage(pil_img)

    @validate_call
    def save(
        self,
        file: str | None = None,
        format: ImageFormat | None = None,
    ) -> None:
        """Save canvas illustration to file.

        Args:
            file (optional): File path to save the image. Default is "<script-name>.png".
            format (optional): Image format to save. Default is "png".

        Returns:
            None

        Notes:
            If no arguments are provided, the canvas is saved as "<scriptfilename>.png"
            in the script's directory. For example, calling save() in a script "mydir/image1.py"
            will generate "mydir/image1.png".
        """
        if drawlib_settings.get_suppress_save():
            return

        if self._active_animation is not None:
            file_path = self._get_save_file_path(file, format)
            self._create_parent_directory(file_path)
            anim = self._active_animation
            self._active_animation = None
            anim._save(file_path, format=format)
            self._clear_artists()
            return

        file_path = self._get_save_file_path(file, format)
        self._set_background()
        zorder = self._draw_items()
        self._remove_margin()
        self._create_parent_directory(file_path)

        is_grid = self._grid or drawlib_settings.get_force_grid()

        # save normal image
        if not self._grid_only:
            self._save_figure_target(file_path, format=format)
            if not is_grid:
                self._remove_artists_from_ax()  # remove drawing items
                return

        def save_grid_image() -> None:
            if self._grid_only:
                target_path = file_path
            else:
                name, extension = os.path.splitext(file_path)
                target_path = f"{name}_grid{extension}"
            self._save_figure_target(target_path, format=format)

        self._render_with_grid(zorder, save_grid_image)

    def _save_figure_target(self, target_path: str, format: ImageFormat | None = None) -> None:
        """Write the active Matplotlib figure to disk in the resolved format (including GIF and SVG)."""
        norm_fmt = str(format).lower() if format is not None else None
        _, ext = os.path.splitext(target_path)
        ext_lower = ext.lower()

        if norm_fmt == "gif" or ext_lower == ".gif":
            buf = io.BytesIO()
            pyplot.savefig(buf, format="png")
            buf.seek(0)
            with Image.open(buf) as raw_im:
                q_frame, trans_idx = quantize_pil_for_gif(raw_im)
                gif_opts: dict[str, Any] = {"format": "GIF", "optimize": trans_idx is None}
                if trans_idx is not None:
                    gif_opts["transparency"] = trans_idx
                q_frame.save(target_path, **gif_opts)
            return

        is_svg = bool(norm_fmt == "svg" or ext_lower == ".svg")
        eff_mpl_fmt = "png" if (norm_fmt == "apng" or ext_lower == ".apng") else format
        save_kwargs: dict[str, Any] = {"format": eff_mpl_fmt} if eff_mpl_fmt is not None else {}
        svg_font_records: list[dict[str, str]] = []
        if is_svg:
            save_kwargs["metadata"] = {"Date": None}
            svg_font_records = self._collect_svg_font_metadata()
        pyplot.savefig(target_path, **save_kwargs)
        if is_svg and svg_font_records:
            self._inject_svg_font_metadata(target_path, svg_font_records)

    def _collect_svg_font_metadata(self) -> list[dict[str, str]]:
        """Collect unique font metadata records from active Text artists on the canvas."""
        seen_families: set[str] = set()
        records: list[dict[str, str]] = []
        for artist in self._artists:
            if isinstance(artist, Text) and artist.get_text():
                fp = artist.get_fontproperties()
                fname = fp.get_file() if fp is not None else None
                if isinstance(fname, bytes):
                    fname = fname.decode("utf-8")
                if fname:
                    info = resolve_svg_font_info(str(fname))
                    if info.unique_family not in seen_families:
                        seen_families.add(info.unique_family)
                        records.append(
                            {
                                "family": info.unique_family,
                                "rel_path": info.rel_bundle_path,
                                "src": info.src_spec,
                                "format": info.font_format,
                            }
                        )
        return records

    @staticmethod
    def _inject_svg_font_metadata(svg_file_path: str, records: list[dict[str, str]]) -> None:
        """Embed drawlib-svg-fonts JSON comment into a saved SVG file."""
        if not records or not os.path.isfile(svg_file_path):
            return
        with contextlib.suppress(OSError):
            with open(svg_file_path, "r", encoding="utf-8") as f:
                content = f.read()
            payload = json.dumps(records, ensure_ascii=False, separators=(",", ":"))
            comment = f"<!-- drawlib-svg-fonts: {payload} -->\n"
            if "</svg>" in content:
                content = content.replace("</svg>", f"{comment}</svg>", 1)
            else:
                content = f"{content}\n{comment}"
            with open(svg_file_path, "w", encoding="utf-8") as f:
                f.write(content)

    def _remove_artists_from_ax(self) -> None:
        """Remove all artists from the axis.

        This method iterates over the list of artists stored in the instance
        and removes each one from the axis. This is typically used to clear
        the current plot by removing all plot elements that were previously
        added.

        Returns:
            None
        """
        for artist in self._artists:
            artist.remove()

    def _clear_artists(self) -> None:
        """Clear all artists safely from the canvas without resetting canvas configurations."""
        for artist in self._artists:
            with contextlib.suppress(Exception):
                artist.remove()
        self._artists.clear()

    @staticmethod
    def _get_save_file_path(file: str | None, format: str | None) -> str:
        """Get the file path for saving the canvas.

        Args:
            file (str): File path to save the image.
            format (str): Image format to save.

        Returns:
            str: File path to save the canvas.
        """
        output_dir = drawlib_settings.get_output_dir()
        if file is None:
            script_path = get_script_path()
            parent_dir = os.path.dirname(script_path)
            name = os.path.basename(script_path)
            name_without_ext = os.path.splitext(name)[0]
            ext = "png" if format is None else format
            target_dir = output_dir if output_dir is not None else parent_dir
            file_path = f"{os.path.join(target_dir, name_without_ext)}.{ext}"

        elif output_dir is not None and not os.path.isabs(file):
            file_path = os.path.join(output_dir, file)
        else:
            file_path = get_script_relative_path(file)

        return file_path

    def _set_background(self) -> None:
        """Set the background color and alpha of the canvas."""
        has_color_alpha = False
        if self._background_color is not None:
            background_color = self._background_color
            if not isinstance(background_color, str) and len(background_color) == 4:
                has_color_alpha = True
        else:
            background_color = (255, 255, 255, 1.0)
            has_color_alpha = True

        if self._background_alpha is not None:
            background_alpha: float = self._background_alpha
        elif has_color_alpha and not isinstance(background_color, str):
            # set user specified alpha in color as alpha-value
            background_alpha = float(background_color[-1])
        else:
            background_alpha = 1.0

        mplot_rgba = ColorUtils.get_mplot_rgba(background_color, background_alpha)
        self._fig.patch.set_facecolor(mplot_rgba)
        self._ax.patch.set_alpha(0)

    def _draw_items(self) -> int:
        """Draw all the items (shapes, lines, text, etc.) on the canvas.

        Returns:
            int: Z-order of the last drawn item.
        """
        from drawlib._core.l4_canvas._line_utils import LineUtils  # noqa: PLC0415

        for msg in LineUtils.check_arrowhead_segment_warnings(self._artists, self._width):
            if msg not in self._geometry_warnings:
                self._geometry_warnings.append(msg)

        zorder = 0
        for artist in self._artists:
            artist.zorder = zorder
            zorder += 1
            self._ax.add_artist(artist)
        return zorder

    def _remove_margin(self) -> None:
        """Remove the margins from the canvas."""
        self._fig.tight_layout()
        self._fig.subplots_adjust(left=0, right=1, bottom=0, top=1)

    @staticmethod
    def _create_parent_directory(file_path: str) -> None:
        """Create the parent directory for the save file path.

        Args:
            file_path (str): File path to save the image.
        """
        directory = os.path.dirname(file_path)
        os.makedirs(name=directory, exist_ok=True)
        curr = os.path.abspath(directory)
        while True:
            if os.path.basename(curr) == ".drawlib":
                ensure_cache_dir_ignores(curr)
                break
            parent = os.path.dirname(curr)
            if parent == curr or not parent:
                break
            curr = parent

    def _draw_grid(self, zorder: int) -> None:
        """Draw grid lines on the canvas.

        Args:
            zorder (int): Z-order of the grid lines.
        """
        center_x = self._width / 2
        center_y = self._height / 2

        # get pitchs
        if self._grid_xpitch is None:
            xpitch = self._width / 10
        else:
            xpitch = self._grid_xpitch

        if self._grid_ypitch is None:
            ypitch = self._height / 10
        else:
            ypitch = self._grid_ypitch

        # create vertical grid lines
        i = 1
        while True:
            x = i * xpitch
            if x >= self._width:
                break
            if x != center_x:
                self.line((x, 0), (x, self._height), style=self._grid_style)
            i += 1

        # create horizontal lines
        i = 1
        while True:
            y = i * ypitch
            if y >= self._height:
                break
            if y != center_y:
                self.line((0, y), (self._width, y), style=self._grid_style)
            i += 1

        # create center grid lines
        self.line((center_x, 0), (center_x, self._height), style=self._grid_centerstyle)
        self.line((0, center_y), (self._width, center_y), style=self._grid_centerstyle)

        # draw grid lines
        for artist in self._artists:
            artist.zorder = zorder
            zorder += 1
            self._ax.add_artist(artist)


canvas = Canvas()

# basics
clear = canvas.clear
setup = canvas.setup
get_dimage = canvas.get_dimage
save = canvas.save
show = canvas.show
shape = canvas.shape
transform = canvas.transform


# image
image = canvas.image

# line
line = canvas.line
line_curved = canvas.line_curved
line_bezier1 = canvas.line_bezier1
line_bezier2 = canvas.line_bezier2
line_arc = canvas.line_arc
lines = canvas.lines
lines_curved = canvas.lines_curved
lines_bezier = canvas.lines_bezier

# original
rhombus = canvas.rhombus
trapezoid = canvas.trapezoid
parallelogram = canvas.parallelogram
triangle = canvas.triangle
star = canvas.star
gear = canvas.gear
math_symbol = canvas.math_symbol
chevron = canvas.chevron
bubblespeech = canvas.bubblespeech
lightning = canvas.lightning
explosion = canvas.explosion
tag = canvas.tag
plaque = canvas.plaque

# original arrow
arrow = canvas.arrow
arrow_polyline = canvas.arrow_polyline
arrow_arc = canvas.arrow_arc
arrow_l = canvas.arrow_l
arrow_u = canvas.arrow_u

# patches
arc = canvas.arc
brace = canvas.brace
checkmark = canvas.checkmark
circle = canvas.circle
clock = canvas.clock
cloud = canvas.cloud
cube = canvas.cube
cylinder = canvas.cylinder
document = canvas.document
ellipse = canvas.ellipse
face = canvas.face
fan = canvas.fan
forbidden = canvas.forbidden
funnel = canvas.funnel
heart = canvas.heart
moon = canvas.moon
pin = canvas.pin
polygon = canvas.polygon
rectangle = canvas.rectangle
regularpolygon = canvas.regularpolygon
ribbon = canvas.ribbon
shield = canvas.shield
sun = canvas.sun
wedge = canvas.wedge

# text
text = canvas.text
text_latex = canvas.text_latex
text_vertical = canvas.text_vertical

# dutil
get_charwidth_from_fontsize = canvas.get_charwidth_from_fontsize
get_fontsize_from_charwidth = canvas.get_fontsize_from_charwidth
