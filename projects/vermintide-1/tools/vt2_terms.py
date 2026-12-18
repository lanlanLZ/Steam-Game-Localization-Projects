"""Build a VT2-consistent term base for the VT1 translation.

VT1's old fan patch (ALI213, 2015) and VT2's official Chinese disagree on names
and terms.  Since the two games are one continuity, VT2's official wording is
the authority: 斯卡文鼠人, 巴丁, 乌伯斯莱克, 西耶娜 ... plus the corrections we
already shipped in the VT2 fix mod (VCNFix: 166 strings + 13 terms).

This script extracts the name-like pairs from VT2's 25,916-string table, keeps
the ones that actually occur in VT1's v1 scope, and writes them as a term base.

Outputs:
    _build/corpus/vt2_names.csv   en, zh, vt2_count, vt1_count
"""
import collections
import csv
import os
import re
import sys

VT2 = r"__WORKSPACE__\vermintide2_cn\en_zh.csv"
CORPUS = r"__WORKSPACE__\_build\corpus"
OUT = os.path.join(CORPUS, "vt2_names.csv")

NAME_RE = re.compile(r"^[A-Z][A-Za-z'\u2019.\-]+(?:\s+[A-Z][A-Za-z'\u2019.\-]+){0,2}$")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
BAD_RE = re.compile(r"[%<>\[\]{}]")


def main():
    rows = []
    with open(VT2, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append((r["en"].strip(), r["zh"].strip()))

    text = []
    for name in ("table_ui.csv", "table_shorts.csv"):
        with open(os.path.join(CORPUS, name), encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                text.append(r["text_en"])
    blob = " ".join(text)

    pairs = collections.Counter()
    for en, zh in rows:
        if not NAME_RE.match(en):
            continue
        if not zh or len(zh) > 14:
            continue
        if BAD_RE.search(en) or BAD_RE.search(zh):
            continue
        if not CJK_RE.search(zh):
            continue
        pairs[(en, zh)] += 1

    out = []
    for (en, zh), c in pairs.items():
        n = len(re.findall(r"\b" + re.escape(en) + r"\b", blob))
        if n:
            out.append((en, zh, c, n))
    out.sort(key=lambda x: (-x[3], -x[2], x[0]))

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["en", "zh", "vt2_count", "vt1_count"])
        w.writerows(out)

    print("name pairs used in VT1 v1: %d -> %s" % (len(out), OUT))
    for r in out[:25]:
        print("  %-28s -> %-12s vt2=%d vt1=%d" % (r[0], r[1], r[2], r[3]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
