---
name: hanzi-glyph
description: 汉字字模库（活字印刷式）——把 97687 个汉字做成可复用的字形字模，需要生成带中文文字的图片（招牌、海报、封面、配图、卡片、水印）时，用本技能取字模贴字，避免 AI 把汉字画成乱码。覆盖 Unicode 全部 CJK 区块（基本区 + 扩展 A~I）。
license: MIT
---

# 汉字字模库 · 活字印刷式

## 什么时候用

- 要在图片里画汉字（招牌、海报、封面、灯箱、示意图、水印、标语……）
- 只要涉及「图片里的中文必须是正确的字」，就走本技能，别让绘图模型自由发挥

**核心原则**：字形不从模型生成，从字模库取。模型只决定「哪个字、放哪儿、多大、什么颜色」。

## 仓库文件

| 路径 | 说明 |
|---|---|
| `SKILL.md` | 本文件 |
| `scripts/hanzi_render.py` | 读取器（PIL） |
| `data/汉字字模库_全库.zip` | 字模数据：96 页 PNG + 索引 + 码表 + 生成脚本（28.8 MB） |

## 数据在哪（脚本会自动找）

按顺序找，找到就用：
1. 环境变量 `HANZI_ZIP`
2. `<技能目录>/data/汉字字模库_全库.zip`
3. `/sdcard/Download/汉字字模库_全库.zip`

**注意**：安卓的 Python 终端看不到应用内部目录（`/operitapp/...`）。如果 zip 在技能目录里但终端读不到，
先用文件工具把它复制到 `/sdcard/Download/汉字字模库_全库.zip` 再跑脚本。

zip 内结构：`汉字字模库_全库/page_000.png … page_095.png`（每页 32×32＝1024 格，单字 128×128 1-bit）、
`hanziku_index.json`（字 → 序号）、`hanziku_码表.csv`（字、码位、字模码、页、列、行、区块）、
`build_hanziku_full.py`（生成器）。

## 覆盖面

Unicode 全部 CJK 汉字区块共 **97687 字**：基本区 20992、扩展 A 6592、扩展 B 42720、扩展 C 4160、
扩展 D 223、扩展 E 5774、扩展 F 7473、扩展 I 622、扩展 G 4939、扩展 H 4192。
字体：基本区/扩展 A 用思源黑体，其余用遍黑体 P1/P2（黑体印刷体）。
缺 25 个超生僻字（扩展D 1、E 2、F 15、I 2、G 5），字体本身没有字形。
标点、数字、拉丁字母不在库内（`glyph()` 返回 `None`，自动跳过）。

## 接口

```python
import sys
sys.path.insert(0, "<技能目录>/scripts")
from hanzi_render import glyph, text_mask, render_text, put_text

g  = glyph("活", 96)                  # 单字字模，96x96 灰度（字为255）
m  = text_mask("小吃街", 64, 2)        # 一行字蒙版
im = render_text("活字印刷", 96)        # 整段排图，自动换行
put_text(pil_img, "老张烧烤", cx, cy, 52, (255,244,210), glow=(255,176,56))
```

- `glyph(ch, size=128)`：单字字模，无此字返回 `None`
- `text_mask(text, size, spacing=2)`：一行字的蒙版，宽 = `len(text)*(size+spacing)`
- `render_text(text, size=96, gap=4, fg=0, bg=255, wrap=18)`：整段排成 L 图
- `put_text(img, text, cx, cy, size, color, spacing=2, glow=None, glow_r=8)`：居中贴到已有 RGB 图

### 上色 / 光晕

字模是 1-bit 蒙版，颜色随便给。要灯箱感就先贴模糊蒙版做光晕，再贴实心字（`put_text` 的 `glow` 参数已内置）。

### 透视 / 倾斜

先按正向把招牌和字做好，再整张做透视变换贴上（`Image.transform(Image.PERSPECTIVE, coeffs)`，或 numpy 解 8 参数单应矩阵采样）。不要直接把字斜着贴。

### 字号

`size = min(上限, (可用宽 - 边距) / 字数)`，避免超框。

## 字模码与地址

每个字有唯一序号 id（0…97686），字模码 `H` + 6 位（如 `H000123`）。

```
page = id // 1024
cell = id % 1024
col  = cell % 32
row  = cell // 32
像素框 = (col*128, row*128, col*128+128, row*128+128)
```

序号按区块顺序连续编排：基本区 → A → B → C → D → E → F → I → G → H。同字地址永久不变。

## 活字调用协议（与绘图模型协作）

模型不要写像素，只报 `{"slot":"H000123","box":[x,y,w,h]}`；渲染器按 slot 取字模 → 缩放到框 → 贴上；颜色由渲染器给。字形准确这件事完全脱离生成环节。

## 性能提示

- 每页 4096×4096，按需懒加载并缓存；一次取大批字别逐张缩放
- 遇到 `glyph()` 返回 `None` 优雅跳过，不要中断
- 找不到 zip 时：`FileNotFoundError` → 按上面「数据在哪」的顺序补到对应位置，或设 `HANZI_ZIP`

## 想扩展

zip 里的 `build_hanziku_full.py` 顶部有 `FONTS`（换字体：`SourceHanSerifCN-Regular.otf` 即宋体风格）与 `CELL`（128/64/256）。改完重跑约 3 分钟。
