# -*- coding: utf-8 -*-
"""Dump every SwfMovie export of a package and list the fonts inside it."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ue3pkg2

PKG = sys.argv[1] if len(sys.argv) > 1 else \
    r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC\ASAMUFrontEndFlash.upk'


def walk(d, start):
    o, tags = start, []
    n = len(d)
    while o + 2 <= n:
        u = d[o] | (d[o + 1] << 8)
        code, ln, hdr = u >> 6, u & 0x3F, 2
        if ln == 0x3F:
            if o + 6 > n:
                break
            ln = int.from_bytes(d[o + 2:o + 6], 'little')
            hdr = 6
        if o + hdr + ln > n:
            break
        tags.append((o, code, ln, hdr))
        o += hdr + ln
        if code == 0:
            break
    return tags


def fonts_in(d):
    out = []
    for start in range(8, 60):
        tags = walk(d, start)
        if not tags or tags[-1][1] != 0:
            continue
        for off, code, ln, hdr in tags:
            if code != 75:
                continue
            b = off + hdr
            try:
                nid = int.from_bytes(d[b:b + 2], 'little')
                nl = d[b + 4]
                name = d[b + 5:b + 5 + nl - 1].decode('latin-1')
            except IndexError:
                continue
            out.append((start, off, nid, name, ln))
        if out:
            return out
    return out


p = ue3pkg2.Pkg(PKG)
for i, e in enumerate(p.exports):
    cls = p.class_name(e)
    if cls != 'SwfMovie':
        continue
    blob = p.logical[p.lo(e['ser_off']): p.lo(e['ser_off']) + e['ser_size']]
    gi = blob.find(b'GFX')
    if gi < 0:
        continue
    flen = int.from_bytes(blob[gi + 4:gi + 8], 'little')
    movie = blob[gi:gi + flen]
    fs = fonts_in(movie)
    print('#%d %s ser=%d gfx=%d fonts=%s' % (i, p.export_name(e), e['ser_size'], flen,
          [(n, i2, l) for (_, _, i2, n, l) in fs]))
