"""Apply a batch of rewrites for the ALI213 `draft` rows.

Same validation as batch_apply.py, but it accepts rows in `draft` status and
promotes them to `ready` once rewritten.  ALI213 text is never kept as-is: every
row is re-translated, because its errors are systematic ("saved" -> 保存,
"rescued" -> 被拯救, Grimoire -> 魔法书).
"""
import csv
import re
import sys

CSV = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"
LUA = r"__WORKSPACE__\vermintide2_cn\modsrc\VCNFix\scripts\mods\VCNFix\VCNFix_text.lua"

PH = re.compile(r"%(?:\d+\$)?[-+ 0#]*\d*(?:\.\d+)?[diouxXeEfFgGcs%]")

EXTRA = [
    ("鼠特林机枪手", "机枪鼠"), ("鼠特林机枪", "机枪鼠"), ("鼠特林", "机枪鼠"),
    ("钩爪大师", "鼠群大师"), ("钩爪鼠", "鼠群大师"),
]


def numbers(s):
    return sorted(re.findall(r"\d+", s or ""))


def load_terms():
    s = open(LUA, encoding="utf-8", errors="replace").read()
    pairs = re.findall(r'from\s*=\s*"([^"]+)"\s*,\s*to\s*=\s*"([^"]+)"', s)
    pairs.sort(key=lambda p: -len(p[0]))
    return pairs


def main(T, SKIP=()):
    pairs = load_terms()
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = ns = 0
    problems = []
    for r in rows:
        if r["id"] in T and r["status"] == "draft":
            zh = T[r["id"]]
            for a, b in pairs:
                zh = zh.replace(a, b)
            for a, b in EXTRA:
                zh = zh.replace(a, b)
            en = r["en"]
            if PH.findall(en) != PH.findall(zh):
                problems.append((r["id"], "placeholder", en[:50], zh[:50]))
            if numbers(en) != numbers(zh):
                problems.append((r["id"], "numbers", en[:50], zh[:50]))
            if en.count("\n") != zh.count("\n"):
                problems.append((r["id"], "newlines", en[:50], zh[:50]))
            if not re.search(r"[\u4e00-\u9fff]", zh):
                problems.append((r["id"], "no-chinese", en[:50], zh[:50]))
            r["zh"] = zh
            r["source"] = "human"
            r["status"] = "ready"
            r["note"] = "ali213 replaced"
            n += 1
        elif r["id"] in SKIP and r["status"] == "draft":
            r["status"] = "skip"
            r["note"] = "extraction fragment"
            ns += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("rewritten", n, "skipped", ns)
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  ", p)
    else:
        print("all checks passed")
    return 0


if __name__ == "__main__":
    from apply_draft_d1 import T, SKIP
    sys.exit(main(T, SKIP))
