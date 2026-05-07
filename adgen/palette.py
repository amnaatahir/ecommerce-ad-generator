"""Color schemes used by the ad templates.

A palette is a small dataclass describing the handful of colors a
creative needs: background colors (one or two for gradients), the
primary text color, a muted/secondary text color, and an accent color
used for CTA buttons and badges.

All colors are RGB tuples so they can be handed straight to Pillow.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

RGB = Tuple[int, int, int]


@dataclass(frozen=True)
class Palette:
    """A named set of colors for a creative."""

    name: str
    bg_top: RGB
    bg_bottom: RGB
    text: RGB
    muted: RGB
    accent: RGB
    on_accent: RGB = (255, 255, 255)

    @property
    def is_gradient(self) -> bool:
        return self.bg_top != self.bg_bottom


PALETTES: Dict[str, Palette] = {
    "midnight": Palette(
        name="midnight",
        bg_top=(18, 24, 48),
        bg_bottom=(38, 16, 64),
        text=(245, 246, 252),
        muted=(176, 182, 210),
        accent=(255, 196, 61),
        on_accent=(24, 20, 8),
    ),
    "sunset": Palette(
        name="sunset",
        bg_top=(255, 122, 89),
        bg_bottom=(255, 61, 113),
        text=(255, 255, 255),
        muted=(255, 226, 222),
        accent=(28, 28, 40),
        on_accent=(255, 255, 255),
    ),
    "mint": Palette(
        name="mint",
        bg_top=(225, 245, 238),
        bg_bottom=(196, 235, 224),
        text=(22, 56, 48),
        muted=(80, 120, 110),
        accent=(13, 148, 110),
        on_accent=(255, 255, 255),
    ),
    "paper": Palette(
        name="paper",
        bg_top=(248, 247, 244),
        bg_bottom=(240, 238, 232),
        text=(28, 28, 30),
        muted=(110, 110, 116),
        accent=(220, 38, 38),
        on_accent=(255, 255, 255),
    ),
    "ocean": Palette(
        name="ocean",
        bg_top=(13, 71, 161),
        bg_bottom=(2, 119, 189),
        text=(255, 255, 255),
        muted=(199, 224, 244),
        accent=(255, 213, 79),
        on_accent=(26, 35, 60),
    ),
}

DEFAULT_PALETTE = "midnight"


def get_palette(name: str | None) -> Palette:
    """Return a palette by name, falling back to the default.

    Raises ``KeyError`` for an unknown explicit name so callers/CLI can
    surface a helpful error, but treats ``None`` as "use default".
    """
    if name is None:
        return PALETTES[DEFAULT_PALETTE]
    try:
        return PALETTES[name]
    except KeyError as exc:
        raise KeyError(
            f"Unknown palette {name!r}. Available: {', '.join(sorted(PALETTES))}"
        ) from exc
