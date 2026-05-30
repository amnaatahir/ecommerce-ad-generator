"""adgen - e-commerce ad creative generator.

A small, dependency-light toolkit for rendering polished social-media
ad creatives from a product description and an optional product image.

Typical usage::

    from adgen import Product, render

    product = Product(name="Wireless Headphones", price="$79",
                      tagline="Hear everything")
    render(product, template="sale", size="square", out="out.png")
"""

from .creative import Product, render
from .templates import TEMPLATES, SIZES, get_template, get_size
from .palette import PALETTES, get_palette

__all__ = [
    "Product",
    "render",
    "TEMPLATES",
    "SIZES",
    "PALETTES",
    "get_template",
    "get_size",
    "get_palette",
]

__version__ = "0.1.0"
