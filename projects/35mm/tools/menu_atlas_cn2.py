"""Render Chinese labels into the Text_eng_menu atlas using the NS version's CJK font (Arial Unicode MS)."""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dxt5_decode as D
import patch_assets as P

SRC = r"__PROJECT_ROOT__/01_原版备份/35MM_Data/sharedassets1.assets"
OUT_DIR = r"__PROJECT_ROOT__/02_构建产物/35MM_Data"
TEX_NAME = "Text_eng_menu"
FONT = r"__PROJECT_ROOT__/03_素材与数据/ns_fonts/sharedassets3_43b965c.ttf"
RECTS = json.load(open(r"__PROJECT_ROOT__/03_素材与数据/ui_final/menu_rects.json"))
SS = 3  # supersampling factor

ZH = {
    # ---- 官方繁中菜单文本（NS 版 resources.assets _Lang 块逐字对齐）----
    0: "新遊戲", 3: "繼續", 6: "設置", 2: "指示", 25: "好",
    4: "語言", 20: "字幕", 23: "亮度", 11: "像差",
    32: "聲音", 18: "重新加載", 8: "頭", 40: "好",
    # ---- 官方文本里没有、PC 独有项（自制，保持同一用词风格）----
    1: "相機感應", 5: "倒置攝像頭", 7: "俄文", 9: "刪除資料", 10: "英文",
    12: "退出", 13: "幀率限制", 15: "標記", 16: "動態模糊", 17: "死亡模糊",
    19: "解析度", 22: "抗鋸齒", 26: "品質", 27: "否", 28: "高", 29: "刪除資料將導致進度丟失：",
    30: "中", 31: "取消", 38: "開", 39: "關",
}


def render_row(text, font, sw, gap):
    imgs = []
    for ch in text:
        bb = font.getbbox(ch, stroke_width=sw)
        w = bb[2] - bb[0]
        h = bb[3] - bb[1]
        img = Image.new("L", (max(1, w + 8), max(1, h + 8)), 0)
        ImageDraw.Draw(img).text((4 - bb[0], 4 - bb[1]), ch, font=font, fill=255,
                                 stroke_width=sw, stroke_fill=255)
        imgs.append(img)
    tw = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    th = max(i.height for i in imgs)
    row = Image.new("L", (max(1, tw), max(1, th)), 0)
    x = 0
    for im in imgs:
        row.paste(im, (x, th - im.height))
        x += im.width + gap
    return row


def text_mask(rect, text):
    x0, y0, x1, y1 = rect
    w, h = x1 - x0 + 1, y1 - y0 + 1
    best = None
    size = int(h * 1.25) * SS
    while size > 6 * SS:
        font = ImageFont.truetype(FONT, size)
        sw = max(1, size // 46)
        gap = int(size * 0.10)
        row = render_row(text, font, sw, gap)
        if row.width / SS <= w - 2 and row.height / SS <= h - 2:
            best = row
            break
        size -= SS
    if best is None:
        font = ImageFont.truetype(FONT, 8 * SS)
        best = render_row(text, font, 1, 2)
    rw, rh = max(1, int(round(best.width / SS))), max(1, int(round(best.height / SS)))
    small = best.resize((rw, rh), Image.LANCZOS)
    canvas = Image.new("L", (w, h), 0)
    canvas.paste(small, ((w - rw) // 2, (h - rh) // 2))
    return canvas


def main():
    raw = bytearray(open(SRC, "rb").read())
    info = P.parse_sf(bytes(raw))
    do = info["data_off"]
    target = None
    for o in info["objs"]:
        if o["class_id"] != 28:
            continue
        s = do + o["byte_start"]
        b = bytes(raw[s:s + o["byte_size"]])
        ln = struct.unpack_from("<i", b, 0)[0]
        try:
            nm = b[4:4 + ln].decode()
        except Exception:
            continue
        if nm == TEX_NAME:
            p = (4 + ln + 3) & ~3
            w, h, dsize, fmt = struct.unpack_from("<iiii", b, p)
            target = (o, s, b, w, h, dsize, fmt)
            break
    assert target, "texture not found"
    o, s, b, w, h, dsize, fmt = target
    assert fmt == 10, fmt
    data_off_in_obj = len(b) - dsize
    img = D.decode_dxt1(b[-dsize:], w, h).transpose(Image.FLIP_TOP_BOTTOM).convert("RGB")
    draw = ImageDraw.Draw(img)
    for i, rect in enumerate(RECTS):
        if i not in ZH:
            continue
        x0, y0, x1, y1 = rect
        draw.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(0, 0, 0))
        if i == 30:
            ym = (y0 + y1) // 2
            for r, txt in (((x0, y0, x1, ym), "中"), ((x0, ym + 1, x1, y1), "低")):
                g = text_mask(r, txt)
                img.paste(Image.merge("RGB", [g, g, g]), (r[0], r[1]), g)
            continue
        glyph = text_mask(rect, ZH[i])
        img.paste(Image.merge("RGB", [glyph, glyph, glyph]), (x0, y0), glyph)
    img.save(r"__PROJECT_ROOT__/03_素材与数据/ui_final/Text_eng_menu_cn_preview.png")
    storage = img.transpose(Image.FLIP_TOP_BOTTOM)
    enc = D.encode_dxt1(storage)
    assert len(enc) == dsize, (len(enc), dsize)
    raw[s + data_off_in_obj:s + data_off_in_obj + dsize] = enc
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "sharedassets1.assets")
    open(out, "wb").write(bytes(raw))
    print("wrote", out, len(raw), "font", os.path.basename(FONT))


if __name__ == "__main__":
    main()
