"""Re-apply the VCNFix-corrected VT2 reference to everything sourced from VT2.

Two defects this fixes:
  * the dialogue corpus was filled from the raw en_zh.csv, so the 162 string
    corrections and 13 term replacements of our own VCNFix patch were missing;
  * some en_zh.csv rows carry the English text in the zh column (untranslated),
    and those were imported as if they were translations.

Rows whose corrected Chinese is empty fall back to status=todo.
"""
import csv
import re
import sys

REF = r"__WORKSPACE__\_build\corpus\vt2_ref.csv"
DLG = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"
UI = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"


def norm(s):
    s = (s or "").lower()
    s = re.sub(r"%[sdif]|%\.\d+f", " ", s)
    s = re.sub(r"[^0-9a-z ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def load_ref():
    ref = {}
    for r in csv.DictReader(open(REF, encoding="utf-8")):
        k = norm(r["en"])
        if k and k not in ref:
            ref[k] = (r["zh_official"] or "", r["zh_corrected"] or "")
    return ref


def is_en(s):
    return bool(s) and not re.search(r"[\u4e00-\u9fff]", s)


def main():
    ref = load_ref()
    total = 0

    for path, key in ((DLG, "vt2"), (UI, "vt2")):
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        fixed = retodo = 0
        for r in rows:
            if r["source"] != "vt2":
                continue
            k = norm(r["en"])
            if k not in ref:
                continue
            official, corrected = ref[k]
            if is_en(corrected) or (is_en(corrected) and not official):
                r["zh"] = ""
                r["status"] = "todo"
                retodo += 1
            elif corrected != r["zh"]:
                r["zh"] = corrected
                fixed += 1
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(path, "corrected", fixed, "moved to todo", retodo)
        total += fixed

    # any remaining row whose Chinese equals the English is suspicious
    for path in (DLG, UI):
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        bad = [r for r in rows if r["status"] == "ready" and is_en(r["zh"])]
        print(path, "ready rows without Chinese:", len(bad))
        for r in bad[:5]:
            print("   ", r["id"], r["en"][:50])
    return 0


if __name__ == "__main__":
    sys.exit(main())
