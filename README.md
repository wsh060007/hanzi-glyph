# 汉字字模库（活字印刷式）

把 97687 个汉字做成可复用的字形字模，让 AI 在图片里「排字」而不是「画字」，彻底避开 AI 画中文乱码的问题。

## 目录

```
SKILL.md                     技能说明（Operit skill）
scripts/hanzi_render.py      读取器（PIL）
data/汉字字模库_全库.zip       96 页字模 + 索引 + 码表 + 生成器
plugin/hanzi_glyph_control.js Operit 控制插件（自动加载规则）
```

## 是什么

- 每个汉字一块 128×128 的 1-bit 字模，放进 96 张 4096×4096 的图集里
- 字模码 `H` + 6 位序号，可按 `page = id // 1024` 等公式直接定位
- 覆盖 Unicode 全部 CJK 区块：基本区 + 扩展 A~I，共 97687 字

## 怎么用

```python
import sys
sys.path.insert(0, "scripts")
from hanzi_render import glyph, text_mask, render_text, put_text

put_text(img, "老张烧烤", 400, 120, 56, (255, 244, 210), glow=(226, 78, 50))
```

## 生成器

`data/汉字字模库_全库.zip` 里的 `build_hanziku_full.py` 可换字体、字号重新生成（约 3 分钟）。
