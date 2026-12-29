# Prompt template — keep every character out of the image model

## 1. Scene prompt

    <describe the scene>. All signs, signboards, banners, menus and labels are
    BLANK — no text, no letters, no logos with writing, no watermark.
    Leave clean flat areas where signs sit so text can be typeset later.

For a night market / street scene add:

    Every shop front has a plain blank signboard above the stall; no writing
    on awnings, no writing on food, no writing on packaging.

## 2. After the base image, let the model list the text boxes

```json
[
  {"text": "老街锅贴", "box": [70, 40, 560, 130], "color": "#FFE9A8", "bold": 1},
  {"text": "牛肉米粉", "box": [700, 260, 380, 140], "color": "#3A2A1E"},
  {"text": "烧烤大排档", "box": [1420, 40, 420, 130], "color": "#FFFFFF"}
]
```

Include EVERY sign — foreground, mid-ground and far background.

## 3. Typeset

    python3 scripts/text_overlay.py base.png items.json out.png

## 4. Self-check

Zoom to 100% on every sign in the output. If any character was painted by the
image model instead of the atlas, wipe that area and typeset it again.
