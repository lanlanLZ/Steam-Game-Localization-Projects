# -*- coding: utf-8 -*-
"""Insert extra tags into a GFX movie using the *validated* tag chain.

The chain for fonts_en.gfx ends as:
    ... PlaceObject2 (26) @129261, ShowFrame (1) @129273, End (0) @129275

We insert right before ShowFrame so the new tags belong to frame 1 and the
End tag stays last.
"""
import struct, sys, os

TAG_END = 0
TAG_SHOWFRAME = 1


def walk(d, start=15):
    o, tags = start, []
    while o + 2 <= len(d):
        u = d[o] | (d[o + 1] << 8)
        code, ln, hdr = u >> 6, u & 0x3F, 2
        if ln == 0x3F:
            ln = int.from_bytes(d[o + 2:o + 6], 'little'); hdr = 6
        tags.append((o, code, ln, hdr))
        o += hdr + ln
        if code == TAG_END:
            break
    return tags


def tag_bytes(code, payload):
    if len(payload) < 0x3F:
        return struct.pack('<H', (code << 6) | len(payload)) + payload
    return struct.pack('<HI', (code << 6) | 0x3F, len(payload)) + payload


def insert_before(d, off, blob):
    out = bytearray(d[:off]) + blob + bytearray(d[off:])
    out[4:8] = struct.pack('<I', len(out))
    return bytes(out)


def main():
    src = sys.argv[1]
    out = sys.argv[2]
    d = open(src, 'rb').read()
    tags = walk(d)
    show = [t for t in tags if t[1] == TAG_SHOWFRAME]
    assert show, 'no ShowFrame tag'
    show_off = show[0][0]

    # copy the Florencesans define-font tag and renumber it to 20
    font_tags = [t for t in tags if t[1] == 75]
    print('font tags:', [(t[0], t[2]) for t in font_tags])
    o, code, ln, hdr = font_tags[1]
    body_off = o + hdr
    payload = bytearray(d[body_off:body_off + ln])
    payload[0:2] = struct.pack('<H', 20)          # new font id
    payload[2] = payload[2] | 0x08                # hasLayout (keep valid)
    new_tag = tag_bytes(75, bytes(payload))
    print('new tag', len(new_tag), 'bytes, insert at', show_off)
    res = insert_before(d, show_off, new_tag)
    open(out, 'wb').write(res)
    print('wrote', out, len(res))

    # validate the result chain
    tags2 = walk(res)
    ends = tags2[-1]
    print('validate: tags', len(tags2), 'last', ends, 'fileLen', len(res),
          'ok' if ends[0] + 2 == len(res) else 'MISMATCH')


if __name__ == '__main__':
    main()
