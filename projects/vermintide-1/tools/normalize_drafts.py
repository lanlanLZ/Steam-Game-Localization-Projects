"""Mechanical term normalisation for the ALI213 drafts.

The drafts are *reference only*: they were written in 2015, before VT2 defined
the official Chinese.  This pass only rewrites terms where VT2 (or our own
VCNFix correction) is unambiguous -- it does not touch sentence structure, so
the rows stay `draft` until a human pass rewrites them.

Order matters: longer/more specific patterns first.
"""
import csv
import sys

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

# (pattern, replacement) -- applied to zh of draft rows
TERMS = [
    # our VCNFix corrections win over VT2 official
    ("毒气掷弹手", "毒气掷弹鼠"),
    ("阴沟鼠", "阴沟奔行鼠"),
    ("次元火焰喷射器", "次元喷火鼠"),
    ("鼠特林机枪鼠", "机枪鼠"),
    ("超载", "过载"),
    ("光辉遗产", "光辉继承"),
    ("食腐动物", "拾荒者"),
    ("愤怒的巨魔", "胆汁巨魔"),
    ("同胞娜拉", "同族的娜拉"),
    ("完成一周活动", "完成每周活动"),
    ("葛林姆尼尔之冠军勇士", "葛林姆尼尔的勇士"),
    ("道途守护者", "道路守护者"),
    # VT2 official names
    ("雷纳德", "拉诺德"),
    ("尤贝斯雷克", "厄贝斯雷克"),
    ("乌伯斯莱克", "厄贝斯雷克"),
    ("光明巫师", "烈焰法师"),
    ("灰巫师", "灰袍法师"),
    ("爱索罗伦", "艾索洛伦"),
    ("埃斯莱", "艾斯瑞"),
    ("卡拉克·达尔", "卡拉克·达尔"),
    ("帝国学院", "帝国魔法学院"),
    ("格莱德", "林间"),
    ("葛林姆尼尔", "葛林姆尼尔"),
]

# whole-string fixes for very common short items (ALI213 got these wrong)
EXACT = {
    "巨著": "古籍",
    "魔法卷轴": "魔典",
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    changed = 0
    for r in rows:
        if r["status"] != "draft" or not r["zh"]:
            continue
        zh = r["zh"]
        new = EXACT.get(zh, zh)
        for a, b in TERMS:
            new = new.replace(a, b)
        if new != zh:
            r["zh"] = new
            changed += 1
            if not r["note"]:
                r["note"] = "terms normalised"
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "table", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("draft rows normalised:", changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
