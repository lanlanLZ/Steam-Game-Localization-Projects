"""Close out the last QA findings.

Three groups:
  * 14 rows wrote a number as a Chinese numeral ("part 1" -> 第一部分).  The
    project rule is to keep Arabic digits, so the digit check stays meaningful.
  * one row carried a hard newline that the source does not have.
  * nine rows are technical strings (units, acronyms, legal notices) that must
    stay in Latin script.  They are recorded in NO_CHINESE_OK so qa_full stops
    flagging them, rather than being "translated" into nonsense.

Every edit is keyed on (file, id) with an English assertion because the UI and
dialogue tables have independent id sequences.
"""
import csv

UI = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"
DLG = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"

# (file, id, expected english prefix, new zh)
FIX = [
    (UI, "203", "Bardin, part 1", "巴丁，第1部分"),
    (UI, "204", "Bardin, part 2", "巴丁，第2部分"),
    (UI, "205", "Bardin, part 3", "巴丁，第3部分"),
    (UI, "933", "Kerillian, part 1", "凯瑞莲，第1部分"),
    (UI, "934", "Kerillian, part 2", "凯瑞莲，第2部分"),
    (UI, "1471", "Sienna Fuegonasus, part 2", "西耶娜·费格纳苏斯，第2部分"),
    (UI, "1472", "Sienna Fuegonasus, part 3", "西耶娜·费格纳苏斯，第3部分"),
    (UI, "1831", "Victor Saltzpyre, part 1", "维克多·萨尔茨皮雷，第1部分"),
    (UI, "1832", "Victor Saltzpyre, part 2", "维克多·萨尔茨皮雷，第2部分"),
    (UI, "1840", "Von Saponatheim Warehouse no. 3", "冯·萨波纳特海姆3号仓库"),
    (UI, "421", "Deus Sigmar, Chapter 14, Verse 31", "神西格玛书，第14章第31节"),
    (UI, "469", "Drachenfels Castle Floor 2", "德拉肯费尔斯城堡2层"),
    (UI, "801", "How to speak Khazalid", "如何说卡扎利德语——矮人语言，第1课"),
    (UI, "1672", "The game was unable to start a host",
     "游戏无法启动主机。你很可能开了2个游戏客户端。"),
    (DLG, "261", "A battle hood from the Hall of Tal Amere",
     "来自阿提尔维斯——艾索洛伦的凛冬王国——塔尔·阿梅雷大厅的一顶战斗兜帽。"
     "它精细的布料能让佩戴者保暖远超预期，这对凯瑞莲行走在常是寒冷敌意的人类土地上是个有用的特性。"),
]

# stays in Latin script on purpose
NO_CHINESE_OK = {
    "1mbit/s", "256kbit/s", "512kbit/s", "SSAO", "FXAA", "AlienFX", "Xbox One",
    "2015 AUTODESK, INC. ALL RIGHTS RESERVED.",
    "2015 BY UMBRA SOFTWARE LTD. WWW.UMBRASOFTWARE.COM.",
    "PIXELDIET AND THE PIXELDIET LOGO ARE TRADEMARKS OF PIXELDIET AB.",
    "DTS, THE SYMBOL, AND DTS PLUS THE SYMBOL TOGETHER ARE REGISTERED TRADEMARKS OF DTS, INC.",
    "WARHAMMER, THE GAME OF FANTASY BATTLES, THE TWIN-TAILED COMET LOGO, AND ALL ASSOCIATED LOGOS, "
    "ILLUSTRATIONS, IMAGES, NAMES, CREATURES, RACES, VEHICLES, LOCATIONS, WEAPONS, CHARACTERS, AND THE",
}


def main():
    by_file = {}
    for path, rid, en_prefix, zh in FIX:
        by_file.setdefault(path, []).append((rid, en_prefix, zh))

    for path, items in by_file.items():
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        n = 0
        for rid, en_prefix, zh in items:
            hit = 0
            for r in rows:
                if r["id"] == rid and r["status"] == "ready" and r["en"].startswith(en_prefix):
                    r["zh"] = zh
                    hit += 1
            if hit == 0:
                print("  !! no match", path, rid, en_prefix[:30])
            n += hit
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(path, "fixed", n)

    # record the deliberate Latin-script rows
    for path in (UI, DLG):
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        n = 0
        for r in rows:
            if r["status"] == "ready" and r["en"] in NO_CHINESE_OK and r["zh"] != r["en"]:
                r["zh"] = r["en"]
                r["note"] = "latin script by design"
                n += 1
            elif r["status"] == "ready" and r["en"] in NO_CHINESE_OK:
                r["note"] = "latin script by design"
        if n:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
        print(path, "latin-script rows aligned", n)


if __name__ == "__main__":
    main()
