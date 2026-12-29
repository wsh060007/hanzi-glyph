# Font Licence Notice (LICENSE-FONTS)

Every glyph in this package is **derived** from the open-source fonts listed
below and re-organised as 128×128 1-bit bitmaps (a glyph atlas). Bitmap
rasterisation counts as modification/derivation; the original fonts' copyright
and licence terms therefore apply to the atlas data as well.

## 1. Source Han Sans CN — Regular (思源黑体)

- Used for: CJK Basic (U+4E00–U+9FFF), Ext A (U+3400–U+4DBF), and all
  ASCII / Latin / digit / punctuation / full-width / symbol blocks (1,332 glyphs)
- Copyright: 2014–2024 Adobe (http://www.adobe.com/), with Reserved Font Name
  "Source". Google LLC.
- Licence: **SIL Open Font License, Version 1.1**
- Licence text: https://openfontlicense.org/open-font-license-official-text/
- Source: https://github.com/adobe-fonts/source-han-sans

## 2. Plangothic P1 / P2 (遍黑体)

- Used for: CJK Ext B – Ext I (about 67,000 glyphs)
- Author: Plangothic Project
- Licence: **SIL Open Font License, Version 1.1**
- Source: https://github.com/Fitzgerald-Porthmouth-Koenigsegg/Plangothic

## 3. SIL OFL 1.1 — key points

1. Free to use, study, modify and redistribute, including commercially and
   bundled with software/content.
2. Modified/derived fonts (including this bitmap atlas) **may not be sold by
   themselves**; they must be distributed together with software or content.
3. The copyright and licence notice (this file) must be kept with any
   redistribution.
4. Reserved Font Names of the originals may not be used for derivative
   products. This package is named "汉字字模库 / hanzi-glyph" and does not use
   "Source Han Sans / 思源黑体 / Plangothic" as a product name.
5. The fonts and this derivation are provided "as is", without warranty of any
   kind.

## 4. This package's own licence

Atlas compilation, index format, reader scripts
(`scripts/hanzi_render.py`, `scripts/text_overlay.py`) and documentation:
**MIT License**.

## 5. Compliance statement

- This package contains **no font files** (`.otf` / `.ttf`); it only contains
  bitmap glyphs rasterised from the open-source fonts above.
- It contains no glyphs from proprietary fonts (SimSun, Microsoft YaHei,
  PingFang, etc.).
