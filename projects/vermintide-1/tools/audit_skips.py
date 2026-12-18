"""Classify the 405 skipped rows: real strings wrongly skipped, or true fragments?

The probe showed the engine asks for `to pick up Grimoire`, which sits in the
skip pile, so this needs a proper look rather than a blanket rule.
"""
import csv
import io
import re

OUT = r"__WORKSPACE__\_build\skip_audit.txt"
CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

# a row is a plausible real string if it reads like a sentence or a labelled prompt
FRAG_START = re.compile(r"^[a-z]")


def main():
    rows = []
    for p in CORPORA:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["status"] == "skip":
                rows.append(r)

    cat = {"pickup": [], "sentence": [], "fragment": [], "other": []}
    for r in rows:
        en = r["en"]
        if en.startswith("to "):
            cat["pickup"].append(r)
        elif FRAG_START.match(en) and " " in en and len(en) > 25 and en.count(" ") >= 4:
            cat["sentence"].append(r)
        elif FRAG_START.match(en):
            cat["fragment"].append(r)
        else:
            cat["other"].append(r)

    out = ["skipped rows: %d" % len(rows), ""]
    for k in ("pickup", "sentence", "other", "fragment"):
        out.append("== %s: %d" % (k, len(cat[k])))
        for r in cat[k][:40]:
            out.append("   %-6s %s" % (r["id"], r["en"][:90]))
        out.append("")

    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", OUT)
    for k, v in cat.items():
        print("%-10s %d" % (k, len(v)))


if __name__ == "__main__":
    main()
