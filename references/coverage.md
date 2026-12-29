# Coverage & data layout

**Total: 99019 glyphs, 97 pages** (32×32 = 1024 cells per page, 128×128 px, 1-bit).

## Blocks

| # | Block | Code range | Count | Start id |
|---|---|---|---|---|
| 1 | CJK Basic | U+ 4E00-U+ 9FFF | 20992 | 0 |
| 2 | Ext A | U+ 3400-U+ 4DBF | 6592 | 20992 |
| 3 | Ext B | U+ 20000-U+ 2A6DF | 42720 | 27584 |
| 4 | Ext C | U+ 2A700-U+ 2B73F | 4160 | 70304 |
| 5 | Ext D | U+ 2B740-U+ 2B81F | 223 | 74464 |
| 6 | Ext E | U+ 2B820-U+ 2CEAF | 5774 | 74687 |
| 7 | Ext F | U+ 2CEB0-U+ 2EBEF | 7473 | 80461 |
| 8 | Ext I | U+ 2EBF0-U+ 2EE5F | 622 | 87934 |
| 9 | Ext G | U+ 30000-U+ 3134F | 4939 | 88556 |
| 10 | Ext H | U+ 31350-U+ 323AF | 4192 | 93495 |
| 11 | 拉丁补充 | U+ 00A0-U+ 00FF | 96 | 97687 |
| 12 | ASCII | U+ 0020-U+ 007E | 95 | 97783 |
| 13 | 常用标点 | U+ 2000-U+ 206F | 34 | 97878 |
| 14 | 箭头 | U+ 2190-U+ 21FF | 25 | 97912 |
| 15 | 单位符号 | U+ 2100-U+ 214F | 16 | 97937 |
| 16 | 圈号序号 | U+ 2460-U+ 24FF | 160 | 97953 |
| 17 | CJK标点 | U+ 3000-U+ 303F | 64 | 98113 |
| 18 | 全角符号 | U+ FF00-U+ FFEF | 224 | 98177 |
| 19 | 拉丁扩展A | U+ 0100-U+ 017F | 30 | 98401 |
| 20 | 拉丁扩展B | U+ 0180-U+ 024F | 23 | 98431 |
| 21 | 希腊字母 | U+ 0370-U+ 03FF | 49 | 98454 |
| 22 | 西里尔字母 | U+ 0400-U+ 04FF | 66 | 98503 |
| 23 | 数字形式 | U+ 2150-U+ 218F | 24 | 98569 |
| 24 | 数学运算符 | U+ 2200-U+ 22FF | 75 | 98593 |
| 25 | 杂项技术符号 | U+ 2300-U+ 23FF | 27 | 98668 |
| 26 | 制表符 | U+ 2500-U+ 257F | 128 | 98695 |
| 27 | 几何图形 | U+ 25A0-U+ 25FF | 40 | 98823 |
| 28 | 杂项符号 | U+ 2600-U+ 26FF | 50 | 98863 |
| 29 | 装饰符号 | U+ 2700-U+ 27BF | 38 | 98913 |
| 30 | 竖排标点 | U+ FE10-U+ FE1F | 10 | 98951 |
| 31 | CJK兼容标点 | U+ FE30-U+ FE4F | 32 | 98961 |
| 32 | 半角形式 | U+ FE50-U+ FE6F | 26 | 98993 |

25 ultra-rare CJK code points (Ext D 1, E 2, F 15, I 2, G 5) have no glyph in the
source fonts and are not in the atlas. Emoji and colour icons are not included.

## Fonts

- CJK Basic + Ext A and all ASCII/symbol blocks: Source Han Sans CN Regular (SIL OFL 1.1)
- Ext B–I: Plangothic P1/P2 (SIL OFL 1.1)

See `LICENSE-FONTS.md` for the licence notice.

## Glyph code and address

Every character has a fixed id (0…99018); glyph code = `H` + 6 digits, e.g. `H000123`.

```
page = id // 1024
cell = id % 1024
col  = cell % 32
row  = cell // 32
pixel box = (col*128, row*128, col*128+128, row*128+128)
```

Ids run in block order: Basic → A → B → C → D → E → F → I → G → H →
ASCII / symbol blocks (id 97687 onward). A character keeps its address forever.

## Atlas geometry

- 97 pages, each 4096×4096 px, 1-bit
- 32 × 32 = 1024 cells per page, 128×128 px per cell
- 1-bit ink: 255 = glyph, 0 = background
- `hanziku_index.json` maps character → id
- `hanziku_码表.csv` gives char, code point, glyph code, page, col, row, block
- `advances.json` gives the proportional advance of every glyph in 1/1000 em

## Rebuilding / changing style

`build_hanziku_full.py` inside the zip regenerates the base CJK atlas (~3 min).
Top of file: `FONTS` (swap to `SourceHanSerifCN-Regular.otf` for a Song-style
atlas) and `CELL` (128 → 64 / 256). The ASCII/symbol blocks were appended in a
second pass with the same 128-px cell and Source Han Sans Regular; a rebuilt
atlas gets a new id order — do not mix two atlases.
