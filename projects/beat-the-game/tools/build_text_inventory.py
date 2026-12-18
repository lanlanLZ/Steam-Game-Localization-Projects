# -*- coding: utf-8 -*-
"""把 ui_text_level{2,3,4}.json 汇总成待翻译清单（英文串），输出 TSV。
判定：串里出现非 ASCII 字母 => 土耳其语（跳过）；否则视为英文。
用法: python build_text_inventory.py
"""
import os
import re
import json
import csv

BASE = r"__PROJECT_ROOT__\00_勘察"
SCENES = ["level2", "level3", "level4"]
NOISE = ("MaskableGraphic", "UnityEngine", "PlayMaker", "iTween")


def is_ascii_eng(s):
    if any(ord(c) > 127 for c in s):
        return False
    if not re.search(r"[A-Za-z]", s):
        return False
    if any(k in s for k in NOISE):
        return False
    return True


def main():
    rows = []
    for sc in SCENES:
        p = os.path.join(BASE, f"ui_text_{sc}.json")
        if not os.path.exists(p):
            continue
        for r in json.load(open(p, encoding="utf-8")):
            for s in r["strings"]:
                if not is_ascii_eng(s):
                    continue
                if not s.strip():
                    continue
                rows.append({"scene": sc, "class": r["class"], "pid": r["pid"],
                             "go": r["go"], "text": s})
    uniq = {}
    for r in rows:
        uniq.setdefault(r["text"], r)
    out = os.path.join(BASE, "text_inventory_eng.tsv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["scene", "class", "pid", "gameobject", "text"])
        for r in rows:
            w.writerow([r["scene"], r["class"], r["pid"], r["go"],
                        r["text"].replace("\n", "\\n")])
    print(f"components-with-eng {len({(r['pid']) for r in rows})}  rows {len(rows)}  unique {len(uniq)}")
    print("chars total (unique):", sum(len(t) for t in uniq))
    for t in list(uniq)[:15]:
        print("   ", t[:100].replace("\n", "\\n"))
    print("->", out)


if __name__ == "__main__":
    main()
