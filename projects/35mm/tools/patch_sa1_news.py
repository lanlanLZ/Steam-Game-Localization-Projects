"""Redraw the two newspaper page textures (Mail_13_eng, Mail_14_eng) with the
official Traditional-Chinese article text, then poke them back into the built
sharedassets1.assets in-place (identical byte size => no object-table rebuild).

Pipeline position: patch_v5.py -> menu_atlas_cn2.py -> patch_sa1_font.py -> THIS.
"""
import struct, sys
sys.path.insert(0, r"__PROJECT_ROOT__/04_工具")

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import patch_assets as P
import dxt5_decode as D

BASE_DIR = r"__PROJECT_ROOT__/01_原版备份/35MM_Data"
OUT_DIR = r"__PROJECT_ROOT__/02_构建产物/35MM_Data"
PREVIEW = r"__PROJECT_ROOT__/03_素材与数据/ui_final"

CJK_FONT = r"__PROJECT_ROOT__/03_素材与数据/ns_fonts/sharedassets3_43b965c.ttf"  # NS bundled Arial Unicode MS
INK = (34, 31, 29)
PAPER_TONE = None

# ---------------------------------------------------------------- DXT5 encode
def _to565(r, g, b):
    return ((int(r) >> 3) << 11) | ((int(g) >> 2) << 5) | (int(b) >> 3)

def _from565(c):
    r = ((c >> 11) & 0x1F) << 3
    g = ((c >> 5) & 0x3F) << 2
    b = (c & 0x1F) << 3
    return (r | (r >> 5), g | (g >> 6), b | (b >> 5))

def _alpha_block(a):
    """BC3 alpha block for 16 uint8 values (keeps decoded alpha close to source)."""
    a = [int(v) for v in a]
    lo, hi = min(a), max(a)
    if lo == hi:
        return bytes([lo, lo]) + b"\x00" * 6
    if hi > lo:
        pal = [hi, lo] + [int(round(((7 - i) * hi + i * lo) / 7.0)) for i in range(1, 7)]
        a0, a1 = hi, lo
    else:
        pal = [lo, hi] + [int(round(((5 - i) * lo + i * hi) / 5.0)) for i in range(1, 5)] + [0, 255]
        a0, a1 = lo, hi
    bits = 0
    for k, v in enumerate(a):
        idx = min(range(8), key=lambda j: abs(v - pal[j]))
        bits |= (idx & 7) << (3 * k)
    return bytes([a0, a1]) + bits.to_bytes(6, "little")

def encode_dxt5(img):
    """BC3 encode of an RGBA PIL image (alpha preserved)."""
    img = img.convert("RGBA")
    w, h = img.size
    assert w % 4 == 0 and h % 4 == 0
    px = np.asarray(img).astype(np.int32)
    out = bytearray()
    for by in range(h // 4):
        for bx in range(w // 4):
            blk = px[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4, :3].reshape(-1, 3)
            ablk = px[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4, 3].reshape(-1)
            luma = blk @ np.array([0.299, 0.587, 0.114])
            i0, i1 = int(np.argmax(luma)), int(np.argmin(luma))
            c0 = _to565(*blk[i0]); c1 = _to565(*blk[i1])
            if c0 < c1:
                c0, c1 = c1, c0
            e0, e1 = np.array(_from565(c0), float), np.array(_from565(c1), float)
            pal = np.array([e0, e1, (2 * e0 + e1) / 3.0, (e0 + 2 * e1) / 3.0])
            idx = np.argmin(((blk[:, None, :] - pal[None, :, :]) ** 2).sum(axis=2), axis=1)
            bits = 0
            for k, v in enumerate(idx):
                bits |= (int(v) & 0x3) << (2 * k)
            out += _alpha_block(ablk)
            out += struct.pack("<HHI", c0, c1, bits)
    return bytes(out)

# ---------------------------------------------------------------- paper erase
def erase_text(base, box):
    """Replace a printed-text region with plausible blank paper (keeps alpha)."""
    region = base.crop(box).convert("RGB")
    sm = region.filter(ImageFilter.MedianFilter(size=15)).filter(ImageFilter.MedianFilter(size=9))
    low = np.asarray(sm.filter(ImageFilter.GaussianBlur(28))).astype(np.float32)
    arr = np.asarray(sm).astype(np.float32)
    x0, y0, x1, y1 = box
    top = np.asarray(base.crop((x0, max(0, y0 - 18), x1, max(1, y0 - 2))).convert("RGB")).reshape(-1, 3)
    bot = np.asarray(base.crop((x0, min(base.height - 1, y1 + 2), x1,
                                min(base.height, y1 + 18))).convert("RGB")).reshape(-1, 3)
    tone = np.concatenate([top, bot]).mean(axis=0).astype(np.float32)
    out = low * 0.78 + tone * 0.22 + (arr - low) * 0.10
    rng = np.random.default_rng(20261113)
    out = np.clip(out + rng.normal(0, 2.2, out.shape), 0, 255).astype(np.uint8)
    buf = np.asarray(base).copy()
    buf[y0:y1, x0:x1, :3] = out
    base.paste(Image.fromarray(buf, "RGBA"))

# ---------------------------------------------------------------- text render
def wrap_lines(draw, text, font, max_w):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            if draw.textlength(cur + ch, font=font) <= max_w:
                cur += ch
            else:
                # avoid punctuation at line start
                if ch in "，。！？；：、…」』》）":
                    cur += ch
                    lines.append(cur); cur = ""
                else:
                    lines.append(cur); cur = ch
        if cur:
            lines.append(cur)
    return lines

def draw_article(img, box, headline, body, fh, fb, lh, head_gap, max_w):
    d = ImageDraw.Draw(img)
    x, y = box
    d.text((x, y), headline, font=fh, fill=INK + (255,), stroke_width=1, stroke_fill=INK + (255,))
    y += head_gap
    for ln in wrap_lines(d, body, fb, max_w):
        d.text((x, y), ln, font=fb, fill=INK + (255,))
        y += lh
    return y

# ---------------------------------------------------------------- patch files
def patch_news():
    src = open(BASE_DIR + "/sharedassets1.assets", "rb").read()
    info = P.parse_sf(src)
    data_off = info["data_off"]
    by_pid = {o["path_id"]: o for o in info["objs"]}

    out = bytearray(open(OUT_DIR + "/sharedassets1.assets", "rb").read())
    fh = ImageFont.truetype(CJK_FONT, 40)
    fb = ImageFont.truetype(CJK_FONT, 26)

    jobs = {
        458: ("Mail_13_eng", [
            # (erase box)  (text origin)  headline, body, line-height, head gap, width
            ((376, 214, 966, 656), (394, 230), "混亂來了",
             "科學家不認識的病毒繼續在全球奪走生命。科學家們假設該病毒可能是埃博拉病毒的最新毒株。"
             "它們的症狀相似，然而，即將到來的流行病有可能造成更嚴重的後果。這種疾病是無法治癒的，"
             "而且傳播速度非常快。\n死亡率為 83%。在極少數情況下，患者會表現出免疫力，"
             "幾天后從體內清除有毒物質並消除病毒。", fh, fb, 31, 58, 552),
        ]),
        360: ("Mail_14_eng", [
            ((84, 216, 650, 728), (96, 230), "下一步是什麼???",
             "國家已宣布進入緊急狀態。根據官方機構最近的聲明，一種全新和從未開發的毒株的死亡率佔40%人口。"
             "在其他國家也觀察到類似的情況。自上週以來，我們沒有收到有關當局的新信息。"
             "人們說，高級官員的家人已疏散到遠離感染中心的地區。\n基於這種情況，政府對城市秩序的控制減弱了。"
             "故意破壞、搶劫和謀殺的罪案急劇增加。抗議和示威只會導致感染的進一步傳播。",
             fh, fb, 33, 60, 545),
            ((86, 736, 650, 902), (98, 748), "狼的世界",
             "由於病毒危機，零售商將價格提高了 200至400%。現在是狗吃狗的時勢。"
             "如果您很虛弱，但還活著，他們會殺了您，拿走您留下的東西來拯救自己。",
             fh, fb, 31, 56, 545),
        ]),
    }

    for pid, (name, specs) in jobs.items():
        o = by_pid[pid]
        start = data_off + o["byte_start"]
        size = o["byte_size"]
        n = struct.unpack_from("<i", out, start)[0]
        nm = out[start + 4:start + 4 + n].decode("utf-8")
        assert nm == name, (nm, name)
        w, h, dsize, fmt = struct.unpack_from("<iiii", out, start + 16)
        assert (w, h, dsize, fmt) == (1024, 1024, 1048576, 12), (w, h, dsize, fmt)
        data = bytes(out[start + size - dsize:start + size])
        img = D.decode_dxt5(data, w, h).transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA")
        for erase_box, origin, headline, body, f_head, f_body, lh, gap, mw in specs:
            erase_text(img, erase_box)
            end = draw_article(img, origin, headline, body, f_head, f_body, lh, gap, mw)
            print(f"  {name}: text ends at y={end}")
        img.save(f"{PREVIEW}/news_{name}_cn_preview.png")
        enc = encode_dxt5(img.transpose(Image.FLIP_TOP_BOTTOM))
        assert len(enc) == dsize, (len(enc), dsize)
        newdata = bytes(out[start:start + size - dsize]) + enc
        out[start:start + size] = newdata
        # verify by decoding back
        back = D.decode_dxt5(enc, w, h)
        print(f"  {name}: encoded {len(enc)} bytes, decoded back {back.size}")

    with open(OUT_DIR + "/sharedassets1.assets", "wb") as f:
        f.write(out)
    print("patched", OUT_DIR + "/sharedassets1.assets", len(out))

if __name__ == "__main__":
    patch_news()
