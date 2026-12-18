"""Repair the id-collision damage + finish the QA leftovers.

`table_ui` and `table_shorts` have independent id sequences, so a patch keyed on
id alone hit the wrong row four times.  Everything here is keyed on
(table, id) and the expected English is asserted before writing.
"""
import csv
import sys

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

# (table, id) -> (expected english prefix, new zh)
FIX = {
    ("table_ui", "196"): ("The Doom of Kavzar Part V", "卡夫扎的末日·第五部分"),
    ("table_shorts", "1853"): ("Warhammer: End times", "战锤：末世鼠疫（测试版）"),
    # rows damaged by the earlier id-keyed pass
    ("table_shorts", "40"): ("A Skaven bell", "斯卡文的钟可不是闹着玩的。"),
    ("table_shorts", "61"): ("A vote will soon", "因长时间不活跃，即将发起投票将你移出游戏。"),
    ("table_shorts", "134"): ("Aqshy Staff", "阿克夏法杖"),
    ("table_shorts", "196"): ("Back Yard", "后院"),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n, bad = 0, []
    for r in rows:
        key = (r["table"], r["id"])
        if key not in FIX:
            continue
        want, zh = FIX[key]
        if not r["en"].startswith(want):
            bad.append((key, r["en"][:40]))
            continue
        if r["zh"] != zh:
            r["zh"] = zh
            n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "table", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("repaired rows:", n)
    if bad:
        print("EN mismatch (not touched):", bad)
    return 0


if __name__ == "__main__":
    sys.exit(main())
