---
name: hanzi-glyph
description: Typeset real characters into images from a 99,019-glyph bitmap atlas instead of letting an image model draw them — all Unicode CJK blocks (Basic + Ext A–I), ASCII letters and digits, Chinese & English punctuation, full-width forms, arrows, math, box-drawing and geometric symbols. Use when the user asks to put Chinese/English text onto a picture, make a signboard, poster, cover, banner, label, price tag or watermark, render typeset text into an image, or fix garbled "fake" text produced by an image generator (Nano Banana, GPT-Image, Stable Diffusion, Midjourney, video generators).
license: MIT
---

# Hanzi Glyph Library (movable type for AI images)

## If your plan contains text — read this first

Everything you might want to write is **already in the library**
(`data/glyph_index.json`, 99,019 characters). You never draw a character —
you **ask for it**.

1. Check coverage (no Pillow needed):
   `python3 scripts/hanzi_lookup.py "老街锅贴 ¥12/串！"`
   -> `{"ok": true, "missing": [], "slots": [{"ch": "老", "code": "H007995"}, ...]}`
2. Emit text as a slot list — text + box, never pixels:
   `[{"text": "老街锅贴", "box": [70, 40, 560, 130], "color": "#FFE9A8"}]`
3. Render: `python3 scripts/text_overlay.py base.png items.json out.png`

Rule: every string in the picture (signs, menus, packaging, prices,
watermarks, phone screens, even the smallest background signboard) comes from
the atlas. If `ok=false` (missing characters), reword the text — never fall
back to letting the image model draw characters.

## In-place replacement (NOT a sticker on top)

Text must look like it was printed on that sign, not pasted over the picture.
Use `quad` (the four corners of the sign in perspective) and `erase: true`:

```json
[{
  "text": "老街锅贴",
  "quad": [[60,42],[560,18],[572,175],[52,196]],
  "color": "#FFE9A8", "bold": 1,
  "erase": true, "erase_pad": 8,
  "blur": 0.8, "opacity": 0.95, "shade": 1.0
}]
```

- `erase: true` — wipes the characters that the image model painted, filling with
  the surrounding colour (feathered, with light grain). Without it you get a sticker.
- `quad` — four corners (TL, TR, BR, BL) of the sign face; the text is
  perspective-warped to sit exactly in that plane.
- `blur` — match the depth of field: 0.4–1 for foreground, 1.5–3 for mid/far signs.
- `shade` — brightness factor: 0.75–0.9 for dim corners, 1.05–1.2 for spotlit signs.
- `opacity` — 0.9–0.97 usually reads more natural than 1.0.
- Big signs: `bold: 1`; small distant signs: keep `bold: 0`, `stroke_w: 0`.

Workflow: prompt the image model for a **blank** sign -> get the four corners ->
typeset with `quad` + `erase` + `blur` + `shade`.

## Hard rules (MUST follow whenever the output image contains text)

1. **Never let the image model draw characters.** Prompt the generator with
   empty signs / blank boards ("no text, no letters, no watermark"). Every
   visible string is typeset afterwards from the atlas.
2. **Cover ALL text, not just the big sign.** Signboards, menu boards, price
   tags, packaging, posters, phone screens, road signs, banners — including
   small and far-away background signs. A tiny background sign is still text:
   it must be atlas glyphs, not model-painted squiggles.
3. **After generating, scan the image** (zoom into every sign) and list every
   text element. Any text not produced by this atlas is a defect — wipe that
   area and re-typeset it.
4. Correct order only:
   (a) scene prompt with blank signs -> (b) image -> (c) JSON list of
   {text, box} -> (d) `scripts/text_overlay.py` -> (e) final image.

### Prompt template for the image model

```
<scene description>. All signs, signboards, banners, menus and labels are
BLANK — no text, no letters, no logos with writing, no watermark. Leave clean
flat areas where signs sit so text can be typeset later.
```

Then ask the model for the boxes and run:

```
python3 scripts/text_overlay.py base.png items.json out.png
```

```json
[{"text": "烧烤大排档", "box": [1420, 40, 420, 130], "color": "#FFFFFF"}]
```

### Small / distant signs

`text_overlay.py` scales glyphs down automatically; 20–28 px is still crisp
because the atlas is 1-bit. For very distant signs (below ~14 px) either omit
the text or keep the sign blank — never generate fake glyphs.



Image models cannot write Chinese or small Latin text properly — they have no
glyph concept, they only paint pixels that look like a character, so signs turn
into gibberish. This skill removes glyph generation from the equation: take each
character from a pre-rendered 128×128 bitmap atlas, place it where the layout
says, colour it.

**Rule of thumb: the model decides which character, where, how big, what colour.
The atlas decides the shape.**

## Install (for AI agents / hosts)

Download and unpack the release zip into your skills folder so that the folder
layout above is preserved (`hanzi-glyph/SKILL.md`, `hanzi-glyph/scripts/`,
`hanzi-glyph/data/`):

```
https://github.com/wsh060007/hanzi-glyph/releases/download/v1.1.0/hanzi-glyph-v1.1.0.zip
```

- Requires Python 3 + `Pillow` + `numpy` (`pip install -r requirements.txt`).
- No network access is needed after install; the glyph atlas ships inside the zip (28.6 MB).
- Verify: `python3 scripts/hanzi_render.py` should print `selftest ok`.
- If your host cannot run Python, you can still follow this file by hand: take the
  characters from `data/hanziku_index.json`, but rendering needs the reader script.

## Package layout

```
hanzi-glyph/
├── SKILL.md                     ← this file
├── README.md
├── LICENSE-FONTS.md             ← font licence notice (Source Han Sans / Plangothic, SIL OFL 1.1)
├── references/coverage.md       ← full block list and glyph-count table
├── scripts/
│   ├── hanzi_render.py          ← reader: glyph / text_mask / render_text / put_text / measure
│   └── text_overlay.py          ← batch typesetter (JSON list → pasted text)
├── data/
│   ├── 汉字字模库_全库.zip        ← atlas pages + index + code table (99,019 glyphs / 97 pages)
│   └── advances.json            ← proportional advance widths (1/1000 em)
├── examples/sign_card.py
├── plugin/hanzi_glyph_control.js
└── requirements.txt             ← Pillow, numpy
```

All paths are resolved **relative to the skill folder** (`__file__`), no absolute
paths anywhere. Override with env vars `HANZI_ZIP` / `HANZI_ADV` if needed.

## Quick start

```python
import sys
sys.path.insert(0, "<skill>/scripts")
from hanzi_render import glyph, text_mask, render_text, put_text, measure

put_text(img, "老张烧烤 ¥12/串！", 400, 120, 56, (255, 244, 210), glow=(226, 78, 50))
```

`img` is any PIL `RGB` image. That is the whole integration.

## Steps

1. Decide the wording and the layout box (width × height) for each line.
2. Pick a size: `w = measure(text, 100)` then `size = min(max_size, box_w * 100 / w)`.
3. Chinese, English letters, digits and punctuation are **all** in the atlas —
   no need to leave gaps for them any more.
4. Draw with `put_text` (centred), `text_mask` (own layout) or `text_overlay.py`
   (batch, from a JSON list).
5. Verify: open the output image and read the characters — they must be exact.

## API

| call | purpose |
|---|---|
| `glyph(ch, size=128)` | one character → `L`-mode image, ink = 255, `None` if missing |
| `text_mask(text, size, spacing=0)` | one line → `L` mask, proportional width ≈ `measure()` |
| `measure(text, size, spacing=0)` | width of that line in pixels |
| `advance(ch, size)` | advance width of one character (reads `data/advances.json`) |
| `render_text(text, size=96, gap=4, fg=0, bg=255, wrap=18)` | whole paragraph → `L` image |
| `put_text(img, text, cx, cy, size, color, spacing=2, glow=None, glow_r=8)` | paste one line centred onto an RGB image |

Masks are pure black/white; any RGB colour works, glow is a blurred copy of the
mask drawn behind the solid text.

### Batch typesetting (`scripts/text_overlay.py`)

```bash
python3 scripts/text_overlay.py base.png items.json out.png
```

```json
[{"text": "老字号牛肉面", "box": [190, 120, 820, 150],
  "color": "#FFE9A8", "stroke": "#2A1206", "stroke_w": 2, "bold": 1}]
```

Fields: `text`, `box` ([x,y,w,h]), `color`, `stroke`, `stroke_w`, `bold`,
`rotate`, `quad` (4-point perspective), `shadow`.

## Output format

Deliver the finished image file (PNG). If several signs were drawn, list each
text string used and where it sits, so the user can check them at a glance.

## Coverage & data

**99,019 glyphs, 97 pages** (32×32 = 1024 cells per page, 128×128 px, 1-bit):

- **Hanzi 97,687** — Unicode CJK Basic 20992 + Ext A 6592 + B 42720 + C 4160 +
  D 223 + E 5774 + F 7473 + I 622 + G 4939 + H 4192. 25 ultra-rare code points
  are missing (their source fonts have no glyph).
- **Symbols / ASCII 1,332** (ids 97687 onward) — ASCII printable 95, Latin-1
  supplement 96, Latin Ext A/B 53, Greek 49, Cyrillic 66, general punctuation
  34, number forms 24, arrows 25, letterlike/units 16, math operators 75, misc
  technical 27, box drawing 128, geometric shapes 40, misc symbols 50,
  dingbats 38, enclosed alphanumerics 160, vertical forms 10, CJK punctuation
  64, CJK compatibility forms 32, half-width forms 26, full-width forms 224.

Fonts: **Source Han Sans CN Regular** (SIL OFL 1.1) for CJK Basic + Ext A and
all ASCII/symbol blocks; **Plangothic P1/P2** (SIL OFL 1.1) for Ext B–I.
See `LICENSE-FONTS.md` for the licence notice and `references/coverage.md` for
the per-block table.

## Glyph code and address

Every character has a fixed id (0…99018); glyph code = `H` + 6 digits, e.g.
`H000123`.

```
page = id // 1024
cell = id % 1024
col  = cell % 32
row  = cell // 32
pixel box = (col*128, row*128, col*128+128, row*128+128)
```

Ids are assigned in block order: Basic → A → B → C → D → E → F → I → G → H →
ASCII/symbols (97687 onward). The same character always keeps the same address.

## Model protocol (working with an image model)

The model never writes pixels. It only reports
`{"slot": "H000123", "box": [x, y, w, h]}`; the renderer looks up the glyph,
scales it to the box and pastes it, colour supplied by the renderer. Glyph
accuracy is therefore completely outside the generation step.

## Performance tips

- Each page is 4096×4096, lazily loaded and cached; watch memory when many pages are touched
- For thousands of glyphs, crop whole blocks with `page()` first and scale once at the end
- Missing character: `glyph()` returns `None` — skip silently, never raise

## Troubleshooting

- `FileNotFoundError ... data/汉字字模库_全库.zip`: make sure the package is fully
  extracted with `data/` and `scripts/` side by side, or set `HANZI_ZIP`
- Wrong letter spacing: check `data/advances.json` exists (without it spacing falls
  back to full-width)
- Rebuild / change font style: see `references/coverage.md` (Rebuilding section)
- Font licence: see `LICENSE-FONTS.md`
