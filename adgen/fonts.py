"""Font loading with a graceful fallback.

We try to load a real TrueType font (so we can scale text to any pixel
size) from a small list of fonts that commonly ship with Windows, macOS
and Linux. If none are found we fall back to Pillow's built-in bitmap
font, which cannot be scaled but keeps the library working everywhere.
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import List, Optional

from PIL import ImageFont

# Candidate font files for "regular" and "bold" weights, in priority
# order. Paths cover Windows, macOS and common Linux distros. Users can
# override the search with the ADGEN_FONT / ADGEN_FONT_BOLD env vars.
_REGULAR_CANDIDATES: List[str] = [
    "DejaVuSans.ttf",
    "arial.ttf",
    "Arial.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]

_BOLD_CANDIDATES: List[str] = [
    "DejaVuSans-Bold.ttf",
    "arialbd.ttf",
    "Arial-Bold.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


@lru_cache(maxsize=8)
def _find_font_path(bold: bool) -> Optional[str]:
    env_key = "ADGEN_FONT_BOLD" if bold else "ADGEN_FONT"
    candidates = list(_BOLD_CANDIDATES if bold else _REGULAR_CANDIDATES)
    override = os.environ.get(env_key)
    if override:
        candidates.insert(0, override)

    for path in candidates:
        try:
            # ImageFont can load by bare name (it searches well-known
            # dirs) or by absolute path; truetype raises if it can't.
            ImageFont.truetype(path, 16)
            return path
        except (OSError, IOError):
            continue
    return None


def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    """Load a font at ``size`` px, falling back to the PIL default.

    The returned object is always usable with ``ImageDraw`` text APIs.
    When no scalable font is available the size argument is ignored
    (Pillow's default bitmap font is fixed size).
    """
    size = max(1, int(size))
    path = _find_font_path(bold)
    if path is not None:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            pass
    return ImageFont.load_default()


def has_scalable_font() -> bool:
    """True when a real TrueType font was found (text scaling works)."""
    return _find_font_path(False) is not None
