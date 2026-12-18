# -*- coding: utf-8 -*-
"""Rebuild one DefineFont3 tag from an existing one (template), replacing every
glyph shape with a distinctive triangle.  Everything else (name, id, count,
layout table) is preserved, so a change on screen proves the shape channel.

usage: python template_probe.py <in_movie.gfx> <out_movie.gfx> <font_id> <new_name>
"""
import struct, sys

import gfx_header as H
import swf_font


def parse_font(d, off, hdr, ln):
    b = d[off + hdr:off + hdr + ln]
    fid = int.from_bytes(b[0:2], 'little')
    flags = b[2]
    lang = b[3]
    nl = b[4]
    name = b[5:5 + nl].split(b'\0')[0].decode('latin1')
    p = 5 + nl
    n = int.from_bytes(b[p:p + 2], 'little')
    wide_off = bool(flags & 0x08)
    w = 4 if wide_off else 2
    tbl = p + 2
    offs = []
    for i in range(n + 1):
        v = int.from_bytes(b[tbl + i * w:tbl + (i + 1) * w], 'little')
        offs.append(v)
    assert offs[0] == (n + 1) * w, (offs[0], (n + 1) * w)
    shapes = [b[tbl + offs[i]:tbl + offs[i + 1]] for i in range(n)]
    layout = b[tbl + offs[-1]:]
    return dict(fid=fid, flags=flags, lang=lang, name=name, n=n, w=w,
                shapes=shapes, layout=layout, offs=offs)


def triangle_shape(size):
    # a filled triangle in font units, drawn clockwise
    contour = [(-size // 2, -size // 2), (size // 2, -size // 2), (0, size // 2)]
    return swf_font.shape_records([contour], 1.0)


def build(info, fid, name):
    body = bytearray()
    body += struct.pack('<H', fid)
    body += bytes([info['flags'], info['lang']])
    nb = name.encode('latin1') + b'\0'
    body += bytes([len(nb)]) + nb
    n = info['n']
    body += struct.pack('<H', n)
    w = info['w']
    tbl = len(body)
    body += b'\x00' * (w * (n + 1))
    tri = triangle_shape(900)
    offs = []
    for _ in range(n):
        offs.append(len(body) - tbl)
        body += tri
    offs.append(len(body) - tbl)
    for i, o in enumerate(offs):
        body[tbl + i * w:tbl + (i + 1) * w] = o.to_bytes(w, 'little')
    body += info['layout']
    return bytes(body)


def main(src, out, font_id, new_name):
    d = open(src, 'rb').read()
    start, tags = H.walk(d)
    if not tags:
        raise SystemExit('no tags')
    target = None
    for off, code, ln, hdr in tags:
        if code == 75 and ln > 5000:
            target = (off, ln, hdr)
    off, ln, hdr = target
    info = parse_font(d, off, hdr, ln)
    print('template font id=%d name=%r glyphs=%d flags=0x%02x layout=%d'
          % (info['fid'], info['name'], info['n'], info['flags'], len(info['layout'])))
    body = build(info, int(font_id), new_name)
    show = [t for t in tags if t[1] == 1][0][0]
    blob = H.enc_tag(75, body)
    res = bytearray(d[:show]) + blob + bytearray(d[show:])
    res[4:8] = struct.pack('<I', len(res))
    t2 = H.walk(bytes(res))[1]
    print('movie %d -> %d, tags %d, end ok %s' %
          (len(d), len(res), len(t2), t2[-1][0] + 2 == len(res)))
    open(out, 'wb').write(bytes(res))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
