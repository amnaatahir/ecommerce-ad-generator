# ecommerce-ad-generator

Generate polished e-commerce **ad creatives** from a simple product
description — no design tools, no paid APIs. Give it a product name,
price, tagline and (optionally) a product photo, pick a template and a
size, and `adgen` renders a ready-to-post social-media banner with
[Pillow](https://python-pillow.org/).

```
python -m adgen --product "Wireless Headphones" --price "$79" \
    --tagline "Hear everything" --template sale --size square --out out.png
```

## Features

- **Templates** — `minimal`, `bold`, and a `sale` layout with a discount badge.
- **Sizes** — square, story, banner and portrait presets for the major platforms.
- **Color schemes** — five hand-tuned palettes; gradients or solids.
- **Smart typography** — headlines auto-wrap and auto-shrink so text never overflows.
- **Optional product image** — fitted (contain) into a panel above the copy.
- **CTA button & price** drawn with the accent color.
- **Zero heavy dependencies** — just Pillow. Falls back to Pillow's built-in
  font if no TrueType font is found on the system.

## Install

```bash
git clone https://github.com/amnaatahir/ecommerce-ad-generator.git
cd ecommerce-ad-generator
pip install -r requirements.txt      # just Pillow
# or install the package (provides the `adgen` command):
pip install -e .
```

## Usage

### Command line

```bash
# Sale banner with a discount badge
python -m adgen --product "Wireless Headphones" --price "$79" \
    --tagline "Hear everything" --template sale --size square --out out.png

# Minimal banner with a product photo
python -m adgen -n "Aroma Ceramic Mug" -p "$18" -t "Mornings, upgraded." \
    --template minimal --size banner --image mug.png -o mug.png

# Bold story creative, palette overridden
python -m adgen -n "Trailblazer Backpack" -p "$129" \
    --template bold --size story --palette ocean -o backpack.png
```

After installing with `pip install -e .` the same is available as `adgen ...`.

### Library

```python
from adgen import Product, render

product = Product(
    name="Wireless Headphones",
    price="$79",
    tagline="Hear everything, everywhere.",
    image_path="headphones.png",   # optional
)

render(product, template="sale", size="square", out="out.png")
```

`compose(...)` returns the in-memory `PIL.Image` if you'd rather
post-process it yourself.

## Templates

| Template  | Look                              | Badge | Default palette |
|-----------|-----------------------------------|-------|-----------------|
| `minimal` | Clean, light, editorial           | no    | `paper`         |
| `bold`    | Large uppercase headline, dark    | no    | `midnight`      |
| `sale`    | Promo layout with discount badge  | yes   | `sunset`        |

## Sizes

| Size       | Pixels      | Use                                |
|------------|-------------|------------------------------------|
| `square`   | 1080 × 1080 | Instagram / Facebook feed          |
| `story`    | 1080 × 1920 | Instagram / Facebook / Snap story  |
| `banner`   | 1200 × 628  | Facebook / Twitter link card       |
| `portrait` | 1080 × 1350 | Instagram portrait                 |

## Palettes

`midnight`, `sunset`, `mint`, `paper`, `ocean`. Pass any of them with
`--palette` to override a template's default.

## Examples

Sample creatives live in [`examples/`](examples/). Regenerate them with:

```bash
python examples/generate_examples.py
```

(`examples/headphones_sale.png` is committed as a reference render.)

## Development

```bash
pip install -r requirements.txt pytest
pytest
```

The tests render every template/size combination to a temp file and
assert the resulting image exists with the expected dimensions. They are
skipped automatically if Pillow is not installed.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Amna Tahir.
