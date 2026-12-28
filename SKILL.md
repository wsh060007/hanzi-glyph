---
name: hanzi-glyph
description: Typeset real Chinese characters into images from a 97,687-glyph bitmap atlas instead of letting an image model draw them. Use when the user asks to put Chinese text onto a picture, make a Chinese signboard, poster, cover, banner, label, price tag or watermark with Chinese characters, render/typeset Chinese text into an image, or fix garbled "fake" Chinese characters produced by an image generator (Nano Banana, GPT-Image, Stable Diffusion, Midjourney, video generators). Covers all Unicode CJK blocks (Basic + Ext A–I).
license: MIT
---

# Hanzi Glyph Library (movable-type for AI images)

Image models cannot write Chinese. They have no glyph concept — they only paint
pixels that look like a character, so signs turn into gibberish.
This skill removes glyph generation from the equation: take each character from a
pre-rendered 128×128 bitmap atlas, place it where the layout says, colour it.

**Rule of thumb: the model decides which character, where, how big, what colour.
The atlas decides the shape.**

## Quick start

```python
import sys
sys.path.insert(0, "<skill>/scripts")
from hanzi_render import glyph, text_mask, render_text, put_text

put_text(img, "老张烧烤", cx=400, cy=120, size=56,
         color=(255, 244, 210), glow=(226, 78, 50))
```

`img` is any PIL `RGB` image. That is the whole integration.

## Steps

1. Decide the wording and the layout box (width × height) for each line.
2. Pick `size = min(max_size, (box_width - padding) // len(text))`.
3. Check the text is covered (see "Coverage"); punctuation, digits and Latin
   letters are NOT in the atlas and are skipped silently.
4. Draw with `put_text` (centred) or `text_mask` (when you need your own layout).
5. Verify: open the output image and read the characters — they must be exact.

## API

| call | purpose |
|---|---|
| `glyph(ch, size=128)` | one character → `L`-mode image, ink = 255, `None` if missing |
| `text_mask(text, size, spacing=2)` | one line → `L` mask, width `len(text)*(size+spacing)` |
| `render_text(text, size=96, gap=4, fg=0, bg=255, wrap=18)` | whole paragraph → `L` image |
| `put_text(img, text, cx, cy, size, color, spacing=2, glow=None, glow_r=8)` | paste one line centred onto an RGB image |

Masks are pure black/white; any RGB colour works, glow is a blurred copy of the
mask drawn behind the solid text.

## Output format

Deliver the finished image file (PNG). If several signs were drawn, list each
text string used and where it sits, so the user can check them at a glance.

## Coverage & data

97,687 characters = Unicode CJK Basic 20992 + Ext A 6592 + B 42720 + C 4160 +
D 223 + E 5774 + F 7473 + I 622 + G 4939 + H 4192. 25 ultra-rare code points
are missing (their source fonts have no glyph). Details:
`references/coverage.md`.

Data lives in `data/汉字字模库_全库.zip` (28.8 MB, 96 pages of 4096×4096 1-bit
PNG + `hanziku_index.json`). The renderer reads straight from the zip — never
unzip it.

## Rules

- Never let an image model "write" the Chinese text; draw it with this library.
- Keep it offline: the library never touches the network.
- For a tilted / perspective sign, first build the flat sign image (background +
  text) and warp the whole thing (`Image.transform(Image.PERSPECTIVE, coeffs)`
  or a numpy homography). Do not skew the text alone.
- Fonts inside the atlas: Source Han Sans (Basic + Ext A) and Plangothic (rest).
  Both SIL OFL 1.1 — see `LICENSE-FONTS.md`. Do not resell the atlas as a font.
- If `glyph()` returns `None` for a needed character, say so instead of guessing
  a lookalike.

## Requirements

Python 3.9+, `pip install -r requirements.txt` (Pillow, numpy).

## Troubleshooting

- `FileNotFoundError` for the zip → put `汉字字模库_全库.zip` into `data/`, or set
  the env var `HANZI_ZIP` to its path.
- Very large batch → load a page once (`page(n)`) and crop cells instead of
  calling `glyph()` thousands of times.
