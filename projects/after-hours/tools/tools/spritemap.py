# -*- coding: utf-8 -*-
"""Build sprite name -> TPAG item index map, saved as tools/spritemap.json."""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "backup", "data.win.orig")
OUT = os.path.join(HERE, "tools", "spritemap.json")


def main():
    data = open(WIN, "rb").read()
    tpos = data.find(b"TPAG")
    tc = struct.unpack_from("<I", data, tpos + 8)[0]
    tptrs = struct.unpack_from("<%dI" % tc, data, tpos + 12)
    itemidx = {p: i for i, p in enumerate(tptrs)}
    spos = data.find(b"SPRT")
    sc = struct.unpack_from("<I", data, spos + 8)[0]
    sptrs = struct.unpack_from("<%dI" % sc, data, spos + 12)

    def rs(p):
        n = struct.unpack_from("<I", data, p - 4)[0]
        if 0 < n < 300 and p + n <= len(data):
            return data[p:p + n].decode("utf-8", "replace")
        return "?"

    out = {}
    for p in sptrs:
        name = rs(struct.unpack_from("<I", data, p)[0])
        w, h = struct.unpack_from("<ii", data, p + 4)
        found = None
        for off in range(0, 400, 4):
            v = struct.unpack_from("<I", data, p + off)[0]
            if v in itemidx:
                cnt = struct.unpack_from("<I", data, p + off - 4)[0]
                if 1 <= cnt <= 60:
                    items = [itemidx[struct.unpack_from("<I", data, p + off + 4 * k)[0]]
                             for k in range(cnt)]
                    found = items
                    break
        out[name] = {"w": w, "h": h, "items": found}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print("wrote", OUT, len(out), "sprites;", sum(1 for v in out.values() if not v["items"]), "unparsed")


if __name__ == "__main__":
    main()
