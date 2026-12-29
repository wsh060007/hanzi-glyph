#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汉字字模库 · 字形点名（纯查表，不需要 Pillow / 不需要打开字库 zip）

用法：
    python3 scripts/hanzi_lookup.py 老街锅贴
    python3 scripts/hanzi_lookup.py --json "烧烤大排档 ¥12/串！"

输出：
    {"ok": true, "count": 4, "missing": [],
     "slots": [{"ch": "老", "id": 7995, "code": "H007995"}, ...]}

也可以当模块用：
    from hanzi_lookup import lookup
    lookup("老街锅贴")["ok"]   # -> True
"""
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_INDEX = os.environ.get("HANZI_INDEX", os.path.join(_ROOT, "data", "glyph_index.json"))
_cache = None


def _load():
    global _cache
    if _cache is None:
        with open(_INDEX, "r", encoding="utf-8") as f:
            _cache = json.load(f)
    return _cache


def lookup(text):
    ids = _load()
    slots, missing = [], []
    for ch in text:
        if ch in ("\n", "\r", "\t"):
            continue
        v = ids.get(ch)
        if v is None:
            missing.append(ch)
        else:
            slots.append({"ch": ch, "id": v, "code": "H%06d" % v})
    return {"ok": not missing, "count": len(slots), "missing": missing, "slots": slots}


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    if not args:
        print(__doc__)
        return
    text = " ".join(args)
    res = lookup(text)
    if "--json" in sys.argv[1:]:
        print(json.dumps(res, ensure_ascii=False))
    else:
        print("命中 %d 字，缺字 %d %s" % (res["count"], len(res["missing"]), "".join(res["missing"])))
        print(" ".join("%s=%s" % (s["ch"], s["code"]) for s in res["slots"]))


if __name__ == "__main__":
    main()
