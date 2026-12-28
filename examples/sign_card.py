#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal example: build a small shop-sign card with hanzi-glyph.

Run from the skill root:  python examples/sign_card.py
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

from hanzi_render import put_text  # noqa: E402

W, H = 900, 520
img = Image.new("RGB", (W, H), (24, 18, 16))
d = ImageDraw.Draw(img)

# signboard
d.rounded_rectangle([70, 70, 830, 210], 16, fill=(126, 32, 26),
                    outline=(240, 196, 96), width=5)
put_text(img, "老张烧烤", 450, 140, 76, (255, 244, 210), glow=(226, 80, 52))

# a second line, smaller
put_text(img, "阿婆糖水", 450, 300, 52, (250, 226, 150))
put_text(img, "重庆小面", 450, 400, 52, (250, 226, 150))

out = os.path.join(HERE, "sign_card.png")
img.save(out)
print("saved", out, img.size)
