"""Fix the issues found by qa_translation.py.

Kept as-is (deliberately):
  * brand names stay latin (SSAO, DOLBY, WARHAMMER, Steam, OMUK, mbit/s);
  * Chinese numerals for "part 1/2/3" and "Chapter 14" read better than digits;
  * the two "unbalanced quotes" are correct: the English source itself only has
    the closing quote (the opening one was cut by the string-table extractor).
"""
import csv
import sys

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

FIX = {
    # mixed Khazalid / untranslated
    "918": "卡拉基·达马兹·斯伦德",
    "922": "卡拉基·斯伦德",
    # stray spaces inside Chinese
    "196": "卡夫扎的末日 第五部分",
    "197": "卡夫扎的末日，第一部分",
    "1652": "第二次内战，第二部分",
    "1853": "战锤：末世鼠疫 测试版",
    "300": "卡瓦洛克·哈格巴尼",
    "845": "在整个艾索洛伦，除了维多奇树之外，再也没有做弓箭更好的材料了。很少有工匠能把这种树干制成杀人的武器，但是掌握这种技术的……",
    # double spaces / template spacing
    "4": "%s丢弃了%i本古籍",
    "144": "继续吗？点击接受将重置所有进度，并晋升到下一个声望等级。",
    # one wording per concept
    "40": "制作人员",
    "61": "乘奥莱斯雅的马车逃离",
    "86": "格罗布赞卡·阿兹",
    "130": "普通",
    "134": "奥莱斯雅·皮梅诺娃",
    "155": "抵达奥莱斯雅的马车",
}

# sweep the remaining twin of each inconsistency
SWEEP = {
    "制作者名单": "制作人员",
    "坐奥莱斯雅的车离开": "乘奥莱斯雅的马车逃离",
    "格拉博兹卡 Az": "格罗布赞卡·阿兹",
    "正常": "普通",
    "奥莱斯雅·皮曼诺娃": "奥莱斯雅·皮梅诺娃",
    "抵达奥莱斯雅的货车": "抵达奥莱斯雅的马车",
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["status"] != "ready":
            continue
        zh = FIX.get(r["id"], r["zh"])
        for a, b in SWEEP.items():
            if zh == a:
                zh = b
        if zh != r["zh"]:
            r["zh"] = zh
            n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "table", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("fixed rows:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
