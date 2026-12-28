# Coverage & data layout

## Blocks

| Block | Code range | Count |
|---|---|---|
| CJK Basic | U+4E00–U+9FFF | 20,992 |
| Ext A | U+3400–U+4DBF | 6,592 |
| Ext B | U+20000–U+2A6DF | 42,720 |
| Ext C | U+2A700–U+2B73F | 4,160 |
| Ext D | U+2B740–U+2B81F | 223 |
| Ext E | U+2B820–U+2CEAF | 5,774 |
| Ext F | U+2CEB0–U+2EBEF | 7,473 |
| Ext I | U+2EBF0–U+2EE5F | 622 |
| Ext G | U+30000–U+3134F | 4,939 |
| Ext H | U+31350–U+323AF | 4,192 |
| **Total** | | **97,687** |

25 code points have no glyph in the source fonts and are not in the atlas.

Punctuation (，。！？……), ASCII digits and Latin letters are **not** in the
atlas. `glyph()` returns `None` for them, and `text_mask()` simply leaves their
slot empty — leave extra spacing if you mix them in.

## Glyph code and address

Every character has a fixed id (0…97686); glyph code = `H` + 6 digits, e.g.
`H000123`.

```
page = id // 1024
cell = id % 1024
col  = cell % 32
row  = cell // 32
pixel box = (col*128, row*128, col*128+128, row*128+128)
```

Ids are assigned in block order: Basic → A → B → C → D → E → F → I → G → H,
ascending code point inside each block.

## Atlas geometry

- 96 pages, each 4096×4096 px, 1-bit
- 32 × 32 = 1024 cells per page, 128×128 px per cell
- 1-bit ink: 255 = glyph, 0 = background
- `hanziku_index.json` inside the zip maps character → id
- `hanziku_码表.csv` gives char, code point, glyph code, page, col, row, block

## Rebuilding / changing style

`build_hanziku_full.py` inside the zip regenerates everything (~3 min). Top of
file: `FONTS` (swap to `SourceHanSerifCN-Regular.otf` for a Song-style atlas) and
`CELL` (128 → 64 / 256). A rebuilt atlas gets a new id order — do not mix two
atlases.
