#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hanzi glyph renderer — reads glyph atlas straight from the zip (no extraction).

    from hanzi_render import glyph, text_mask, render_text, put_text

Data: data/汉字字模库_全库.zip (inside this skill) or $HANZI_ZIP.
"""
import glob
import io
import json
import os
import zipfile

from PIL import Image

CELL = 128
COLS = 32
ROWS = 32
PER = COLS * ROWS
_PREFIX = "汉字字模库_全库/"

_HERE = os.path.dirname(os.path.abspath(__file__))
_SKILL = os.path.dirname(_HERE)


def _candidates():
    yield os.environ.get("HANZI_ZIP", "")
    for d in (os.path.join(_SKILL, "data"), _HERE, os.getcwd(),
              os.path.join(os.path.expanduser("~"), ".hanzi-glyph"),
              "/sdcard/Download"):
        if not d:
            continue
        yield os.path.join(d, "汉字字模库_全库.zip")
        for p in sorted(glob.glob(os.path.join(d, "*.zip"))):
            yield p
    yield "/sdcard/Download/汉字字模库_全库.zip"


def find_zip():
    for p in _candidates():
        if p and os.path.isfile(p):
            return p
    return "/sdcard/Download/汉字字模库_全库.zip"


ZIP = find_zip()

_conf = None
_pages = {}


def _load():
    global _conf
    if _conf is None:
        z = zipfile.ZipFile(ZIP)
        names = z.namelist()
        idx_name = next((n for n in names if n.endswith("hanziku_index.json")), None)
        if idx_name is None:
            raise ValueError("hanziku_index.json not found in " + ZIP)
        prefix = idx_name[: -len("hanziku_index.json")]
        raw = z.read(idx_name)
        _conf = (z, json.loads(raw.decode("utf-8"))["ids"], prefix)
    return _conf


def page(p):
    """Load atlas page p (4096×4096, mode L) — cached."""
    if p not in _pages:
        z, _, prefix = _load()
        bio = io.BytesIO(z.read(prefix + "page_%03d.png" % p))
        _pages[p] = Image.open(bio).convert("L")
    return _pages[p]


def glyph(ch, size=128):
    """One character -> L-mode image (ink = 255), or None if not in the atlas."""
    _, ids, _ = _load()
    v = ids.get(ch)
    if v is None:
        return None
    im = page(v // PER)
    k = v % PER
    col, row = k % COLS, k // COLS
    g = im.crop((col * CELL, row * CELL, col * CELL + CELL, row * CELL + CELL))
    if size != CELL:
        g = g.resize((size, size), Image.LANCZOS)
    return g


def text_mask(text, size, spacing=2):
    """One line -> L mask (ink = 255). Width = len(text)*(size+spacing)."""
    w = len(text) * (size + spacing)
    m = Image.new("L", (w, size), 0)
    x = 0
    for ch in text:
        g = glyph(ch, size)
        if g is not None:
            m.paste(g, (x, 0))
        x += size + spacing
    return m


def render_text(text, size=96, gap=4, fg=0, bg=255, wrap=18):
    """Whole paragraph -> one L-mode image with automatic wrapping."""
    lines = [text[i:i + wrap] for i in range(0, len(text), wrap)] or [""]
    w = wrap * (size + gap)
    h = len(lines) * (size + gap) + gap
    canvas = Image.new("L", (w, h), bg)
    for li, line in enumerate(lines):
        x = gap
        for ch in line:
            g = glyph(ch, size)
            if g is not None:
                canvas.paste(g, (x, gap + li * (size + gap)))
            x += size + gap
    return canvas


def put_text(img, text, cx, cy, size, color=(0, 0, 0), spacing=2,
             glow=None, glow_r=8):
    """Draw one line centred at (cx, cy) on an RGB image. Returns its box."""
    m = text_mask(text, size, spacing)
    bw, bh = m.size
    x = int(cx - bw / 2)
    y = int(cy - bh / 2)
    if glow is not None:
        from PIL import ImageFilter
        gm = m.filter(ImageFilter.GaussianBlur(glow_r))
        img.paste(Image.new("RGB", (bw, bh), glow), (x, y), gm)
    img.paste(Image.new("RGB", (bw, bh), color), (x, y), m)
    return (x, y, bw, bh)


if __name__ == "__main__":
    print("atlas:", ZIP)
    render_text("汉字字模库", 96).save("hanzi_selftest.png")
    print("selftest ok")
