import struct, sys
from PIL import Image

def decode_dxt5(data, w, h):
    im = Image.new("RGBA", (w, h))
    px = im.load()
    bw, bh = (w+3)//4, (h+3)//4
    off = 0
    for by in range(bh):
        for bx in range(bw):
            block = data[off:off+16]; off += 16
            a0, a1 = block[0], block[1]
            abits = int.from_bytes(block[2:8], "little")
            alphas = [a0, a1]
            if a0 > a1:
                for i in range(6):
                    alphas.append(((7-i)*a0 + (i+1)*a1)//7)
            else:
                for i in range(4):
                    alphas.append(((5-i)*a0 + (i+1)*a1)//5)
                alphas += [0, 255]
            c0, c1 = struct.unpack_from("<HH", block, 8)
            def rgb565(c):
                r = ((c >> 11) & 0x1F); g = ((c >> 5) & 0x3F); b = c & 0x1F
                return (r*255//31, g*255//63, b*255//31)
            col0, col1 = rgb565(c0), rgb565(c1)
            cols = [col0, col1]
            if c0 > c1:
                cols.append(tuple((2*col0[i]+col1[i])//3 for i in range(3)))
                cols.append(tuple((col0[i]+2*col1[i])//3 for i in range(3)))
            else:
                cols.append(tuple((col0[i]+col1[i])//2 for i in range(3)))
                cols.append((0,0,0))
            cbits = int.from_bytes(block[12:16], "little")
            for py in range(4):
                for pxx in range(4):
                    ai = (abits >> (3*(py*4+pxx))) & 7
                    ci = (cbits >> (2*(py*4+pxx))) & 3
                    x = bx*4+pxx; y = by*4+py
                    if x < w and y < h:
                        r,g,b = cols[ci]
                        px[x,y] = (r,g,b,alphas[ai])
    return im

if __name__ == "__main__":
    sys.path.insert(0, r"__PROJECT_ROOT__/04_工具")
    from patch_assets import parse_sf
    DATA = r"__STEAM_DIR__/steamapps/common/35MM/35MM_Data/"
    raw = open(DATA+"sharedassets1.assets","rb").read()
    info = parse_sf(raw); data_off = info["data_off"]
    by = {o["path_id"]: o for o in info["objs"]}
    import os
    os.makedirs(r"__PROJECT_ROOT__/03_素材与数据/ui_final", exist_ok=True)
    for pid in [349,372,377,411,419,421,454,459,461,532,547,561,570,588,593,724, 679,659,564,487,497,502,612,642,657,665]:
        o = by[pid]; s = data_off + o["byte_start"]; b = raw[s:s+o["byte_size"]]
        ln = struct.unpack_from("<i", b, 0)[0]; name = b[4:4+ln].decode()
        p = 4+ln
        p = (p + 3) & ~3
        w,h,dsize,fmt = struct.unpack_from("<iiii", b, p)
        data = b[-dsize:]
        if fmt != 12:
            print(name, "fmt", fmt, "skip"); continue
        im = decode_dxt5(data, w, h)
        im.resize((w*4, h*4), Image.NEAREST).save(r"__PROJECT_ROOT__/03_素材与数据/ui_final/%s.png" % name)
        print(name, w, h, fmt, "saved")


def decode_dxt1(data, w, h):
    """BC1/DXT1 decode. Returns RGBA; transparent when c0 <= c1 (1-bit alpha mode)."""
    im = Image.new("RGBA", (w, h))
    px = im.load()
    bw, bh = (w+3)//4, (h+3)//4
    off = 0
    for by in range(bh):
        for bx in range(bw):
            c0, c1 = struct.unpack_from("<HH", data, off)
            bits = int.from_bytes(data[off+4:off+8], "little")
            off += 8
            def rgb565(c):
                r = ((c >> 11) & 0x1F); g = ((c >> 5) & 0x3F); b = c & 0x1F
                return (r*255//31, g*255//63, b*255//31)
            col0, col1 = rgb565(c0), rgb565(c1)
            cols = [col0, col1]
            if c0 > c1:
                cols.append(tuple((2*col0[i]+col1[i])//3 for i in range(3)))
                cols.append(tuple((col0[i]+2*col1[i])//3 for i in range(3)))
                alpha = [255,255,255,255]
            else:
                cols.append(tuple((col0[i]+col1[i])//2 for i in range(3)))
                cols.append((0,0,0))
                alpha = [255,255,255,0]
            for py in range(4):
                for pxx in range(4):
                    ci = (bits >> (2*(py*4+pxx))) & 3
                    x = bx*4+pxx; y = by*4+py
                    if x < w and y < h:
                        r,g,b = cols[ci]
                        px[x,y] = (r,g,b,alpha[ci])
    return im


def encode_dxt1(im):
    """Very simple BC1 encoder (per 4x4 block: pick min/max endpoint by luma, map indices).
    Returns bytes; alpha lost (1-bit alpha not implemented -- caller must handle)."""
    w, h = im.size
    bw, bh = (w+3)//4, (h+3)//4
    buf = bytearray()
    px = im.load()
    for by in range(bh):
        for bx in range(bw):
            pixels = []
            for py in range(4):
                for pxx in range(4):
                    x = bx*4+pxx; y = by*4+py
                    if x < w and y < h:
                        pixels.append(px[x,y])
                    else:
                        pixels.append((0,0,0,0))
            lum = [0.299*p[0]+0.587*p[1]+0.114*p[2] for p in pixels]
            hi = max(range(16), key=lambda i: lum[i])
            lo = min(range(16), key=lambda i: lum[i])
            c_hi = pixels[hi]; c_lo = pixels[lo]
            def q5(v): return (v*31+127)//255
            def q6(v): return (v*63+127)//255
            c0 = (q5(c_hi[0])<<11) | (q6(c_hi[1])<<5) | q5(c_hi[2])
            c1 = (q5(c_lo[0])<<11) | (q6(c_lo[1])<<5) | q5(c_lo[2])
            if c0 < c1: c0, c1 = c1, c0
            if c0 == c1: c1 = c0-1 if c0>0 else 0
            def expand(c):
                r = ((c >> 11) & 0x1F); g = ((c >> 5) & 0x3F); b = c & 0x1F
                return (r*255//31, g*255//63, b*255//31)
            col0, col1 = expand(c0), expand(c1)
            c2 = tuple((2*col0[i]+col1[i])//3 for i in range(3))
            c3 = tuple((col0[i]+2*col1[i])//3 for i in range(3))
            cols = [col0, col1, c2, c3]
            bits = 0
            for i,p in enumerate(pixels):
                if len(p) > 3 and p[3] < 128:
                    ci = 3
                else:
                    best=0; bd=1e9
                    for k in range(3):
                        d = sum((p[j]-cols[k][j])**2 for j in range(3))
                        if d<bd: bd=d; best=k
                    ci = best
                bits |= ci << (2*i)
            buf += struct.pack("<HHI", c0, c1, bits)
    return bytes(buf)
