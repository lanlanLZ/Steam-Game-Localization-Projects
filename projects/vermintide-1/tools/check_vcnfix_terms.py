"""Verify that VCNFix term corrections are present in both corpora."""
import csv
import re
import sys

LUA = r"__WORKSPACE__\vermintide2_cn\modsrc\VCNFix\scripts\mods\VCNFix\VCNFix_text.lua"
PATHS = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def main():
    s = open(LUA, encoding="utf-8", errors="replace").read()
    pairs = re.findall(r'from\s*=\s*"([^"]+)"\s*,\s*to\s*=\s*"([^"]+)"', s)
    if not pairs:
        pairs = re.findall(r'\{\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\}', s)
    print("term pairs found:", len(pairs))

    for path in PATHS:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        zh = "\n".join(r["zh"] for r in rows if r["status"] in ("ready", "draft"))
        bad = []
        for a, b in pairs:
            if a in zh:
                bad.append((a, zh.count(a)))
        print(path, "rows", len(rows))
        if bad:
            for a, n in bad:
                print("   STILL PRESENT: %s x%d" % (a, n))
        else:
            print("   no outdated terms found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
