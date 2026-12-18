"""Decode the font-probe log: glyph records and size fields.

Each record is a u32 codepoint followed by eight floats, which the DLL dumped as
raw IEEE-754 hex.  Decoding them lets us calibrate the field semantics (u/v texel
origin, w/h size, ox/oy bearing, advance) before writing CJK records.
"""
import io
import re
import struct

LOG = (r"__STEAM_LIBRARY__\steamapps\common"
       r"\Warhammer End Times Vermintide\binaries\d3d11.log")
OUT = r"__WORKSPACE__\_build\font_decode.txt"

REC = re.compile(r"\[rec\] (\d+) cp=(\d+)((?: [a-z]+=[0-9A-F]{8})+)")
KV = re.compile(r"([a-z]+)=([0-9A-F]{8})")


def f32(hexstr):
    return struct.unpack("<f", struct.pack("<I", int(hexstr, 16)))[0]


def main():
    lines = io.open(LOG, encoding="utf-8", errors="replace").read().splitlines()
    out = ["%-9s %7s %7s %6s %6s %7s %7s %7s" %
           ("cp", "u", "v", "w", "h", "ox", "oy", "adv")]
    n = 0
    for line in lines:
        m = REC.match(line.strip())
        if not m:
            continue
        cp = int(m.group(2))
        v = {k: f32(h) for k, h in KV.findall(m.group(3))}
        label = "%d %s" % (cp, chr(cp) if 32 <= cp < 127 else ".")
        out.append("%-9s %7.1f %7.1f %6.1f %6.1f %7.1f %7.1f %7.1f" %
                   (label, v.get("u", 0), v.get("v", 0), v.get("w", 0),
                    v.get("h", 0), v.get("ox", 0), v.get("oy", 0),
                    v.get("adv", 0)))
        n += 1

    out.append("")
    out.append("== size fields found in the font object ==")
    for line in lines:
        if line.startswith("[size]"):
            out.append("  " + line)

    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", OUT, "records:", n)


if __name__ == "__main__":
    main()
