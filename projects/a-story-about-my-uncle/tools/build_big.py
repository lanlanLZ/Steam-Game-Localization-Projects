"""Rebuild the subtitle font with big (24px) glyphs on appended 512x1024 pages.

Strategy that the engine accepts (verified): never move an existing object.
Everything new is appended after the last object and only the export entries of
the replaced objects are repointed.  Two spare texture exports are reused as the
new atlas pages; they keep their class (Texture2D) and name.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '02_工具与依赖', 'lzokay_pkg'))

import lzokay
import ue3pkg2 as U
from build_font import GAME, FONT_PATH, ShelfPacker, build_charset, FONT_EXPORT, OUT_DIR
from dxt5 import dxt5_encode
from ttf_raster import Rasterizer

PAGE1_EXPORT = 208          # spare UI_Fonts page (native 512x1024 DXT5)
PAGE2_EXPORT = 263          # spare UI_Fonts page (native 512x1024 DXT5)
PAGE_W, PAGE_H = 512, 1024
TAG = 0x9E2A83C1
BLOCK = 0x20000
SS = 4


def make_page_blob(template, tmpl_ser_off, sx, sy, alpha, ser_off):
    """template blob keeps its own header length (305 or 360 bytes).

    The header carries two absolute self references (bulk descriptor and the
    pixel data start); their byte offsets differ per header layout, so they are
    located by value instead of hard coded.
    """
    hdr_len = len(template) - sx * sy - 56
    hdr = bytearray(template[:hdr_len])
    trailer = bytearray(template[-56:])
    struct.pack_into('<i', hdr, 28, sx)
    struct.pack_into('<i', hdr, 56, sy)
    struct.pack_into('<i', hdr, 84, sx)
    struct.pack_into('<i', hdr, 112, sy)
    for j in range(0, hdr_len - 4):
        v = struct.unpack_from('<i', hdr, j)[0]
        if tmpl_ser_off <= v <= tmpl_ser_off + 600:
            struct.pack_into('<i', hdr, j, ser_off + (v - tmpl_ser_off))
    struct.pack_into('<i', trailer, 0, sx)
    struct.pack_into('<i', trailer, 4, sy)
    return bytes(hdr) + dxt5_encode(alpha, sx, sy) + bytes(trailer)


def main():
    px = int(os.environ.get('GLYPH_PX', '24'))
    p = U.Pkg(GAME)
    raster = Rasterizer(FONT_PATH)
    charset = build_charset()
    print('charset', len(charset), 'px', px)

    pages = [bytearray(PAGE_W * PAGE_H), bytearray(PAGE_W * PAGE_H)]
    packers = [ShelfPacker([dict(w=PAGE_W, h=PAGE_H, index=0)]),
               ShelfPacker([dict(w=PAGE_W, h=PAGE_H, index=1)])]
    records = []
    for i, ch in enumerate(charset):
        if 0xE000 <= ord(ch) <= 0xF8FF:
            records.append((ord(ch), 0, 0, 2, 2, 0, 0))
            continue
        if ch == ' ':
            h = max(6, px - 3)
            g = dict(w=3, h=h, alpha=bytes(3 * h), ink_top=0)
        else:
            g = raster.render(ch, px, ss=SS)
        if g is None:
            print('  !! no glyph', ch)
            continue
        pk = packers[0] if 0 else None
        placed = None
        for ti, pk in enumerate(packers):
            page, x, y = pk.place(g['w'], g['h'])
            if page is not None:
                placed = (ti, page, x, y)
                break
        if placed is None:
            print('  !! no space', ch)
            continue
        ti, page, x, y = placed
        for yy in range(g['h']):
            off = (y + yy) * PAGE_W + x
            pages[ti][off:off + g['w']] = g['alpha'][yy * g['w']:(yy + 1) * g['w']]
        records.append((ord(ch), x, y, g['w'], g['h'], ti, g['ink_top']))
    per_group = len(records)
    used = sorted(set(r[5] for r in records))
    print('glyphs', per_group, 'textures used', used)

    # ---- font blob
    fe = p.exports[FONT_EXPORT]
    base_blob = p.logical[p.lo(fe['ser_off']): p.lo(fe['ser_off']) + fe['ser_size']]
    o = 4
    tags = []
    while True:
        name = p.names[struct.unpack_from('<i', base_blob, o)[0]]
        if name == 'None':
            none_tag = base_blob[o:o + 8]
            break
        size = struct.unpack_from('<i', base_blob, o + 16)[0]
        tags.append(dict(name=name, header=base_blob[o:o + 24],
                         payload=base_blob[o + 24:o + 24 + size]))
        o += 24 + size

    GROUPS = 3
    chars = bytearray(struct.pack('<i', per_group * GROUPS))
    for _ in range(GROUPS):
        for (cp, x, y, w, h, ti, vo) in records:
            chars += struct.pack('<iiiiB', x, y, w, h, ti) + struct.pack('<i', vo)
    tex = bytearray(struct.pack('<i', 2))
    tex += struct.pack('<i', PAGE1_EXPORT + 1)
    tex += struct.pack('<i', PAGE2_EXPORT + 1)

    out = bytearray(base_blob[:4])
    for t in tags:
        if t['name'] == 'Characters':
            h = bytearray(t['header'])
            struct.pack_into('<i', h, 16, len(chars))
            out += bytes(h) + bytes(chars)
        elif t['name'] == 'Textures':
            h = bytearray(t['header'])
            struct.pack_into('<i', h, 16, len(tex))
            out += bytes(h) + bytes(tex)
        else:
            out += t['header'] + t['payload']
    out += none_tag
    remap = bytearray(struct.pack('<i', per_group))
    for i, r in enumerate(records):
        remap += struct.pack('<HH', r[0], i)
    out += remap
    print('font blob', len(out), 'records', per_group * GROUPS)

    # ---- layout: append pages then font
    full = bytearray(p.data[:p.base]) + bytearray(p.logical)
    e1 = p.exports[PAGE1_EXPORT]
    tpl = p.logical[p.lo(e1['ser_off']): p.lo(e1['ser_off']) + e1['ser_size']]
    pos1 = len(full)
    blob1 = make_page_blob(tpl, e1['ser_off'], PAGE_W, PAGE_H, bytes(pages[0]), pos1)
    full += blob1
    e2 = p.exports[PAGE2_EXPORT]
    tpl2 = p.logical[p.lo(e2['ser_off']): p.lo(e2['ser_off']) + e2['ser_size']]
    pos2 = len(full)
    blob2 = make_page_blob(tpl2, e2['ser_off'], PAGE_W, PAGE_H, bytes(pages[1]), pos2)
    full += blob2
    posf = len(full)
    full += out

    def repoint(idx, off, size):
        e = p.exports[idx]
        at = e['table_off'] + p.base
        struct.pack_into('<i', full, at + 32, size)
        struct.pack_into('<i', full, at + 36, off)

    repoint(PAGE1_EXPORT, pos1, len(blob1))
    repoint(PAGE2_EXPORT, pos2, len(blob2))
    repoint(FONT_EXPORT, posf, len(out))
    data_end = len(full)
    print('pages at %d / %d, font at %d, end %d' % (pos1, pos2, posf, data_end))

    # ---- chunk rebuild
    raw_end = p.chunks[0][2]
    prefix = bytearray(p.data[:raw_end])
    starts = [c[0] for c in p.chunks]
    bounds = starts[1:] + [data_end]
    body = bytearray()
    cursor = raw_end
    new_chunks = []
    for k, uo in enumerate(starts):
        us = bounds[k] - uo
        data = bytes(full[uo:uo + us])
        blocks = [data[i:i + BLOCK] for i in range(0, len(data), BLOCK)]
        comp = [lzokay.compress(b) for b in blocks]
        hdr = struct.pack('<IIII', TAG, BLOCK, 0, us)
        for c, b in zip(comp, blocks):
            hdr += struct.pack('<II', len(c), len(b))
        co = cursor
        cs = len(hdr) + sum(len(c) for c in comp)
        new_chunks.append((uo, us, co, cs))
        body += hdr
        for c in comp:
            body += c
        cursor = co + cs

    i = p.data.find(struct.pack('<iiii', *p.chunks[0]), 0, 4096)
    for k, (uo, us, co, cs) in enumerate(new_chunks):
        struct.pack_into('<iiii', prefix, i + 16 * k, uo, us, co, cs)
    out_bytes = bytes(prefix) + bytes(body)
    dst = os.path.join(OUT_DIR, 'Startup_LOC_INT_big.upk')
    with open(dst, 'wb') as f:
        f.write(out_bytes)
    print('wrote', dst, len(out_bytes))

    chk = U.Pkg(dst)
    e = chk.exports[FONT_EXPORT]
    print('verify size %d ser_off %d ser_size %d logical %d'
          % (chk.size, e['ser_off'], e['ser_size'], len(chk.logical)))
    print('page1', chk.exports[PAGE1_EXPORT]['ser_off'], chk.exports[PAGE1_EXPORT]['ser_size'])
    print('page2', chk.exports[PAGE2_EXPORT]['ser_off'], chk.exports[PAGE2_EXPORT]['ser_size'])


if __name__ == '__main__':
    main()
