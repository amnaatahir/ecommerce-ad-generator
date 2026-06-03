"""Smoke tests: render to a temp file and assert it is a real image.

These tests are skipped automatically if Pillow is not installed so the
suite stays importable in a bare environment.
"""

import os
import tempfile

import pytest

PIL = pytest.importorskip("PIL")  # noqa: N816
from PIL import Image  # noqa: E402

from adgen import Product, render  # noqa: E402
from adgen.templates import SIZES, TEMPLATES  # noqa: E402


def _product():
    return Product(
        name="Wireless Headphones",
        price="$79",
        tagline="Hear everything, everywhere.",
    )


def test_render_creates_file():
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "out.png")
        path = render(_product(), template="sale", size="square", out=out)
        assert os.path.exists(path)
        assert os.path.getsize(path) > 0


def test_render_dimensions_match_size():
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "banner.png")
        render(_product(), template="minimal", size="banner", out=out)
        with Image.open(out) as img:
            assert img.size == (1200, 628)


@pytest.mark.parametrize("template", sorted(TEMPLATES))
@pytest.mark.parametrize("size", sorted(SIZES))
def test_all_templates_and_sizes_render(template, size):
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, f"{template}_{size}.png")
        render(_product(), template=template, size=size, out=out)
        with Image.open(out) as img:
            assert img.size == SIZES[size].dimensions


def test_missing_image_is_ignored_gracefully():
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "noimg.png")
        product = Product(name="Mug", price="$12", image_path="does-not-exist.png")
        render(product, template="bold", size="square", out=out)
        assert os.path.exists(out)
