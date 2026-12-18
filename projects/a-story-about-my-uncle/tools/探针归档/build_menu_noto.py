# -*- coding: utf-8 -*-
"""Replace the menu movie's 'Arial' font (id 42) with the *real* Noto Sans CJK
tag taken from fonts_jpn.gfx, renumbered to 42.

usage: python build_menu_noto.py <out.asamu>
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ue3pkg2
import append_export
import gfx_insert as G

MAP = r'__PROJECT_ROOT__\_backup_poc\ASAMUFrontEndMap.asamu'
EXPORT = 4521
JPN = os.path.join(HERE, 'work', 'fonts_jpn.gfx')
WANT = 'Noto Sans'
TARGET_ID = 42


def tag_at(movie, start, name, want_len=None):
    for off, code, ln, hdr in G.walk(movie, start):
        if code != 75:
            continue
        b = off + hdr
        nid = int.from_bytes(movie[b:b + 2], 'little')
        nl = movie[b + 4]
        nm = movie[b + 5:b + 5 + nl - 1].decode('latin-1')
        if nm == name:
            return off, hdr + ln, nid
    raise SystemExit('font %r not found' % name)


def main(out):
    jpn = open(JPN, 'rb').read()
    jstart = None
    for s in range(8, 60):
        t = G.walk(jpn, s)
        if t and t[-1][1] == 0 and t[-1][0] + 2 == len(jpn):
            jstart = s
            break
    assert jstart, 'no chain in fonts_jpn'
    jo, jtotal, jid = tag_at(jpn, jstart, WANT)
    tag = bytearray(jpn[jo:jo + jtotal])
    # fontID lives right after the tag header
    hdr = 6 if (tag[0] | (tag[1] << 8)) & 0x3F == 0x3F else 2
    struct.pack_into('<H', tag, hdr, TARGET_ID)
    print('noto tag: id %d -> %d, %d bytes' % (jid, TARGET_ID, len(tag)))

    p = ue3pkg2.Pkg(MAP)
    e = p.exports[EXPORT]
    blob = p.logical[p.lo(e['ser_off']): p.lo(e['ser_off']) + e['ser_size']]
    gi = blob.find(b'GFX')
    flen = int.from_bytes(blob[gi + 4:gi + 8], 'little')
    movie = blob[gi:gi + flen]
    start = None
    for s in range(8, 60):
        t = G.walk(movie, s)
        if t and t[-1][1] == 0 and t[-1][0] + 2 == len(movie):
            start = s
            break
    assert start, 'no chain in mainmenu'
    mo, mtotal, mid = tag_at(movie, start, 'Arial')
    print('mainmenu Arial id=%d at %d len=%d (start %d)' % (mid, mo, mtotal, start))
    new_movie = bytearray(movie[:mo]) + tag + bytearray(movie[mo + mtotal:])
    struct.pack_into('<I', new_movie, 4, len(new_movie))
    print('movie %d -> %d' % (len(movie), len(new_movie)))

    ln_off = gi - 4
    size_off = ln_off - 8
    new_blob = bytearray(blob[:gi]) + new_movie + blob[gi + len(movie):]
    new_blob[size_off:size_off + 4] = (4 + len(new_movie)).to_bytes(4, 'little')
    new_blob[ln_off:ln_off + 4] = len(new_movie).to_bytes(4, 'little')
    append_export.build(MAP, bytes(new_blob), EXPORT, out)
    q = ue3pkg2.Pkg(out)
    print('export %d: %d -> %d' % (EXPORT, e['ser_size'], q.exports[EXPORT]['ser_size']))


if __name__ == '__main__':
    main(sys.argv[1])
