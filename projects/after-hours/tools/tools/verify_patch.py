"""Sanity-check the patched data.win against the original.

Usage: python tools/verify_patch.py [orig] [patched]
"""
import json
import struct
import sys

ORIG = sys.argv[1] if len(sys.argv) > 1 else r"__WORKSPACE__\backup\data.win.orig"
NEW = sys.argv[2] if len(sys.argv) > 2 else r"__WORKSPACE__\after_hours_zh_trial.win"


def load(path):
    data = open(path, "rb").read()
    assert data[:4] == b"FORM"
    end = 8 + 4 + struct.unpack_from(">I", data, 4)[0] if False else None
    pos = 8
    chunks = {}
    while pos + 8 <= len(data):
        tag = data[pos:pos + 4]
        if not tag.isalnum():
            break
        size = struct.unpack_from("<I", data, pos + 4)[0]
        chunks[tag.decode()] = (pos, size)
        pos += 8 + size
        if tag == b"AUDO":
            break
    return data, chunks


def read_strings(data, chunks):
    off, size = chunks["STRG"]
    count = struct.unpack_from("<I", data, off + 8)[0]
    ptrs = struct.unpack_from("<%dI" % count, data, off + 12)
    out = []
    for p in ptrs:
        n = struct.unpack_from("<I", data, p)[0]
        out.append(data[p + 4:p + 4 + n].decode("utf-8", "replace"))
    return out


def check(o, n):
    do, co = load(o)
    dn, cn = load(n)
    print("orig %d bytes, patched %d bytes (+%d)" % (len(do), len(dn), len(dn) - len(do)))
    print("chunks changed:",
          [t for t in co if co[t][1] != cn.get(t, (0, -1))[1]])

    so, sn = read_strings(do, co), read_strings(dn, cn)
    print("strings: %d -> %d" % (len(so), len(sn)))
    diff = [(i, a, b) for i, (a, b) in enumerate(zip(so, sn)) if a != b]
    print("changed strings: %d" % len(diff))
    bad = [d for d in diff if len(d[2].encode()) > len(d[1].encode())]
    print("strings that GREW (would corrupt): %d" % len(bad))
    print("byte budget: max used %.1f%%" % (100.0 * max(
        len(d[2].encode()) / len(d[1].encode()) for d in diff),))
    nonascii = [d for d in diff if any(ord(c) > 127 for c in d[2])]
    print("strings containing CJK: %d" % len(nonascii))
    for i, a, b in nonascii[:3]:
        print("  sample [%d] %r -> %r" % (i, a[:40], b[:40]))

    # fonts
    fo, fsz = co["FONT"]
    fn = cn["FONT"]
    cnt = struct.unpack_from("<I", do, fo + 8)[0]
    print("fonts: %d" % cnt)
    for i in range(cnt):
        po = struct.unpack_from("<I", do, fo + 12 + 4 * i)[0]
        pn = struct.unpack_from("<I", dn, fn[0] + 12 + 4 * i)[0]
        em = struct.unpack_from("<I", do, po + 8)[0]
        gc_n = struct.unpack_from("<I", dn, pn + 40)[0]
        rs, cs, aa = struct.unpack_from("<HBB", dn, pn + 20)
        re_ = struct.unpack_from("<I", dn, pn + 24)[0]
        print("  font%d em=%d ptr 0x%x -> 0x%x glyphCount=%d range=%d..%d aa=%d"
              % (i, em, po, pn, gc_n, rs, re_, aa))

    # TPAG: count and a hash of the first 30 items
    to = co["TPAG"][0]
    tn = cn["TPAG"][0]
    item_off_o = struct.unpack_from("<%dI" % 1, do, to + 12)[0]
    first = struct.unpack_from("<11H", dn, item_off_o)
    print("tpal item0 now:", first)


if __name__ == "__main__":
    check(ORIG, NEW)
