"""E6: prove whether the font resource's codepoint table is authoritative.

Take one unused codepoint slot in `gw_body_32` (U+0140, LATIN CAPITAL LIGATURE
OE -- never appears in Vermintide's UI), copy the *whole 32-byte record* of the
letter `A` into it, then change that record's codepoint to U+4E2D (中).

If the engine renders 中 as A, the resource table drives the glyph lookup and
Chinese can be added by (1) painting simplified glyphs into the atlas and
(2) adding codepoints that point at them.

If 中 is still a tofu box, the lookup range is fixed somewhere else and the
table is not authoritative -- then only a runtime patch can help.

Length-preserving: same bundle size, same resource size, no offsets shift.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle      # noqa: E402

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
FONT_TYPE = 0x9EFE0A916AAE7880
GW_BODY_32 = 0x522391CD185DD6DA
DONOR_CP = 0x140          # slot we overwrite
SRC_CP = 65               # glyph whose shape we point at ('A')
NEW_CP = 0x4E2D           # 中


def find_font(data, name_hash):
    t = struct.pack("<Q", FONT_TYPE)
    i = 0
    while True:
        j = data.find(t, i)
        if j < 0:
            return None
        i = j + 1
        if struct.unpack_from("<Q", data, j + 8)[0] != name_hash:
            continue
        if struct.unpack_from("<I", data, j + 16)[0] != 2:
            continue
        count = struct.unpack_from("<I", data, j + 68)[0]
        if 0 < count < 20000:
            return j, j + 76, count       # record start, table, glyph count
    return None


def main(argv):
    src = os.path.join(G, "ec181385e7000cf1")
    if len(argv) > 3 and argv[1].lower().endswith('.bin') is False and os.path.isfile(argv[1]):
        src = argv[1]
    out_dir = r"__WORKSPACE__\_stage\e6"
    donor_cp = DONOR_CP
    for a in argv[1:]:
        if a.startswith("--out="):
            out_dir = a[6:]
        elif a.startswith("--donor="):
            donor_cp = int(a[8:], 16)
        elif os.path.isfile(a):
            src = a
    raw = open(src, "rb").read()
    magic = struct.unpack_from("<I", raw, 0)[0]
    data, _ = read_bundle(src)
    buf = bytearray(data)

    got = find_font(data, GW_BODY_32)
    if not got:
        print("gw_body_32 not found")
        return 1
    rec, table, count = got
    print("font @0x%X table=0x%X glyphs=%d" % (rec, table, count))

    donor = src_rec = None
    for k in range(count):
        cp = struct.unpack_from("<I", buf, table + k * 32)[0]
        if cp == donor_cp:
            donor = table + k * 32
        elif cp == SRC_CP:
            src_rec = table + k * 32
    if donor is None or src_rec is None:
        print("slot not found (donor=U+%04X src=U+%04X)" % (donor_cp, SRC_CP))
        return 1

    a = bytes(buf[src_rec:src_rec + 32])
    for k in range(32):
        buf[donor + k] = a[k]
    struct.pack_into("<I", buf, donor, NEW_CP)

    diffs = sum(1 for i in range(len(data)) if data[i] != buf[i])
    print("copied 'A' record into U+%04X slot, set cp=U+%04X, changed %d bytes"
          % (donor_cp, NEW_CP, diffs))
    print("new record:", " ".join("%02X" % b for b in buf[donor:donor + 32]))
    cps = [struct.unpack_from("<I", buf, table + k * 32)[0] for k in range(count)]
    asc = all(cps[i] < cps[i + 1] for i in range(len(cps) - 1))
    print("codepoints still strictly ascending: %s (last three: %s)"
          % (asc, [hex(c) for c in cps[-3:]]))

    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, os.path.basename(src))
    size = write_bundle(dst, bytes(buf), level=1, magic=magic)
    back, _ = read_bundle(dst)
    print("-> %s (%d bytes) round-trip=%s" % (dst, size, "OK" if back == bytes(buf) else "FAIL"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
