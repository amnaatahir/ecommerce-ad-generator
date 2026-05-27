"""Command-line interface for adgen.

Example::

    python -m adgen --product "Wireless Headphones" --price "$79" \\
        --tagline "Hear everything" --template sale --size square --out out.png
"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import __version__
from .creative import Product, render
from .palette import PALETTES
from .templates import SIZES, TEMPLATES


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="adgen",
        description="Generate polished e-commerce ad creatives with Pillow.",
    )
    parser.add_argument("--product", "-n", required=True,
                        help="Product name / headline.")
    parser.add_argument("--price", "-p", default="",
                        help='Price text, e.g. "$79" or "$79 was $99".')
    parser.add_argument("--tagline", "-t", default="",
                        help="Short supporting tagline.")
    parser.add_argument("--cta", default=None,
                        help="Call-to-action button text (overrides template).")
    parser.add_argument("--image", "-i", default=None,
                        help="Optional path to a product image.")
    parser.add_argument("--template", default="minimal",
                        choices=sorted(TEMPLATES),
                        help="Layout preset (default: minimal).")
    parser.add_argument("--size", default="square",
                        choices=sorted(SIZES),
                        help="Canvas size (default: square).")
    parser.add_argument("--palette", default=None,
                        choices=sorted(PALETTES),
                        help="Override the template's color scheme.")
    parser.add_argument("--out", "-o", default="out.png",
                        help="Output image path (default: out.png).")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    product = Product(
        name=args.product,
        price=args.price,
        tagline=args.tagline,
        cta=args.cta,
        image_path=args.image,
    )
    try:
        out = render(
            product,
            template=args.template,
            size=args.size,
            palette=args.palette,
            out=args.out,
        )
    except (OSError, ValueError, KeyError) as exc:
        print(f"adgen: error: {exc}", file=sys.stderr)
        return 1

    size = SIZES[args.size]
    print(f"Saved {args.template}/{args.size} ({size.width}x{size.height}) -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
