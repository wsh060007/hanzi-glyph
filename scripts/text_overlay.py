#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字模库 · 自动配字渲染器（text_overlay）
用法：
    python3 scripts/text_overlay.py 底图.png 文字清单.json 输出.png

文字清单格式（AI 只需报“写什么、放哪”）：
[
  {"text":"老字号牛肉面","box":[180,140,840,150],"color":"#FFE9A8",
   "stroke":"#3A1C00","stroke_w":2,"bold":1,"rotate":0},
  {"text":"牛肉面 15元/碗","box":[240,430,720,90],"color":"#FFFFFF"}
]
字段：
  text      必填，要写的字（全部字形取自字模库，缺字自动跳过）
  box       [x, y, w, h] 文字区域，自动缩放并居中填满
  color     文字颜色，默认 #FFFFFF
  stroke    描边颜色（可选），stroke_w 描边宽度 px（可选，默认 0）
  bold      加粗 0/1（可选）
  rotate    逆时针旋转角度（可选）
  quad      [[x1,y1],[x2,y2],[x3,y3],[x4,y4]] 四点透视（可选，优先于 box）
  shadow    投影 {"dx":4,"dy":6,"blur":8,"color":"#000000","alpha":130}（可选）
"""
import sys
import os
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from hanzi_render import glyph, advance, measure


def hex2rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def text_width(text, size):
    return measure(text, size)


def build_mask(text, size, bold=False):
    """全部字形从字模库取（汉字/英文/标点都要）；缺字形的位置只留空白"""
    ads = [advance(ch, size) for ch in text]
    pad = int(size * 0.3) + 6
    total = sum(ads)
    W = int(total) + pad * 2 + 4
    H = int(size * 1.45)
    m = Image.new("L", (W, H), 0)
    cx = pad
    for ch, adv in zip(text, ads):
        g = glyph(ch, int(size))
        if g is not None:
            gw = g.size[0]
            layer = Image.new("L", (W, H), 0)
            layer.paste(g, (int(cx + (adv - gw) / 2), int(size * 0.06)))
            if bold:
                layer.paste(g, (int(cx + (adv - gw) / 2) + max(1, int(size / 60)), int(size * 0.06)))
            m = ImageChops.lighter(m, layer)
        cx += adv
    return m


def make_stamp(text, size, color, stroke=None, stroke_w=0, bold=0,
               shadow=None, angle=0):
    mask = build_mask(text, size, bold=bool(bold))
    w, h = mask.size
    rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    if stroke_w > 0 and stroke:
        outer = mask.filter(ImageFilter.MaxFilter(int(stroke_w) * 2 + 1))
        rgba.paste(Image.new("RGBA", (w, h), hex2rgb(stroke) + (255,)), (0, 0), outer)
    rgba.paste(Image.new("RGBA", (w, h), hex2rgb(color) + (255,)), (0, 0), mask)

    if shadow:
        sh = shadow if isinstance(shadow, dict) else {}
        dx, dy = int(sh.get("dx", 4)), int(sh.get("dy", 6))
        blur = int(sh.get("blur", 8))
        sc = hex2rgb(sh.get("color", "#000000"))
        sa = int(sh.get("alpha", 130))
        sm = rgba.split()[3].filter(ImageFilter.GaussianBlur(blur))
        sm = sm.point(lambda v: int(v * sa / 255))
        base = Image.new("RGBA", (w + abs(dx) * 2 + 8, h + abs(dy) * 2 + 8), (0, 0, 0, 0))
        base.paste(Image.new("RGBA", (w, h), sc + (255,)),
                   (abs(dx) + dx, abs(dy) + dy), sm)
        base.paste(rgba, (abs(dx), abs(dy)), rgba)
        rgba = base

    if angle:
        rgba = rgba.rotate(angle, resample=Image.BICUBIC, expand=True)
    return rgba


def find_coeffs(src_pts, dst_pts):
    A, B = [], []
    for (sx, sy), (dx, dy) in zip(src_pts, dst_pts):
        A.append([dx, dy, 1, 0, 0, 0, -sx * dx, -sx * dy])
        A.append([0, 0, 0, dx, dy, 1, -sy * dx, -sy * dy])
        B += [sx, sy]
    return np.linalg.solve(np.array(A, float), np.array(B, float))


def fit_size(text, bw, bh):
    w100 = text_width(text, 100.0)
    s = min(bh * 0.80, bw * 100.0 / max(w100, 1))
    return max(8.0, s)


def paste_item(canvas, item):
    text = item.get("text", "")
    if not text:
        return
    color = item.get("color", "#FFFFFF")
    stroke = item.get("stroke")
    stroke_w = int(item.get("stroke_w", 0))
    bold = int(item.get("bold", 0))
    angle = float(item.get("rotate", 0))
    shadow = item.get("shadow")

    if item.get("quad"):
        quad = item["quad"]
        xs = [p[0] for p in quad]
        ys = [p[1] for p in quad]
        size = fit_size(text, max(xs) - min(xs), max(ys) - min(ys))
        stamp = make_stamp(text, size, color, stroke, stroke_w, bold, shadow, 0)
        sw, sh = stamp.size
        coeffs = find_coeffs([(0, 0), (sw, 0), (sw, sh), (0, sh)], quad)
        layer = stamp.transform(canvas.size, Image.PERSPECTIVE, tuple(coeffs), Image.BICUBIC)
        canvas.paste(layer, (0, 0), layer)
        return

    x, y, bw, bh = item["box"]
    size = fit_size(text, bw, bh)
    stamp = make_stamp(text, size, color, stroke, stroke_w, bold, shadow, angle)
    sw, sh = stamp.size
    canvas.paste(stamp, (int(x + bw / 2 - sw / 2), int(y + bh / 2 - sh / 2)), stamp)


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return
    base_path, json_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    canvas = Image.open(base_path).convert("RGBA")
    with open(json_path, "r", encoding="utf-8") as f:
        items = json.load(f)
    if isinstance(items, dict):
        items = items.get("items", [])
    for it in items:
        paste_item(canvas, it)
    canvas.convert("RGB").save(out_path)
    print("ok ->", out_path, canvas.size, len(items), "items")


if __name__ == "__main__":
    main()
