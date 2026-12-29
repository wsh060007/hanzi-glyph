#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字模库 · 就地换字渲染器（text_overlay）

思路：不是往图上“贴一张文字贴纸”，而是把招牌/招牌上原来那块字
「擦掉 → 按透视重排 → 跟现场光对色 → 跟景深同模糊」重印一遍。

用法：
    python3 scripts/text_overlay.py 底图.png 文字清单.json 输出.png

文字清单（JSON 数组）：
[
  {
    "text": "老街锅贴",
    "quad": [[60,42],[560,18],[572,175],[52,196]],   // 招牌四角（左上、右上、右下、左下）
    "color": "#FFE9A8",
    "erase": true,            // 先擦掉原来画上去的字（就近取背景色）
    "erase_pad": 8,           // 擦除范围向外多扩几像素
    "blur": 0.8,              // 跟画面景深一致（远景招牌给 1.5~3）
    "opacity": 0.95,          // 透明度
    "shade": 1.0,             // 亮度系数（比现场暗就 0.8，亮就 1.1）
    "stroke": "#3A1C00", "stroke_w": 2, "bold": 1,
    "rotate": 0,              // 没有 quad 时用 box + rotate
    "shadow": {"dx":2,"dy":4,"blur":6,"color":"#000000","alpha":110}
  }
]

也可以用 box 代替 quad：[x, y, w, h]（正对镜头、无透视时）。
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
    if isinstance(h, (tuple, list)):
        return tuple(int(c) for c in h[:3])
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def text_width(text, size):
    return measure(text, size)


def build_mask(text, size, bold=False):
    """所有字形从字模库取（汉字 / 英文 / 标点 / 全角符号）"""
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
               shadow=None, angle=0, opacity=1.0, blur=0.0):
    mask = build_mask(text, size, bold=bool(bold))
    w, h = mask.size
    rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    if stroke_w > 0 and stroke:
        ring = mask.filter(ImageFilter.MaxFilter(int(stroke_w) * 2 + 1))
        rgba.paste(Image.new("RGBA", (w, h), hex2rgb(stroke) + (255,)), (0, 0), ring)
    rgba.paste(Image.new("RGBA", (w, h), hex2rgb(color) + (255,)), (0, 0), mask)

    if shadow:
        sh = shadow if isinstance(shadow, dict) else {}
        dx, dy = int(sh.get("dx", 4)), int(sh.get("dy", 6))
        bl = int(sh.get("blur", 8))
        sc = hex2rgb(sh.get("color", "#000000"))
        sa = int(sh.get("alpha", 130))
        sm = rgba.split()[3].filter(ImageFilter.GaussianBlur(bl)).point(lambda v: int(v * sa / 255))
        base = Image.new("RGBA", (w + abs(dx) * 2 + 8, h + abs(dy) * 2 + 8), (0, 0, 0, 0))
        base.paste(Image.new("RGBA", (w, h), sc + (255,)), (abs(dx) + dx, abs(dy) + dy), sm)
        base.paste(rgba, (abs(dx), abs(dy)), rgba)
        rgba = base

    if angle:
        rgba = rgba.rotate(angle, resample=Image.BICUBIC, expand=True)
    if opacity < 1.0:
        a = rgba.split()[3].point(lambda v: int(v * opacity))
        rgba.putalpha(a)
    if blur and blur > 0.05:
        rgba = rgba.filter(ImageFilter.GaussianBlur(blur))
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
    return max(8.0, min(bh * 0.80, bw * 100.0 / max(w100, 1)))


def region_mask(canvas, item, pad=0):
    """生成区域蒙版（L）——quad 走多边形，box 走矩形；pad 向外扩张"""
    W, H = canvas.size
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    if item.get("quad"):
        q = item["quad"]
        d.polygon([tuple(p) for p in q], fill=255)
    else:
        x, y, w, h = item["box"]
        d.rectangle([x, y, x + w, y + h], fill=255)
    if pad > 0:
        m = m.filter(ImageFilter.MaxFilter(pad * 2 + 1))
    return m


def erase_region(canvas, item):
    """擦掉原字：用「大半径模糊后的周边像素」填回来，外圈羽化，不显硬边"""
    W, H = canvas.size
    mask = region_mask(canvas, item, pad=int(item.get("erase_pad", 8)))
    if mask.getbbox() is None:
        return
    bbox = mask.getbbox()
    rw, rh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rad = max(12, min(60, int(max(rw, rh) * 0.45)))
    # 只模糊 bbox 周边一块，省时间
    pad = rad + 4
    x0, y0 = max(0, bbox[0] - pad), max(0, bbox[1] - pad)
    x1, y1 = min(W, bbox[2] + pad), min(H, bbox[3] + pad)
    sub = canvas.crop((x0, y0, x1, y1))
    blur = sub.filter(ImageFilter.GaussianBlur(rad))
    # 轻微颗粒，避免一块死平
    arr = np.asarray(blur).astype(np.float32)
    rng = np.random.default_rng(7)
    arr += rng.normal(0, float(item.get("erase_noise", 3.0)), arr.shape)
    blur = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    sub_mask = mask.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(max(1.5, rad * 0.12)))
    canvas.paste(blur, (x0, y0), sub_mask)


def light_adjust(color, shade):
    r, g, b = color
    k = float(shade)
    return tuple(int(max(0, min(255, c * k))) for c in (r, g, b))


def paste_item(canvas, item):
    text = item.get("text", "")
    if not text:
        return
    if item.get("erase"):
        erase_region(canvas, item)

    color = light_adjust(hex2rgb(item.get("color", "#FFFFFF")), item.get("shade", 1.0))
    stroke = item.get("stroke")
    if stroke:
        stroke = "#%02X%02X%02X" % light_adjust(hex2rgb(stroke), item.get("shade", 1.0))
    stroke_w = int(item.get("stroke_w", 0))
    bold = int(item.get("bold", 0))
    angle = float(item.get("rotate", 0))
    shadow = item.get("shadow")
    opacity = float(item.get("opacity", 1.0))
    blur = float(item.get("blur", 0.0))

    if item.get("quad"):
        q = item["quad"]
        xs = [p[0] for p in q]
        ys = [p[1] for p in q]
        bw, bh = max(xs) - min(xs), max(ys) - min(ys)
        size = fit_size(text, bw, bh)
        stamp = make_stamp(text, size, color, stroke, stroke_w, bold, shadow, 0, opacity, 0)
        sw, sh = stamp.size
        coeffs = find_coeffs([(0, 0), (sw, 0), (sw, sh), (0, sh)], q)
        layer = stamp.transform(canvas.size, Image.PERSPECTIVE, tuple(coeffs), Image.BICUBIC)
        if blur > 0.05:
            layer = layer.filter(ImageFilter.GaussianBlur(blur))
        canvas.paste(layer, (0, 0), layer)
        return

    x, y, bw, bh = item["box"]
    size = fit_size(text, bw, bh)
    stamp = make_stamp(text, size, color, stroke, stroke_w, bold, shadow, angle, opacity, blur)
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
