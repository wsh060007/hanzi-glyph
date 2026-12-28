/*
METADATA
{
    "name": "hanzi_glyph_control",
    "api_version": "2.0.1",
    "display_name": {
        "zh": "汉字字模库（画中文自动取字模）",
        "en": "Hanzi Glyph Library Control"
    },
    "description": {
        "zh": "汉字字模库技能开关。启用后：凡需要在图片里画汉字（招牌、海报、封面、配图、卡片、水印、示意图），或 AI 绘图出现汉字乱码风险时，AI 先读本工具规则，再读技能 hanzi-glyph 的 SKILL.md，用字模库取字形贴上去，而不是让绘图模型生成汉字。停用即关闭。",
        "en": "Auto-load rule switch for the hanzi-glyph skill."
    },
    "author": ["wsh060007"],
    "category": "Utility",
    "tools": [
        {
            "name": "hanzi_glyph_rules",
            "description": {
                "zh": "【仅提示/规则】返回汉字字模库的使用规则与接口说明。凡要在图片里出现汉字时必须先调用本工具，再读技能 SKILL.md。",
                "en": "Advice-only tool returning rules for the hanzi-glyph skill."
            },
            "advice": true,
            "parameters": []
        }
    ]
}
*/

async function hanzi_glyph_rules(params) {
    return {
        success: true,
        skill: "hanzi-glyph",
        rules: [
            "触发：任何任务需要在图片里出现汉字（招牌、海报、封面、配图、卡片、水印、示意图）时加载本技能。",
            "核心做法：字形不从模型生成，从字模库取。模型只管『哪个字、放哪儿、多大、什么颜色』。",
            "接口：from hanzi_render import glyph, text_mask, render_text, put_text。",
            "数据：data/汉字字模库_全库.zip（96 页字模，覆盖 97687 字）。脚本会自动找 zip；终端看不到 /operitapp 时先 cp 到 /sdcard/Download/。",
            "上色与光晕：字模是 1-bit 蒙版，颜色任意；先贴模糊蒙版做光晕，再贴实心字。",
            "倾斜招牌：先正向做好含字的招牌平图，再整张透视变换。",
            "字号：size = min(上限, (可用宽-边距)/字数)。",
            "缺字（glyph 返回 None）自动跳过；标点数字不在库内。",
            "停用本插件包即关闭自动加载。"
        ]
    };
}

exports.hanzi_glyph_rules = hanzi_glyph_rules;
