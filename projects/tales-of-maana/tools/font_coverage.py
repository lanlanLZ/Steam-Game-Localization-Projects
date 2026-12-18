# -*- coding: utf-8 -*-
"""Minimal TrueType cmap reader + coverage check for the game's fonts."""
import io, struct, sys, json

def read_cmap(path):
    data = io.open(path, "rb").read()
    if len(data) < 12:
        raise ValueError("not a ttf/otf")
    num_tables = struct.unpack(">H", data[4:6])[0]
    tables = {}
    for i in range(num_tables):
        off = 12 + 16 * i
        tag = data[off:off + 4].decode("latin-1")
        toff, tlen = struct.unpack(">II", data[off + 8:off + 16])
        tables[tag] = (toff, tlen)
    if "cmap" not in tables:
        raise ValueError("no cmap")
    cmap_off = tables["cmap"][0]
    n = struct.unpack(">H", data[cmap_off + 2:cmap_off + 4])[0]
    subs = []
    for i in range(n):
        rec = cmap_off + 4 + 8 * i
        pid, eid, soff = struct.unpack(">HHI", data[rec:rec + 8])
        subs.append((pid, eid, cmap_off + soff))
    cps = set()
    for pid, eid, off in subs:
        fmt = struct.unpack(">H", data[off:off + 2])[0]
        try:
            if fmt == 4:
                segX2 = struct.unpack(">H", data[off + 6:off + 8])[0]
                seg = segX2 // 2
                ends = struct.unpack(">%dH" % seg, data[off + 14:off + 14 + segX2])
                p = off + 14 + segX2 + 2  # skip reservedPad
                starts = struct.unpack(">%dH" % seg, data[p:p + segX2])
                p += segX2
                deltas = struct.unpack(">%dh" % seg, data[p:p + segX2])
                p += segX2
                rangeoff_pos = p
                rangeoffs = struct.unpack(">%dH" % seg, data[p:p + segX2])
                gid_pos = rangeoff_pos
                for k in range(seg):
                    s, e = starts[k], ends[k]
                    if s == 0xFFFF and e == 0xFFFF:
                        continue
                    for cp in range(s, e + 1):
                        if rangeoffs[k] == 0:
                            gid = (cp + deltas[k]) & 0xFFFF
                        else:
                            gp = gid_pos + 2 * k + rangeoffs[k] + 2 * (cp - s)
                            if gp + 2 > len(data):
                                continue
                            gid = struct.unpack(">H", data[gp:gp + 2])[0]
                            if gid:
                                gid = (gid + deltas[k]) & 0xFFFF
                        if gid:
                            cps.add(cp)
            elif fmt == 12:
                ngroups = struct.unpack(">I", data[off + 12:off + 16])[0]
                for g in range(ngroups):
                    gp = off + 16 + 12 * g
                    start, end, sgid = struct.unpack(">III", data[gp:gp + 12])
                    for cp in range(start, end + 1):
                        cps.add(cp)
        except struct.error:
            continue
    return cps


def main():
    font = sys.argv[1]
    files = sys.argv[2:]
    cps = read_cmap(font)
    chars = set()
    for f in files:
        recs = json.load(io.open(f, encoding="utf-8"))
        for r in recs:
            chars.update(r["zh"])
    missing = sorted(c for c in chars if ord(c) > 127 and ord(c) not in cps)
    print("font: %s  glyphs: %d" % (font, len(cps)))
    print("chars used: %d (non-ascii %d), missing from font: %d"
          % (len(chars), len([c for c in chars if ord(c) > 127]), len(missing)))
    print("missing: %r" % ("".join(missing[:400])))
    if missing:
        print("missing as codepoints: %s" % " ".join("U+%04X" % ord(c) for c in missing[:200]))


if __name__ == "__main__":
    main()
