#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汉字字模库 · 读取器（从技能目录的 data/ 直接读 zip，不解压）
覆盖：CJK 全部汉字 + 英文/拉丁/数字 + 中英文标点 + 全角符号 + 箭头/数学/制表/几何等

用法：
    import sys
    sys.path.insert(0, "<技能目录>/scripts")
    from hanzi_render import glyph, text_mask, render_text, put_text, measure, advance
"""
import io
import json
import os
import zipfile
from PIL import Image, ImageChops

# 技能目录结构：
#   <skill>/SKILL.md
#   <skill>/scripts/hanzi_render.py   ← 本文件
#   <skill>/data/汉字字模库_全库.zip
#   <skill>/data/advances.json
_SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP = os.environ.get("HANZI_ZIP", os.path.join(_SKILL_ROOT, "data", "汉字字模库_全库.zip"))
ADV_JSON = os.environ.get("HANZI_ADV", os.path.join(_SKILL_ROOT, "data", "advances.json"))

PREFIX = "汉字字模库_全库/"
CELL = 128
COLS = 32
ROWS = 32
PER = COLS * ROWS

_conf = None
_pages = {}
_adv = None


def _load():
    global _conf
    if _conf is None:
        z = zipfile.ZipFile(ZIP)
        raw = z.read(PREFIX + "hanziku_index.json")
        _conf = (z, json.loads(raw.decode("utf-8"))["ids"])
    return _conf


def _load_adv():
    global _adv
    if _adv is None:
        try:
            with open(ADV_JSON, "r", encoding="utf-8") as f:
                _adv = json.load(f)
        except Exception:
            _adv = {}
    return _adv


def page(p):
    """取第 p 页（4096x4096 灰度图），带缓存"""
    if p not in _pages:
        z, _ = _load()
        bio = io.BytesIO(z.read(PREFIX + "page_%03d.png" % p))
        _pages[p] = Image.open(bio).convert("L")
    return _pages[p]


def glyph(ch, size=128):
    """取单字字模。返回 size x size 的灰度图（字=255），无此字返回 None"""
    _, ids = _load()
    v = ids.get(ch)
    if v is None:
        return None
    im = page(v // PER)
    k = v % PER
    col, row = k % COLS, k // COLS
    g = im.crop((col * CELL, row * CELL, col * CELL + CELL, row * CELL + CELL))
    if size != CELL:
        g = g.resize((int(size), int(size)), Image.LANCZOS)
    return g


def advance(ch, size):
    """该字的排字宽度（比例字宽，单位与 size 一致；来自 data/advances.json）"""
    a = _load_adv()
    v = a.get(ch)
    if v is not None and v > 0:
        return v * size / 1000.0
    return float(size)


def measure(text, size, spacing=0):
    return sum(advance(ch, size) + spacing for ch in text)


def text_mask(text, size, spacing=0):
    """一行字的蒙版（L 模式，字=255）。按字宽比例排字，中英标点混排自然。
    宽度 = 各字 advance 之和（≈ measure）"""
    ads = [advance(ch, size) + spacing for ch in text]
    W = max(1, int(sum(ads)))
    m = Image.new("L", (W, int(size)), 0)
    x = 0.0
    for ch, a in zip(text, ads):
        g = glyph(ch, size)
        if g is not None:
            layer = Image.new("L", (W, int(size)), 0)
            layer.paste(g, (int(round(x + (a - spacing - size) / 2)), 0))
            m = ImageChops.lighter(m, layer)
        x += a
    return m


def render_text(text, size=96, gap=4, fg=0, bg=255, wrap=18):
    """整段文字排成一张 L 模式图（等宽换行，仍按比例字宽排）"""
    lines = [text[i:i + wrap] for i in range(0, len(text), wrap)] or [""]
    W = int(max(measure(ln, size) for ln in lines)) + gap * 2 + 8
    H = len(lines) * (size + gap) + gap
    canvas = Image.new("L", (W, H), bg)
    for li, line in enumerate(lines):
        m = text_mask(line, size)
        canvas.paste(fg, (gap, gap + li * (size + gap)), m)
    return canvas


def put_text(img, text, cx, cy, size, color=(0, 0, 0), spacing=2, glow=None, glow_r=8):
    """把一行字居中贴到已有 RGB 图上。glow 给颜色就会先铺一层模糊光晕"""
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
    im = render_text("汉字字模库 2025 · Aa Bb！", 96)
    im.save(os.path.join(_SKILL_ROOT, "selftest.png"))
    print("selftest ok", im.size)
