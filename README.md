# Hanzi Glyph Library (hanzi-glyph)

> 99,019 glyphs: all Unicode CJK blocks (97,687) + English/Latin letters, digits,
> Chinese & English punctuation, full-width forms, arrows, math, box-drawing and
> geometric symbols (1,332). Everything is pre-rendered from open-source fonts and
> works offline — no system font files required.

## Package layout

| Path | Description |
|---|---|
| `SKILL.md` | Skill instructions (API, model protocol, troubleshooting) |
| `README.md` | This file |
| `LICENSE-FONTS.md` | Font licence notice (Source Han Sans, Plangothic) |
| `references/coverage.md` | Full block / count table |
| `scripts/hanzi_render.py` | Reader: `glyph` / `text_mask` / `render_text` / `put_text` / `measure` / `advance` |
| `scripts/text_overlay.py` | Batch typesetter: JSON list → glyphs pasted onto an image |
| `data/汉字字模库_全库.zip` | Atlas: `page_000.png … page_096.png` (97 pages × 32×32 cells × 128×128 px), `hanziku_index.json`, `hanziku_码表.csv` |
| `data/advances.json` | Proportional advance width per glyph (1/1000 em) |
| `examples/sign_card.py` | Minimal demo |
| `plugin/hanzi_glyph_control.js` | Operit auto-load rule plugin |

All paths are resolved **relative to the skill folder** (`__file__`); nothing
depends on absolute paths or system fonts. `HANZI_ZIP` / `HANZI_ADV` override the
data locations if needed.

## Quick start

```python
import sys
sys.path.insert(0, "hanzi-glyph/scripts")
from hanzi_render import glyph, text_mask, put_text, measure

put_text(img, "老张烧烤 ¥12/串！", 400, 200, 60, (255, 244, 210))
```

```bash
python3 hanzi-glyph/scripts/text_overlay.py base.png items.json out.png
```

## Data format

- One glyph = 128×128 px, 1-bit (ink = 255), packed 32×32 per 4096×4096 page.
- `page = id // 1024`, `cell = id % 1024`, `col = cell % 32`, `row = cell // 32`.
- `hanziku_index.json`: `{"meta": {...}, "ids": {character: id}}`.
- `hanziku_码表.csv`: char, code point, glyph code, page, col, row, block.
- `advances.json`: `{character: integer}`, 1000 = one em.

## Fonts

- CJK Basic + Ext A, and all ASCII / symbol blocks: **Source Han Sans CN Regular** (SIL OFL 1.1)
- Ext B–I: **Plangothic P1/P2** (SIL OFL 1.1)

See `LICENSE-FONTS.md` for the full notice. No font files are shipped in this
package — only rasterised bitmap glyphs derived from those open-source fonts.

## Rebuilding (optional)

The atlas is pre-generated; you only need this if you change fonts or add glyphs.

1. Install the fonts plus Pillow and fontTools.
2. Walk the blocks listed in `references/coverage.md` in order, render each glyph
   with `PIL.ImageFont` into 128×128 cells, 32×32 per 1-bit page.
3. Write `hanziku_index.json` (char → id) and `advances.json` (char → 1/1000 em).
4. Repack as `data/汉字字模库_全库.zip` (inner prefix `汉字字模库_全库/`).

## Known limitations

- 25 ultra-rare CJK code points (Ext D 1, E 2, F 15, I 2, G 5) have no glyph in the source fonts.
- 1-bit bitmaps look slightly coarse above ~200 px; downscale with LANCZOS or add a light blur/stroke.
- No emoji or colour icons.
- `text_mask` / `put_text` are single-line; call once per line, or use `text_overlay.py` with several boxes.
