"""Normalise enemy names to the agreed terms.

  Ratling gun  -> 机枪鼠      (VCNFix pair 4: 鼠特林机枪鼠 -> 机枪鼠)
  Packmaster / Hook-rat -> 鼠群大师 (VT2 official name for the creature)

The VCNFix table only lists the first; the second is a VT2-official term that
the patch does not touch, kept consistent with the user's decision.
"""
import csv
import sys

PATHS = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

REPL = [
    ("鼠特林机枪手", "机枪鼠"),
    ("鼠特林机枪", "机枪鼠"),
    ("鼠特林", "机枪鼠"),
    ("钩爪大师", "鼠群大师"),
    ("钩爪鼠", "鼠群大师"),
]


def main():
    for path in PATHS:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        n = 0
        for r in rows:
            if r["status"] not in ("ready", "draft") or not r["zh"]:
                continue
            zh = r["zh"]
            for a, b in REPL:
                if a in zh:
                    zh = zh.replace(a, b)
            if zh != r["zh"]:
                r["zh"] = zh
                n += 1
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(path, "rows updated", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
