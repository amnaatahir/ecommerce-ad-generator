"""The creative renderer.

This module owns all the pixel-pushing. Given a :class:`Product`, a
template name and a size name it composes a finished ad image with
Pillow and writes it to disk (or returns the in-memory ``Image``).

This revision adds word-wrapping and auto-shrinking headline typography
on top of the background/image composition. Price, tagline, CTA and the
sale badge follow in a later change.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple, Union

from PIL import Image, ImageDraw

from .fonts import load_font
from .palette import Palette, get_palette
from .templates import Size, Template, get_size, get_template

RGB = Tuple[int, int, int]


@dataclass
class Product:
    """The thing being advertised."""

    name: str
    price: str = ""
    tagline: str = ""
    cta: Optional[str] = None          # overrides template CTA if set
    image_path: Optional[str] = None   # optional product photo


# --------------------------------------------------------------------------
# low-level drawing helpers
# --------------------------------------------------------------------------

def _vertical_gradient(size: Tuple[int, int], top: RGB, bottom: RGB) -> Image.Image:
    """Build a top-to-bottom linear gradient image."""
    width, height = size
    base = Image.new("RGB", (1, height))
    px = base.load()
    if height == 1:
        px[0, 0] = top
    else:
        for y in range(height):
            t = y / (height - 1)
            px[0, y] = (
                round(top[0] + (bottom[0] - top[0]) * t),
                round(top[1] + (bottom[1] - top[1]) * t),
                round(top[2] + (bottom[2] - top[2]) * t),
            )
    return base.resize((width, height))


def _make_background(size: Size, palette: Palette) -> Image.Image:
    if palette.is_gradient:
        return _vertical_gradient(size.dimensions, palette.bg_top, palette.bg_bottom)
    return Image.new("RGB", size.dimensions, palette.bg_top)


def _text_size(draw: ImageDraw.ImageDraw, text: str, font) -> Tuple[int, int]:
    """Width/height of a single line, tolerant of Pillow versions."""
    if hasattr(draw, "textbbox"):
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        return right - left, bottom - top
    return draw.textsize(text, font=font)  # type: ignore[attr-defined]


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> List[str]:
    """Greedy word-wrap ``text`` to fit ``max_width`` pixels."""
    words = text.split()
    if not words:
        return [""]
    lines: List[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if _text_size(draw, candidate, font)[0] <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    start_px: int,
    max_width: int,
    *,
    bold: bool,
    max_lines: int = 3,
    min_px: int = 12,
) -> Tuple[object, List[str]]:
    """Pick the largest font size where ``text`` wraps within bounds."""
    px = max(min_px, int(start_px))
    while px >= min_px:
        font = load_font(px, bold=bold)
        lines = _wrap(draw, text, font, max_width)
        if len(lines) <= max_lines and all(
            _text_size(draw, ln, font)[0] <= max_width for ln in lines
        ):
            return font, lines
        px = int(px * 0.92) - 1
    font = load_font(min_px, bold=bold)
    return font, _wrap(draw, text, font, max_width)


def _draw_lines(
    draw: ImageDraw.ImageDraw,
    lines: List[str],
    font,
    xy: Tuple[int, int],
    fill: RGB,
    *,
    align: str,
    box_width: int,
    line_spacing: float = 1.12,
) -> int:
    """Draw wrapped lines; return the y just below the block."""
    x, y = xy
    for line in lines:
        w, h = _text_size(draw, line, font)
        if align == "center":
            lx = x + (box_width - w) // 2
        else:
            lx = x
        draw.text((lx, y), line, font=font, fill=fill)
        y += int(h * line_spacing)
    return y


def _place_product_image(
    canvas: Image.Image,
    image_path: str,
    panel: Tuple[int, int, int, int],
) -> None:
    """Fit a product photo (contain) centered within ``panel``."""
    px0, py0, px1, py1 = panel
    pw, ph = px1 - px0, py1 - py0
    if pw <= 0 or ph <= 0:
        return
    with Image.open(image_path) as src:
        product = src.convert("RGBA")
    scale = min(pw / product.width, ph / product.height)
    new_size = (max(1, int(product.width * scale)), max(1, int(product.height * scale)))
    product = product.resize(new_size, Image.LANCZOS)
    ox = px0 + (pw - product.width) // 2
    oy = py0 + (ph - product.height) // 2
    canvas.paste(product, (ox, oy), product)


# --------------------------------------------------------------------------
# public API
# --------------------------------------------------------------------------

def compose(
    product: Product,
    template: Union[str, Template, None] = None,
    size: Union[str, Size, None] = None,
    palette: Union[str, Palette, None] = None,
) -> Image.Image:
    """Render ``product`` into a Pillow image and return it."""
    tmpl = template if isinstance(template, Template) else get_template(template)
    canvas_size = size if isinstance(size, Size) else get_size(size)
    if isinstance(palette, Palette):
        pal = palette
    else:
        pal = get_palette(palette if palette is not None else tmpl.palette)

    width, height = canvas_size.dimensions
    short_edge = min(width, height)
    margin = int(short_edge * 0.075)
    content_w = width - 2 * margin

    img = _make_background(canvas_size, pal).convert("RGB")
    draw = ImageDraw.Draw(img)

    text_top = margin
    if product.image_path:
        panel_h = int(height * (0.46 if canvas_size.is_portrait else 0.40))
        panel = (margin, margin, width - margin, margin + panel_h)
        try:
            _place_product_image(img, product.image_path, panel)
            text_top = margin + panel_h + int(short_edge * 0.03)
        except (OSError, IOError, ValueError):
            text_top = margin

    headline = product.name.upper() if tmpl.uppercase_headline else product.name
    align = tmpl.align

    head_font, head_lines = _fit_font(
        draw, headline, int(short_edge * tmpl.headline_scale), content_w,
        bold=True, max_lines=3,
    )
    _draw_lines(draw, head_lines, head_font, (margin, text_top), pal.text,
                align=align, box_width=content_w)

    return img


def render(
    product: Product,
    template: Union[str, Template, None] = None,
    size: Union[str, Size, None] = None,
    out: str = "out.png",
    palette: Union[str, Palette, None] = None,
) -> str:
    """Render and save a creative; return the output path."""
    img = compose(product, template=template, size=size, palette=palette)
    img.save(out)
    return out
