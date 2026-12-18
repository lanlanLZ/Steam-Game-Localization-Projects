"""Two rows used Arabic digits where the source spells the number out.

The digit check compares digit groups between source and translation, and
"nine Flintlock Pistols" / "almost three hundred years" contain none.  Turning
them back into Chinese numerals keeps the check meaningful instead of
special-casing it.
"""
import csv

CSV = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"

FIX = {
    "770": "虽然旧世界是个危险无处不在的地方，但没多少居民会考虑在身上绑九把燧发手枪到处走。"
           "能依然行动迅捷、像精密杀戮机器一样作战的就更少。维克多·萨尔茨皮雷就是能做到而且确实这么做的人。",
    "6335": "失落于烈焰学院近三百年，厄贝斯雷克大概是最没人想到四支“世界燃烧者”法杖会出现的地方。"
            "归还者可得相当奖赏，但在金钱收益与借这样一柄强力法杖乘阿克夏之风高飞之间，西耶娜永远选后者。",
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["id"] in FIX:
            r["zh"] = FIX[r["id"]]
            n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("fixed", n)


if __name__ == "__main__":
    main()
