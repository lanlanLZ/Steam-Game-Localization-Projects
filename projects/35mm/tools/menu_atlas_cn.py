import struct, json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import dxt5_decode as D
import patch_assets as P

SRC = r"__STEAM_DIR__/steamapps/common/35MM/35MM_Data/sharedassets1.assets"
OUT_DIR = r"__WORKSPACE__/patch_out_fs160/35MM_Data"
TEX_NAME = "Text_eng_menu"
FONT = r"__LOCAL_PATH__"
RECTS = json.load(open(r"__PROJECT_ROOT__/03_素材与数据/ui_final/menu_rects.json"))

ZH = {
    0: "新遊戲", 1: "滑鼠靈敏度", 2: "資訊", 3: "繼續", 4: "語言", 5: "反轉滑鼠",
    6: "設置", 7: "俄文", 8: "頭部晃動", 9: "刪除資料", 10: "英文", 11: "像差",
    12: "退出", 13: "幀率限制", 14: "HDR", 15: "標記", 16: "動態模糊", 17: "死亡模糊",
    18: "重新加載", 19: "解析度", 20: "字幕", 21: "DLC", 22: "抗鋸齒", 23: "亮度",
    24: "SSAO", 25: "確定", 26: "品質", 27: "否", 28: "高",
    29: "刪除資料將導致進度丟失：", 30: "中", 31: "取消", 32: "聲音",
    38: "開", 39: "關", 40: "好",
}


def render_text(draw, rect, text, rng):
    x0, y0, x1, y1 = rect
    w, h = x1 - x0 + 1, y1 - y0 + 1
    n = len(text)
    size = int(min(h * 0.92, w / max(n, 1) * 1.05))
    size = max(size, 10)
    while size > 8:
        font = ImageFont.truetype(FONT, size)
        bb = draw.textbbox((0, 0), text, font=font, stroke_width=max(1, size // 16))
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        if tw <= w - 2 and th <= h * 1.6:
            break
        size -= 1
    font = ImageFont.truetype(FONT, size)
    sw = max(1, size // 16)
    bb = draw.textbbox((0, 0), text, font=font, stroke_width=sw)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = x0 + (w - tw) // 2 - bb[0]
    ty = y0 + (h - th) // 2 - bb[1]
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.text((tx - x0, ty - y0), text, font=font, fill=255, stroke_width=sw, stroke_fill=255)
    arr = np.array(mask).astype(np.float32)
    # subtle grunge: multiplicative noise keeps antialiased CJK edges intact
    noise = rng.random(arr.shape).astype(np.float32)
    arr = arr * (0.82 + 0.30 * noise)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return arr


def main():
    raw = bytearray(open(SRC, "rb").read())
    info = P.parse_sf(bytes(raw)); do = info["data_off"]
    target = None
    for o in info["objs"]:
        if o["class_id"] != 28:
            continue
        s = do + o["byte_start"]; b = bytes(raw[s:s + o["byte_size"]])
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
    rng = np.random.default_rng(20261111)
    for i, rect in enumerate(RECTS):
        if i not in ZH:
            continue
        x0, y0, x1, y1 = rect
        draw.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(0, 0, 0))
        arr = render_text(draw, rect, ZH[i], rng)
        glyph = Image.fromarray(arr, "L")
        black = Image.new("RGB", glyph.size, (0, 0, 0))
        img.paste(black, (x0, y0), glyph)
        img.paste(Image.merge("RGB", [glyph, glyph, glyph]), (x0, y0), glyph)
    img.save(r"__PROJECT_ROOT__/03_素材与数据/ui_final/Text_eng_menu_cn_preview.png")
    # re-encode (flip back to storage order)
    storage = img.transpose(Image.FLIP_TOP_BOTTOM)
    enc = D.encode_dxt1(storage)
    print("encoded", len(enc), "expected", dsize)
    assert len(enc) == dsize, (len(enc), dsize)
    raw[s + data_off_in_obj: s + data_off_in_obj + dsize] = enc
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "sharedassets1.assets")
    open(out, "wb").write(bytes(raw))
    print("wrote", out, len(raw))


if __name__ == "__main__":
    main()
