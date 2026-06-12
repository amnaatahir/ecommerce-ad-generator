"""Regenerate the sample creatives committed under ``examples/``.

Run from the repository root::

    python examples/generate_examples.py

This requires Pillow to be installed.
"""

import os

from adgen import Product, render

HERE = os.path.dirname(os.path.abspath(__file__))

SAMPLES = [
    (
        Product(name="Wireless Headphones", price="$79",
                tagline="Hear everything, everywhere."),
        "sale", "square", "headphones_sale.png",
    ),
    (
        Product(name="Aroma Ceramic Mug", price="$18",
                tagline="Mornings, upgraded."),
        "minimal", "banner", "mug_minimal_banner.png",
    ),
    (
        Product(name="Trailblazer Backpack", price="$129",
                tagline="Built for the long way round."),
        "bold", "story", "backpack_bold_story.png",
    ),
]


def main() -> None:
    for product, template, size, filename in SAMPLES:
        out = os.path.join(HERE, filename)
        render(product, template=template, size=size, out=out)
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
