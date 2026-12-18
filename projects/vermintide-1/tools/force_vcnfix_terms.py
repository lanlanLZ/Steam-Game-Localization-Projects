"""Force the VCNFix term corrections onto both corpora.

Only the 13 documented term pairs are touched, longest-first so that
'阴沟鼠' cannot corrupt '阴沟奔行鼠'.
"""
import csv
import re
import sys

LUA = r"__WORKSPACE__\vermintide2_cn\modsrc\VCNFix\scripts\mods\VCNFix\VCNFix_text.lua"
PATHS = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def main():
    s = open(LUA, encoding="utf-8", errors="replace").read()
    pairs = re.findall(r'from\s*=\s*"([^"]+)"\s*,\s*to\s*=\s*"([^"]+)"', s)
    pairs.sort(key=lambda p: -len(p[0]))
    print("pairs", len(pairs))

    for path in PATHS:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        n = 0
        for r in rows:
            if r["status"] not in ("ready", "draft") or not r["zh"]:
                continue
            zh = r["zh"]
            for a, b in pairs:
                if a in zh:
                    zh = zh.replace(a, b)
            if zh != r["zh"]:
                r["zh"] = zh
                n += 1
                note = r.get("note") or ""
                if "vcnfix" not in note:
                    r["note"] = (note + "; vcnfix term").strip("; ")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(path, "rows updated", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
