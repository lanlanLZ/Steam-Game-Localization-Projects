"""P0.6 -- compare every on-disk copy of `gw_body_32` with the runtime table.

Why
---
All earlier "the engine does not read the bundle glyph table" conclusions were
made on *some* copy of the font.  `gw_body_32` exists in six main packs; the
B-class shift experiments covered five of them, and nobody checked whether the
six copies are byte-identical or which one the engine loads.  This script
answers the first half offline:

  * parse each copy (ver=1 and ver=2 layouts),
  * hash the record table (cp/u/v/w/h/ox/oy/adv),
  * compare per-codepoint w/h with the 213-record runtime table captured in
    `_build/e5/glyph_table.log`,
  * write CSVs so the result is reproducible.

Outputs (under `_build/p0/`):
    runtime_glyphs.csv           213 runtime records
    gw_body_32_compare.csv       one row per bundle copy
    gw_body_32_records.csv       every record of every copy
    summary.txt                  human-readable conclusion

Usage:
    python tools\\p0_compare_font_copies.py
"""
import csv
import gc
import hashlib
import os
import re
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from bundle_tool import read_bundle          # noqa: E402
from swap_font_names import mur              # noqa: E402

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
OUT = r"__WORKSPACE__\_build\p0"
E5_LOG = r"__WORKSPACE__\_build\e5\glyph_table.log"

# The six main packs that carry a `gw_body_32` payload (E3).
PACKS = [
    ("ec181385e7000cf1", "menu"),
    ("eccb737d1b0361b7", "post"),
    ("f9818e292d7614a9", "f9818e"),
    ("ab6453ed0d177bce", "title"),
    ("627688d5f382d16a", "6276"),
    ("46f4455f4676790b", "46f4"),
]
NAME = "materials/fonts/gw_body_32"
NAME_HASH = mur(NAME)


def parse_runtime():
    """Read the 36-byte records out of the E5 hex dump.

    The dump starts at the font object base (04ED7038); the glyph array starts
    at base+0x41 -- this odd offset is exactly what the DLL's `expand_font()`
    got wrong (it used +0x40).
    """
    lines = open(E5_LOG, encoding="utf-8", errors="replace").read().splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith("--- glyph array"):
            start = i
            break
    if start is None:
        raise SystemExit("no glyph array section in %s" % E5_LOG)
    base = 0x04ED7038
    buf = bytearray()
    for line in lines[start + 1:]:
        m = re.match(r"\s+([0-9A-F]{8})\s+((?:[0-9A-F]{2} )+)", line)
        if not m:
            if line.strip().startswith("---"):
                break
            continue
        addr = int(m.group(1), 16)
        off = addr - base
        if off > len(buf):
            buf += b"\0" * (off - len(buf))
        data = bytes(int(x, 16) for x in m.group(2).split())
        buf[off:off + len(data)] = data

    recs = []
    pos = 0x41
    while pos + 36 <= len(buf):
        cp = struct.unpack_from("<I", buf, pos)[0]
        if recs and cp <= recs[-1][0]:
            break
        recs.append(struct.unpack_from("<I8f", buf, pos))
        pos += 36
    return recs


def parse_ver1(data, v):
    """Layout A/B: 5 floats at v+20, count at v+40, table at v+44 or v+48."""
    fs, line, asc, aw, ah = struct.unpack_from("<5f", data, v + 20)
    count = struct.unpack_from("<I", data, v + 40)[0]
    for table in (v + 44, v + 48):
        if table + count * 32 <= len(data):
            first = struct.unpack_from("<I", data, table)[0]
            if first in (0, 32, 33, 0xFFFFFFFF):
                return dict(ver=1, font_size=fs, line=line, ascent=asc,
                            atlas=(int(aw), int(ah)), count=count, table=table)
    return None


def parse_ver2(data, v):
    """Layout C (the UI fonts): 5 floats at v+0x20, count at v+0x34,
    glyph table at v+0x3C."""
    fs, line, asc, aw, ah = struct.unpack_from("<5f", data, v + 0x20)
    count = struct.unpack_from("<I", data, v + 0x34)[0]
    table = v + 0x3C
    if not (0 < count < 20000 and table + count * 32 <= len(data)):
        return None
    first = struct.unpack_from("<I", data, table)[0]
    if first not in (0, 32, 33, 0xFFFFFFFF):
        return None
    return dict(ver=2, font_size=fs, line=line, ascent=asc,
                atlas=(int(aw), int(ah)), count=count, table=table)


def find_payloads(data, name_hash):
    """Every hit of the name hash that is immediately followed by a valid
    font header; the header-list/tail-list hits are rejected by validation."""
    needle = struct.pack("<Q", name_hash)
    out = []
    i = 0
    while True:
        j = data.find(needle, i)
        if j < 0:
            break
        i = j + 1
        if j + 8 + 0x40 > len(data):
            continue
        v = j + 8
        ver = struct.unpack_from("<I", data, v)[0]
        if ver == 1:
            info = parse_ver1(data, v)
        elif ver == 2:
            info = parse_ver2(data, v)
        else:
            info = None
        if info:
            info["name_off"] = j
            info["ver_off"] = v
            out.append(info)
    return out


def records(data, info):
    out = []
    for k in range(info["count"]):
        cp, u, v, w, h, ox, oy, adv = struct.unpack_from(
            "<I7f", data, info["table"] + k * 32)
        out.append((cp, u, v, w, h, ox, oy, adv))
    return out


def sha_records(recs):
    h = hashlib.sha1()
    for r in recs:
        h.update(struct.pack("<I7f", *r))
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()

    rt = parse_runtime()
    rtmap = {r[0]: r for r in rt}
    with open(os.path.join(OUT, "runtime_glyphs.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["cp", "u", "v", "w", "h", "ox", "oy", "adv"])
        for r in rt:
            w.writerow([r[0]] + ["%.3f" % x for x in r[1:]])
    print("runtime records: %d (cp %d..%d)" % (len(rt), rt[0][0], rt[-1][0]))

    rows = []
    all_recs = []
    master_hash = None
    for bundle, label in PACKS:
        path = os.path.join(BUNDLE, bundle)
        print("\n[%s] %s  %.1f MB" % (label, bundle, os.path.getsize(path) / 1048576.0))
        t = time.time()
        data, _ = read_bundle(path)
        payloads = find_payloads(data, NAME_HASH)
        if not payloads:
            print("  NO gw_body_32 payload")
            rows.append(dict(bundle=bundle, label=label, size_mb="%.1f" % (os.path.getsize(path) / 1048576.0),
                             payloads=0, ver="", off="", count="", atlas="",
                             table_sha1="", same_as_menu="", matched_cp="",
                             w_exact="", h_exact="", mean_abs_w="", mean_abs_h=""))
            del data
            gc.collect()
            continue
        # Use the first payload that parses; usually there is exactly one.
        info = payloads[0]
        recs = records(data, info)
        hsh = sha_records(recs)
        if master_hash is None:
            master_hash = hsh
        match = [rtmap[r[0]] for r in recs if r[0] in rtmap]
        w_exact = sum(1 for a, b in zip([r for r in recs if r[0] in rtmap], match)
                      if abs(a[3] - b[3]) < 0.01)
        h_exact = sum(1 for a, b in zip([r for r in recs if r[0] in rtmap], match)
                      if abs(a[4] - b[4]) < 0.01)
        mean_w = sum(abs(a[3] - b[3]) for a, b in zip([r for r in recs if r[0] in rtmap], match)) / max(1, len(match))
        mean_h = sum(abs(a[4] - b[4]) for a, b in zip([r for r in recs if r[0] in rtmap], match)) / max(1, len(match))
        row = dict(bundle=bundle, label=label,
                   size_mb="%.1f" % (os.path.getsize(path) / 1048576.0),
                   payloads=len(payloads), ver=info["ver"],
                   off="0x%X" % info["name_off"], count=info["count"],
                   atlas="%dx%d" % info["atlas"],
                   table_sha1=hsh,
                   same_as_menu="yes" if hsh == master_hash else "NO",
                   matched_cp=len(match), w_exact=w_exact, h_exact=h_exact,
                   mean_abs_w="%.2f" % mean_w, mean_abs_h="%.2f" % mean_h)
        rows.append(row)
        for r in recs:
            all_recs.append((label, bundle) + r)
        print("  payloads=%d ver=%d off=%s count=%d atlas=%s"
              % (len(payloads), info["ver"], row["off"], info["count"], row["atlas"]))
        print("  matched=%d  w_exact=%d  h_exact=%d  mean|dw|=%.2f mean|dh|=%.2f  same_as_menu=%s"
              % (len(match), w_exact, h_exact, mean_w, mean_h, row["same_as_menu"]))
        del data
        gc.collect()
        print("  (%.1fs)" % (time.time() - t))

    with open(os.path.join(OUT, "gw_body_32_compare.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    with open(os.path.join(OUT, "gw_body_32_records.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["label", "bundle", "cp", "u", "v", "w", "h", "ox", "oy", "adv"])
        for r in all_recs:
            w.writerow([r[0], r[1], r[2]] + ["%.3f" % x for x in r[3:]])

    lines = []
    lines.append("P0.6  gw_body_32 copies vs runtime table")
    lines.append("runtime records: %d (cp %d..%d)" % (len(rt), rt[0][0], rt[-1][0]))
    lines.append("")
    lines.append("%-8s %-20s %5s %3s %6s %9s %9s %8s" %
                 ("label", "bundle", "count", "ver", "atlas", "w_exact", "h_exact", "same"))
    for r in rows:
        lines.append("%-8s %-20s %5s %3s %4sx%-4s %9s %9s %8s" %
                     (r["label"], r["bundle"], r["count"], r["ver"],
                      r["atlas"].split("x")[0] if "x" in r["atlas"] else "",
                      r["atlas"].split("x")[1] if "x" in r["atlas"] else "",
                      r["w_exact"], r["h_exact"], r["same_as_menu"]))
    lines.append("")
    same = [r for r in rows if r["same_as_menu"] == "yes"]
    lines.append("copies identical to menu: %d / %d" % (len(same), len(rows)))
    best = max(rows, key=lambda r: int(r["w_exact"] or 0))
    lines.append("best w-match: %s (%s exact)" % (best["label"], best["w_exact"]))
    lines.append("")
    lines.append("Interpretation:")
    lines.append("- if all six hashes are identical, 'which copy' does not matter and the")
    lines.append("  runtime table is genuinely transformed (or comes from elsewhere).")
    lines.append("- if a copy differs and its w/h match the runtime table much better,")
    lines.append("  that copy is the likely loaded one and must be the target of any edit.")
    open(os.path.join(OUT, "summary.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("\nTotal %.1fs -> %s" % (time.time() - t0, OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
