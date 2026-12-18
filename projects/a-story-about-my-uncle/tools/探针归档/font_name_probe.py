# -*- coding: utf-8 -*-
"""Copy an existing DefineFont3 tag, renumber it and rename it, then insert it
into fonts_en.gfx.  Used to prove the [Fonts] name -> font resolution works for
a tag we added ourselves.

usage: python font_name_probe.py <src.gfx> <out.gfx> <new_name>
"""
import struct, sys

import gfx_header as H


def tag_start(d):
    # fonts_en starts its tag stream at 15; find the offset whose chain ends
    # exactly at the end of the file (a couple of offsets can match, prefer the
    # one whose first tag is a DefineShape/SetBackgroundColor).
    cands = []
    for start in range(9, 30):
        tags = walk(d, start)
        if tags and tags[-1][1] == 0 and tags[-1][0] + 2 == len(d):
            cands.append((start, tags))
    if not cands:
        raise SystemExit('cannot locate tag stream')
    return cands[0]


def walk(d, start):
    o, tags = start, []
    while o + 2 <= len(d):
        u = d[o] | (d[o + 1] << 8)
        code, ln, hdr = u >> 6, u & 0x3F, 2
        if ln == 0x3F:
            ln = int.from_bytes(d[o + 2:o + 6], 'little')
            hdr = 6
        tags.append((o, code, ln, hdr))
        o += hdr + ln
        if code == 0:
            break
    return tags


def enc_tag(code, payload):
    if len(payload) < 0x3F:
        return struct.pack('<H', (code << 6) | len(payload)) + payload
    return struct.pack('<HI', (code << 6) | 0x3F, len(payload)) + payload


def main(src, out, new_name):
    d = open(src, 'rb').read()
    start, tags = tag_start(d)
    fonts = [t for t in tags if t[1] == 75]
    print('tag stream at', start, 'fonts', [(t[0], t[2]) for t in fonts])
    o, code, ln, hdr = fonts[-1]           # last font = Hurufo Numero FC
    body = bytearray(d[o + hdr:o + hdr + ln])
    fid = int.from_bytes(body[0:2], 'little')
    flags = body[2]
    lang = body[3]
    nl = body[4]
    name_end = 5 + nl
    old = bytes(body[5:name_end]).split(b'\0')[0]
    print('src font id', fid, 'name', old, 'nameLen', nl)
    new = new_name.encode('latin1') + b'\0'
    body2 = bytearray()
    body2 += struct.pack('<H', fid + 10)   # new id
    body2 += bytes([flags, lang, len(new)])
    body2 += new
    body2 += body[name_end:]
    # glyph count sanity
    ng = int.from_bytes(body2[5 + len(new):7 + len(new)], 'little')
    print('new tag: id', fid + 10, 'name', new_name, 'glyphs', ng, 'bytes', len(body2))

    show = [t for t in tags if t[1] == 1]
    show_off = show[0][0]
    blob = enc_tag(75, bytes(body2))
    res = bytearray(d[:show_off]) + blob + bytearray(d[show_off:])
    res[4:8] = struct.pack('<I', len(res))
    tags2 = walk(bytes(res), start)
    print('movie', len(d), '->', len(res), 'tags', len(tags2),
          'end ok', tags2[-1][0] + 2 == len(res))
    open(out, 'wb').write(bytes(res))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
