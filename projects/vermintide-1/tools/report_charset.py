"""Report the final CJK character inventory of the finished translation.

Prints, for both corpora combined:
  * distinct characters that need a glyph;
  * how they distribute over frequency (the atlas is built from a fixed grid,
    so the tail matters more than the total);
  * how the current 1706-glyph library covers them, and what a full atlas
    would cost in cells.
"""
import csv
import struct
from collections import Counter

CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

LATIN = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
DIGITS = set("0123456789")


def is_cjk(ch):
    o = ord(ch)
    return 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or 0xF900 <= o <= 0xFAFF


def main():
    cnt = Counter()
    rows = 0
    chars = 0
    for path in CORPORA:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r["status"] != "ready":
                continue
            rows += 1
            for ch in r["zh"]:
                chars += 1
                if is_cjk(ch):
                    cnt[ch] += 1

    total = sum(cnt.values())
    print("rows           ", rows)
    print("chars in zh    ", chars)
    print("cjk occurrences", total)
    print("distinct cjk   ", len(cnt))
    print()

    print("top 20:", "".join(c for c, _ in cnt.most_common(20)))
    print()

    # coverage: how many distinct characters carry what share of occurrences
    acc = 0
    marks = [100, 500, 1000, 1500, 1706, 2000, 2500, 3000]
    idx = 0
    order = cnt.most_common()
    for m in marks:
        if m > len(order):
            continue
        acc = sum(n for _, n in order[:m])
        print("top %-5d glyphs cover %5.1f%% of occurrences" % (m, 100.0 * acc / total))
    print()

    lib = r"__WORKSPACE__\_build\cn_atlas\glyphs.bin"
    try:
        with open(lib, "rb") as f:
            head = f.read(12)
            if head[:4] == b"VCNG":
                # VCNG | u32 cell | u32 count | payload
                cell = struct.unpack("<I", head[4:8])[0]
                n = struct.unpack("<I", head[8:12])[0]
                have = set()
                for i in range(n):
                    f.seek(12 + i * (4 + cell * cell))
                    have.add(struct.unpack("<I", f.read(4))[0])
                covered = sum(1 for c in cnt if ord(c) in have)
                print("library        ", lib)
                print("library glyphs ", n, "cell", cell)
                print("covered        ", covered, "of", len(cnt),
                      "(%.1f%%)" % (100.0 * covered / len(cnt)))
                missing = [c for c, _ in order if ord(c) not in have]
                print("missing chars  ", len(missing))
                print("missing sample ", "".join(missing[:80]))
    except FileNotFoundError:
        print("library        ", lib, "(absent)")

    print()
    # atlas sizing
    for cell, cols in ((32, 16), (32, 20), (32, 24), (24, 24)):
        need = len(cnt)
        rows_needed = (need + cols - 1) // cols
        print("cell %2d, %2d cols -> %d rows -> atlas needs %d x %d"
              % (cell, cols, rows_needed, cell * cols, cell * (rows_needed + 2)))


if __name__ == "__main__":
    main()
