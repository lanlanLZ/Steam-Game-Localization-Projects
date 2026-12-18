"""Unify the four UI keys that carried two different Chinese renderings.

A dictionary maps one English key to exactly one string, so duplicates with
different text are a real defect: whichever row lands last wins silently.

Note: ids are NOT unique in this CSV (several source tables were merged), so the
fix is keyed on the English text, which is what the dictionary looks up.
"""
import collections
import csv

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

FIX = {
    "Escape With Olesya's Wagon": "坐奥莱斯雅的车离开",
    "Grobzankar Az": "格拉博兹卡·阿兹",
    "Normal": "普通",
    "Olesya Pimenova": "奥莱斯雅·皮曼诺娃",
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    changed = 0
    for r in rows:
        if r["status"] == "ready" and r["en"] in FIX and r["zh"] != FIX[r["en"]]:
            r["zh"] = FIX[r["en"]]
            changed += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("rows changed", changed)

    d = collections.defaultdict(set)
    for r in rows:
        if r["status"] == "ready":
            d[r["en"]].add(r["zh"])
    bad = {k: v for k, v in d.items() if len(v) > 1}
    print("remaining conflicting keys:", len(bad))


if __name__ == "__main__":
    main()
