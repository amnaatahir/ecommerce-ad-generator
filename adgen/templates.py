"""Layout presets (templates) and canvas sizes.

A *template* describes how a creative is laid out: how big the headline
is, whether a discount badge is drawn, the default palette, and a few
typographic knobs. A *size* is just a pixel canvas dimension with a
sensible default for social platforms.

Keeping these as plain dataclasses (instead of subclasses with custom
draw code) means the renderer in :mod:`adgen.creative` stays the single
place that knows how to paint pixels, and adding a new look is mostly a
matter of tuning numbers here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Tuple


@dataclass(frozen=True)
class Size:
    """A named canvas size in pixels."""

    name: str
    width: int
    height: int

    @property
    def dimensions(self) -> Tuple[int, int]:
        return (self.width, self.height)

    @property
    def is_portrait(self) -> bool:
        return self.height > self.width


SIZES: Dict[str, Size] = {
    "square": Size("square", 1080, 1080),       # Instagram / FB feed
    "story": Size("story", 1080, 1920),         # IG / FB / Snap story
    "banner": Size("banner", 1200, 628),        # FB / Twitter link card
    "portrait": Size("portrait", 1080, 1350),   # IG portrait
}

DEFAULT_SIZE = "square"


@dataclass(frozen=True)
class Template:
    """A layout preset.

    Font sizes are expressed as a fraction of the canvas's shorter edge
    so a template looks consistent across square, story and banner
    canvases.
    """

    name: str
    palette: str
    headline_scale: float        # fraction of short edge for the headline
    tagline_scale: float
    price_scale: float
    uppercase_headline: bool = False
    show_badge: bool = False
    badge_text: str = "SALE"
    cta_text: str = "Shop now"
    align: str = "left"          # "left" or "center"
    # extra config a renderer may read
    extras: dict = field(default_factory=dict)


TEMPLATES: Dict[str, Template] = {
    "minimal": Template(
        name="minimal",
        palette="paper",
        headline_scale=0.085,
        tagline_scale=0.034,
        price_scale=0.060,
        uppercase_headline=False,
        show_badge=False,
        cta_text="Shop now",
        align="left",
    ),
    "bold": Template(
        name="bold",
        palette="midnight",
        headline_scale=0.115,
        tagline_scale=0.036,
        price_scale=0.070,
        uppercase_headline=True,
        show_badge=False,
        cta_text="Get yours",
        align="left",
    ),
    "sale": Template(
        name="sale",
        palette="sunset",
        headline_scale=0.100,
        tagline_scale=0.036,
        price_scale=0.075,
        uppercase_headline=True,
        show_badge=True,
        badge_text="-30%",
        cta_text="Grab the deal",
        align="left",
    ),
}

DEFAULT_TEMPLATE = "minimal"


def get_template(name: str | None) -> Template:
    """Return a template by name, falling back to the default."""
    if name is None:
        return TEMPLATES[DEFAULT_TEMPLATE]
    try:
        return TEMPLATES[name]
    except KeyError as exc:
        raise KeyError(
            f"Unknown template {name!r}. Available: {', '.join(sorted(TEMPLATES))}"
        ) from exc


def get_size(name: str | None) -> Size:
    """Return a canvas size by name, falling back to the default."""
    if name is None:
        return SIZES[DEFAULT_SIZE]
    try:
        return SIZES[name]
    except KeyError as exc:
        raise KeyError(
            f"Unknown size {name!r}. Available: {', '.join(sorted(SIZES))}"
        ) from exc
