"""Align Khazalid usage with VT2.

VT2 translates Khazalid in dialogue and keeps a transliteration only in the
"Introduction to Khazalid" lesson entries.  Our early dialogue pass mixed the
two, so this normalises every non-lesson row.

Lesson rows are recognised by 'Khazalid' in the English or 卡扎利德语入门 in the
Chinese; they keep 拉基/萨戈拉基/拉科格里/... untouched.
"""
import csv
import re
import sys

PATHS = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

REPL = [
    ("德伦格巴拉齐", "战友"),
    ("阿祖姆吉", "大块头"),
    ("格里姆吉", "蛮汉"),
    ("乌特尔吉", "木精灵"),
    ("拉科格里", "鼠巨魔"),
    ("乌姆加克", "低劣品"),
    ("拉基", "鼠人"),
    ("达维", "伙计"),
    ("扎林", "火女"),
    ("博加", "糟糕"),
]


def is_lesson(en, zh):
    return "Khazalid" in en or "卡扎利德语入门" in zh or "矮人语入门" in zh


def main():
    for path in PATHS:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        n = 0
        for r in rows:
            if r["status"] not in ("ready", "draft") or not r["zh"]:
                continue
            if is_lesson(r["en"], r["zh"]):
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
