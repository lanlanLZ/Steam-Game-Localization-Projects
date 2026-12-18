"""Inventory font resources in Stingray bundles -- base *and* patch.

Why this exists
---------------
The old tools only ever scanned the 930 base bundles (magic 0xF0000004);
`find_by_type.py` literally skips everything whose magic is not 4, and
`font_parse_both.fonts_in()` returns 0 fonts for a patch bundle because the
patch record layout differs.  So "the font tables in the bundles are not used
by the renderer" was never actually tested against the 6,640 `*.patch_NNN`
bundles that the engine loads *after* the base ones.

This tool does not assume either layout.  It finds a font header by content:

    ... fs, line, ascent, atlas_w, atlas_h, <20 bytes later> glyph_count,
        <8 bytes later> glyph table (32 bytes/record)

and then validates the table by checking that the codepoints are ascending
(a false positive almost never produces 8 ascending u32 at stride 32 inside a
plausible rectangle).

Output: one CSV row per resource, so results are reproducible instead of being
printed once and lost.
"""
import csv
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle  # noqa: E402

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
TYPE_FONT = 0x9EFE0A916AAE7880
TYPE_FONT_BYTES = struct.pack("<Q", TYPE_FONT)


def _candidate_offsets(data):
    """Candidate offsets of the 5 floats, for all four byte alignments.

    Font records are NOT always 4-byte aligned (e.g. 627688d5f382d16a stores
    them at offset 0x16FE55D).  A float view of the whole buffer silently
    misses every unaligned record, which is exactly how the old inventory
    managed to report "0 fonts" for two 600 MB bundles.
    """
    for shift in range(4):
        buf = data[shift:]
        n = len(buf) // 4
        if n < 8:
            continue
        f = np.frombuffer(buf[:n * 4], dtype="<f4")
        with np.errstate(invalid="ignore", over="ignore"):
            fs, line, asc, aw, ah = f[0:-5], f[1:-4], f[2:-3], f[3:-2], f[4:-1]
            m = ((fs >= 8) & (fs <= 72) & (line >= fs) & (line <= fs * 2.2) &
                 (asc > 0.3 * fs) & (asc <= line) &
                 (aw >= 200) & (aw <= 4096) & (ah >= 200) & (ah <= 4096))
        for i in np.where(m)[0]:
            yield shift + int(i) * 4


def font_headers(data):
    """Yield every plausible font header (offset of the 5 floats)."""
    seen = set()
    for o in _candidate_offsets(data):
        if o in seen:
            continue
        seen.add(o)
        f = np.frombuffer(data[o:o + 20], dtype="<f4")
        fs, line, asc, aw, ah = (float(x) for x in f)
        count = struct.unpack_from("<I", data, o + 20)[0]
        if not (40 < count < 20000):
            continue
        t = o + 28
        if t + count * 32 > len(data):
            continue
        first = struct.unpack_from("<I", data, t)[0]
        start = 1 if first == 0xFFFFFFFF else 0
        if start == 0 and first > 0x3000:
            continue
        ok = True
        prev = -1
        for k in range(start, min(count, 12)):
            cp = struct.unpack_from("<I", data, t + k * 32)[0]
            if cp > 0x30000 or cp <= prev:
                ok = False
                break
            prev = cp
            r = struct.unpack_from("<4f", data, t + k * 32 + 4)
            if not (0 <= r[0] <= aw and 0 <= r[1] <= ah and
                    0 <= r[2] <= aw and 0 <= r[3] <= ah):
                ok = False
                break
        if not ok:
            continue
        yield dict(off=o, table=t, count=count, size=fs, line=line,
                   ascent=asc, atlas_w=int(aw), atlas_h=int(ah),
                   first_cp=first)


def manifest_entries(data):
    """Patch bundles list resource ids without payloads; count those too."""
    out = []
    i = 0
    while True:
        j = data.find(TYPE_FONT_BYTES, i)
        if j < 0:
            break
        i = j + 1
        if j + 24 > len(data):
            continue
        name = struct.unpack_from("<Q", data, j + 8)[0]
        out.append((j, name))
    return out


def main(argv):
    out_csv = argv[1] if len(argv) > 1 else r"__WORKSPACE__\_build\font_inventory.csv"
    explicit = argv[2:]
    if explicit:
        files = [os.path.join(BUNDLE, n) for n in explicit]
    else:
        files = []
        for n in sorted(os.listdir(BUNDLE)):
            if n.endswith(".stream"):
                continue
            p = os.path.join(BUNDLE, n)
            if os.path.isfile(p):
                files.append(p)
    rows = []
    for p in files:
        n = os.path.basename(p)
        try:
            data, raw = read_bundle(p)
        except Exception as e:                                   # noqa: BLE001
            print("%-34s SKIP %s" % (n, e))
            continue
        magic = struct.unpack_from("<I", raw, 0)[0]
        fonts = list(font_headers(data))
        man = manifest_entries(data)
        print("%-34s %6.1f MB  magic=%X  payloads=%2d  id_refs=%d"
              % (n, len(data) / 1048576, magic, len(fonts), len(man)))
        for f in fonts:
            rows.append(dict(file=n, magic="%X" % magic, kind="payload", **f,
                             name_hash="", count_manifest=""))
        if not fonts:
            for off, name in man:
                rows.append(dict(file=n, magic="%X" % magic, kind="manifest",
                                 off=off, table="", count="", size="", line="",
                                 ascent="", atlas_w="", atlas_h="", first_cp="",
                                 name_hash="%016X" % name, count_manifest=len(man)))
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "magic", "kind", "off", "table",
                                           "count", "size", "line", "ascent",
                                           "atlas_w", "atlas_h", "first_cp",
                                           "name_hash", "count_manifest"])
        w.writeheader()
        w.writerows(rows)
    print("\nrows: %d -> %s" % (len(rows), out_csv))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
