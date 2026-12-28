# hanzi-glyph — 汉字字模库（活字印刷式）

**Put real Chinese characters into images.** Instead of letting an image model
paint (and garble) Chinese text, every character is taken from a 97,687-glyph
bitmap atlas and stamped where the layout says.

用于解决 AI 绘图 / 视频里中文字乱码的老问题：字形不从模型生成，从字模库取。

## What's inside

```
SKILL.md                    skill spec (English, trigger-based description)
scripts/hanzi_render.py     renderer — reads the atlas straight from the zip
data/汉字字模库_全库.zip      96 atlas pages + index + CSV map + generator
references/coverage.md      block-by-block coverage, glyph code, geometry
examples/sign_card.py       minimal runnable example
preview.png                 example output
requirements.txt            Pillow, numpy
LICENSE                     MIT (code)
LICENSE-FONTS.md            SIL OFL 1.1 attribution for the source fonts
```

## Usage

```python
from hanzi_render import glyph, text_mask, render_text, put_text

put_text(img, "老张烧烤", cx=450, cy=140, size=76,
         color=(255, 244, 210), glow=(226, 80, 52))
```

`glyph(ch, size)` · `text_mask(text, size)` · `render_text(text, size)` ·
`put_text(img, text, cx, cy, size, color, glow=...)`

## Coverage

Unicode CJK: Basic 20,992 + Ext A 6,592 + B 42,720 + C 4,160 + D 223 + E 5,774
+ F 7,473 + I 622 + G 4,939 + H 4,192 = **97,687** characters (25 ultra-rare code
points have no glyph in the source fonts).

Punctuation, digits and Latin letters are not in the atlas — they are skipped.

## Data & licence

Atlas rendered from Source Han Sans and Plangothic (both SIL OFL 1.1).
Code MIT. The atlas is shipped as rendered bitmaps, not as font files.
