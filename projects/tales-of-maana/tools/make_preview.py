# -*- coding: utf-8 -*-
"""Render a preview PNG of the proper-noun color highlight (font rendering, not a game screenshot)."""
import re
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_REG = os.path.join(BASE, "patch", "game", "fonts", "NotoSansSC-Lucy-Regular.ttf")
FONT_BOLD = os.path.join(BASE, "patch", "game", "fonts", "NotoSansSC-Lucy-Bold.ttf")
OUT = os.path.join(BASE, "shots", "noun_highlight_preview.png")

GOLD = (246, 193, 119)
WHITE = (232, 232, 240)
GREY = (150, 150, 168)
BG = (18, 18, 26)
BOX = (27, 27, 38)
HDR = (34, 34, 48)

MARK_RE = re.compile(r"\{color=#F6C177\}|\{/color\}|\{[^{}]*\}")

SAMPLES = [
    "有艘船很快要开往{color=#F6C177}埃梅拉德{/color}。也许它可以绕个道……",
    "{color=#F6C177}布里斯科{/color}挑起一边眉毛，随即大笑起来。",
    "{color=#F6C177}布里斯科{/color}更仔细地打量我。他的目光掠过我的左眼——自从融合之后，那只眼睛就变成了{color=#F6C177}巴尔{/color}的颜色。他缓缓点了点头。",
    "我们一跨进{color=#F6C177}牢骚棍{/color}的门槛，一股令人窒息的热浪就扑面而来，里面混着酒精、烟和汗水的味道。",
    "{color=#F6C177}西奥安{/color}在上……{color=#F6C177}玛丽安{/color}。",
]


def segments(text, colorize):
    out = []
    gold = False
    pos = 0
    for m in MARK_RE.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], GOLD if (gold and colorize) else WHITE))
        tok = m.group(0)
        if tok == "{color=#F6C177}":
            gold = True
        elif tok == "{/color}":
            gold = False
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], GOLD if (gold and colorize) else WHITE))
    return out


def wrap(draw, segs, font, maxw):
    lines = []
    cur = []
    width = 0.0
    for txt, color in segs:
        buf = ""
        for ch in txt:
            w = draw.textlength(ch, font=font)
            if width + w > maxw and (buf or cur):
                if buf:
                    cur.append((buf, color))
                    buf = ""
                lines.append(cur)
                cur = []
                width = 0.0
            buf += ch
            width += w
        if buf:
            cur.append((buf, color))
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, font, x, y, lh):
    for line in lines:
        cx = x
        for txt, color in line:
            draw.text((cx, y), txt, font=font, fill=color)
            cx += draw.textlength(txt, font=font)
        y += lh
    return y


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    W = 1240
    pad = 48
    maxw = W - pad * 2 - 44
    LH = 44
    f28 = ImageFont.truetype(FONT_REG, 28)
    f22b = ImageFont.truetype(FONT_BOLD, 22)
    f22 = ImageFont.truetype(FONT_REG, 22)
    f18 = ImageFont.truetype(FONT_REG, 18)
    f36b = ImageFont.truetype(FONT_BOLD, 36)

    panels = [
        ("v1.1：专名与普通文字同色", False),
        ("v1.2：人名 / 地名 / 恶魔名等专名暖金色高亮", True),
    ]

    # measure pass
    tmp = Image.new("RGB", (10, 10))
    td = ImageDraw.Draw(tmp)
    measured = []
    for title, colorize in panels:
        sample_lines = [wrap(td, segments(s, colorize), f28, maxw) for s in SAMPLES]
        gaps = sum(len(ls) - 1 for ls in sample_lines) + 14 * len(sample_lines)
        boxh = 24 + sum(len(ls) for ls in sample_lines) * LH + 14 * len(sample_lines) + 12
        measured.append((title, colorize, sample_lines, boxh))

    top = 140
    total_h = top
    for _, _, _, boxh in measured:
        total_h += 56 + 16 + boxh + 36
    total_h += 60

    img = Image.new("RGB", (W, total_h), BG)
    d = ImageDraw.Draw(img)
    d.text((pad, 34), "专名高亮效果预览", font=f36b, fill=WHITE)
    d.text((pad, 88), "字体渲染示意（与本补丁实际使用的 Noto Sans SC 子集一致，非游戏截图）", font=f18, fill=GREY)

    y = top
    for (title, colorize, sample_lines, boxh) in measured:
        d.rounded_rectangle([pad, y, W - pad, y + 56], radius=12, fill=HDR)
        d.text((pad + 20, y + 15), title, font=f22b, fill=WHITE)
        y += 72
        d.rounded_rectangle([pad, y, W - pad, y + boxh], radius=14, fill=BOX)
        yy = y + 24
        for ls in sample_lines:
            yy = draw_lines(d, ls, f28, pad + 24, yy, LH) + 14
        y += boxh + 36

    d.text((pad, total_h - 46), "仅专有名词变色；其余正文、界面与菜单保持原色。共 313 条正文、354 处标记。", font=f18, fill=GREY)
    img.save(OUT)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
