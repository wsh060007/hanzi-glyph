#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汉字字模库 · 读取器（从 zip 直接读，不解压）
仓库：https://github.com/wsh060007/hanzi-glyph
用法：
    from hanzi_render import glyph, text_mask, render_text, put_text
"""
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

_candidates = [
    os.environ.get("HANZI_ZIP", ""),
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "汉字字模库_全库.zip"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "汉字字模库_全库.zip"),
    "/sdcard/Download/汉字字模库_全库.zip",
]

ZIP = next((p for p in _candidates if p and os.path.exists(p)), "/sdcard/Download/汉字字模库_全库.zip")

_conf = None
_pages = {}


def _load():
    global _conf
    if _conf is None:
        z = zipfile.ZipFile(ZIP)
        raw = z.read(_PREFIX + "hanziku_index.json")
        _conf = (z, json.loads(raw.decode("utf-8"))["ids"])
    return _conf


def page(p):
    """取第 p 页（4096x4096 灰度图），带缓存"""
    if p not in _pages:
        z, _ = _load()
        bio = io.BytesIO(z.read(_PREFIX + "page_%03d.png" % p))
        _pages[p] = Image.open(bio).convert("L")
    return _pages[p]


def glyph(ch, size=128):
    """取单字字模。返回 size x size 灰度图（字处为 255）；无此字返回 None"""
    _, ids = _load()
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
    """一行字的蒙版（L 模式，字=255）。宽 = len(text)*(size+spacing)"""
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
    """整段文字排成一张 L 模式图"""
    lines = [text[i:i + wrap] for i in range(0, len(text), wrap)] or [""]
    W = wrap * (size + gap)
    H = len(lines) * (size + gap) + gap
    canvas = Image.new("L", (W, H), bg)
    for li, line in enumerate(lines):
        x = gap
        for ch in line:
            g = glyph(ch, size)
            if g is not None:
                canvas.paste(g, (x, gap + li * (size + gap)))
            x += size + gap
    return canvas


def put_text(img, text, cx, cy, size, color=(0, 0, 0), spacing=2, glow=None, glow_r=8):
    """把一行字居中贴到已有 RGB 图上。glow 给颜色就先铺一层模糊光晕"""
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
    im = render_text("汉字字模库", 96)
    im.save("/sdcard/Download/hanzi_selftest.png")
    print("selftest ok", im.size)
