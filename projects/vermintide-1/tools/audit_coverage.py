"""Measure how much of the full game corpus our two working tables actually cover.

lang_en.csv is the complete string dump (14,256 rows).  vt1_zh.csv and
vt1_dlg.csv were built from it earlier, but the probe found engine strings that
are not in them, so the gap needs a number.
"""
import csv
import io

FULL = r"__WORKSPACE__\_build\corpus\lang_en.csv"
CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]
OUT = r"__WORKSPACE__\_build\coverage_gap.txt"


def norm(s):
    s = (s or "").replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(l.strip() for l in s.split("\n")).strip()


def main():
    full = []
    for r in csv.DictReader(open(FULL, encoding="utf-8")):
        t = r.get("text_en")
        if t and norm(t):
            full.append(t)
    full_set = {norm(t) for t in full}

    ours = {}
    for p in CORPORA:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            ours.setdefault(norm(r["en"]), set()).add(r["status"])

    covered = [t for t in full_set if t in ours]
    missing = sorted(t for t in full_set if t not in ours)
    skipped = [t for t in full_set if t in ours and "ready" not in ours[t]]

    out = []
    out.append("full corpus rows      : %d" % len(full))
    out.append("full corpus distinct  : %d" % len(full_set))
    out.append("in our tables         : %d" % len(covered))
    out.append("missing from tables   : %d" % len(missing))
    out.append("in tables but skipped : %d" % len(skipped))
    out.append("")
    out.append("== missing sample (first 60) ==")
    for t in missing[:60]:
        out.append("  %s" % t[:120])
    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", OUT, "missing", len(missing))


if __name__ == "__main__":
    main()
