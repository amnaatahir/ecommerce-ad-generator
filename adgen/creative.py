"""The creative renderer.

This module owns all the pixel-pushing. Given a :class:`Product`, a
template name and a size name it composes a finished ad image with
Pillow and writes it to disk (or returns the in-memory ``Image``).

This first cut handles the background (solid or vertical gradient) and
fitting an optional product image into a panel. Text drawing is added
in later changes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple, Union

from PIL import Image, ImageDraw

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

    img = _make_background(canvas_size, pal).convert("RGB")
    ImageDraw.Draw(img)  # reserved for text drawing in later changes

    if product.image_path:
        panel_h = int(height * (0.46 if canvas_size.is_portrait else 0.40))
        panel = (margin, margin, width - margin, margin + panel_h)
        try:
            _place_product_image(img, product.image_path, panel)
        except (OSError, IOError, ValueError):
            pass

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
