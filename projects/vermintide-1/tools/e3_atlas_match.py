"""E3: does a font table in the *base* bundle actually match an atlas?

Round 4 concluded "no pairing reaches 100%, so the bundle font tables are not
the render source".  That test had two blind spots which this tool fixes:

1. `dds_table_match.dds_to_alpha()` only decoded *uncompressed* DDS whose pitch
   equals width*4, so every DXT5 atlas was silently skipped.
2. It only compared tables found by `font_parse_both.fonts_in()`, which keys on
   the `ver=2` record layout.  `menu` also contains a 32px / 512x512 / 189-glyph
   font in the `ver=1` layout, which matches the dimension of the texture the
   game actually uploads (512x512) -- and it was never in the matrix.

Scoring is the geometric containment test: for each ASCII glyph the ink blob
inside its rect must stay inside that rect.  Right pairing -> ~100%.
A shifted control (rects moved by 7,11 px) must collapse; if it does not, the
score is meaningless and gets reported as such.
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle                     # noqa: E402
from font_inventory2 import font_headers                # noqa: E402
from dxt_font_atlas import decode_dxt5                  # noqa: E402

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
OUT = r"__WORKSPACE__\_build\e3"


# ---------------------------------------------------------------- DDS decode
def dds_info(blob):
    if len(blob) < 128 or blob[:4] != b"DDS ":
        return None
    h = struct.unpack_from("<I", blob, 12)[0]
    w = struct.unpack_from("<I", blob, 16)[0]
    pitch = struct.unpack_from("<I", blob, 20)[0]
    mips = struct.unpack_from("<I", blob, 28)[0]
    pf_flags = struct.unpack_from("<I", blob, 80)[0]
    fourcc = blob[84:88]
    bits = struct.unpack_from("<I", blob, 88)[0]
    amask = struct.unpack_from("<I", blob, 96)[0]
    if not (16 <= w <= 4096 and 16 <= h <= 4096):
        return None
    return dict(w=w, h=h, pitch=pitch, mips=mips, fourcc=fourcc, bits=bits,
                amask=amask, pf_flags=pf_flags)


def decode_alpha(blob, info):
    """Return a uint8 (h, w) coverage map, or None if the format is unknown."""
    w, h, fourcc, bits = info["w"], info["h"], info["fourcc"], info["bits"]
    if fourcc in (b"DXT5", b"ATI2") or (fourcc == b"\0\0\0\0" and False):
        need = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 16
        if len(blob) < 128 + need:
            return None
        if fourcc == b"DXT5":
            return decode_dxt5(blob[128:128 + need], w, h)[:, :, 3]
    if fourcc == b"\0\0\0\0" and bits == 32:
        need = w * h * 4
        if len(blob) < 128 + need:
            return None
        px = np.frombuffer(blob[128:128 + need], dtype=np.uint8).reshape(h, w, 4)
        # BGRA or RGBA: alpha is the 4th byte either way when amask == 0xFF000000
        if info["amask"] == 0xFF000000:
            return px[:, :, 3]
        return px[:, :, :3].max(axis=2)
    return None


def dds_blobs(data):
    """Yield (offset, info) for every plausible DDS inside the decompressed data."""
    i = 0
    while True:
        j = data.find(b"DDS ", i)
        if j < 0:
            return
        i = j + 4
        info = dds_info(data[j:j + 200])
        if info:
            yield j, info


# ------------------------------------------------------------------ matching
def table_recs(data, f):
    recs = {}
    for k in range(f["count"]):
        o = f["table"] + k * 32
        cp = struct.unpack_from("<I", data, o)[0]
        recs[cp] = struct.unpack_from("<4f", data, o + 4)
    return recs


def contained(alpha, u, v, w, h, pad=2):
    H, W = alpha.shape
    sub = alpha[v:v + h, u:u + w]
    if sub.size == 0 or not (sub > 32).any():
        return None
    y0, x0 = max(0, v - pad), max(0, u - pad)
    y1, x1 = min(H, v + h + pad), min(W, u + w + pad)
    win = alpha[y0:y1, x0:x1] > 32
    ys, xs = np.nonzero(sub > 32)
    sy, sx = ys[0] + v - y0, xs[0] + u - x0
    seen = np.zeros_like(win, dtype=bool)
    stack = [(sy, sx)]
    seen[sy, sx] = True
    hh, ww = win.shape
    while stack:
        cy, cx = stack.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < hh and 0 <= nx < ww and win[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                stack.append((ny, nx))
    ys, xs = np.nonzero(seen)
    return (ys.min() + y0 >= v and ys.max() + y0 < v + h and
            xs.min() + x0 >= u and xs.max() + x0 < u + w)


def score(recs, alpha, scale=1.0, dx=0, dy=0):
    good = total = 0
    for cp, (u, v, w, h) in recs.items():
        if not (33 <= cp <= 126):
            continue
        u = int(u * scale) + dx
        v = int(v * scale) + dy
        w = int(w * scale)
        h = int(h * scale)
        if w <= 0 or h <= 0 or u < 0 or v < 0:
            continue
        if u + w > alpha.shape[1] or v + h > alpha.shape[0]:
            continue
        r = contained(alpha, u, v, w, h)
        if r is None:
            continue
        total += 1
        good += 1 if r else 0
    return good, total


def main(argv):
    bundles = argv[1:] or ["33c9b8d393acaf70", "ec181385e7000cf1", "eccb737d1b0361b7",
                            "f9818e292d7614a9", "9e13b2414b41b842", "ab6453ed0d177bce",
                            "627688d5f382d16a", "46f4455f4676790b"]
    os.makedirs(OUT, exist_ok=True)
    results = []
    for name in bundles:
        path = os.path.join(G, name)
        if not os.path.exists(path):
            continue
        data, _ = read_bundle(path)
        fonts = [f for f in font_headers(data) if f["count"] == 189 and f["atlas_w"] == 512]
        if not fonts:
            print("%-22s no 32px/512/189 font" % name)
            continue
        blobs = [(o, i) for o, i in dds_blobs(data) if i["w"] == 512 and i["h"] == 512]
        print("%-22s fonts=%d 512x512 dds=%d" % (name, len(fonts), len(blobs)))
        for f in fonts:
            recs = table_recs(data, f)
            for off, info in blobs:
                alpha = decode_alpha(data[off:off + 4 * 1024 * 1024], info)
                if alpha is None:
                    continue
                for scale in (1.0, 2.0, 0.5):
                    g, t = score(recs, alpha, scale)
                    if t < 20:
                        continue
                    cg, ct = score(recs, alpha, scale, dx=7, dy=11)
                    tag = "%s@0x%X/%s" % (name, off, info["fourcc"].decode("latin1").strip("\0") or "RAW")
                    results.append((g / t, tag, "%.0fpx" % f["size"], len(recs),
                                    g, t, cg / max(ct, 1), scale))
    results.sort(reverse=True)
    print("\n%-7s %-46s %-7s %-6s %-9s %-8s %s" %
          ("score", "atlas", "font", "glyphs", "as-is", "control", "scale"))
    for r in results[:20]:
        print("%6.1f%% %-46s %-7s %-6d %3d/%-4d  %5.1f%%   x%.1f"
              % (r[0] * 100, r[1], r[2], r[3], r[4], r[5], r[6] * 100, r[7]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
