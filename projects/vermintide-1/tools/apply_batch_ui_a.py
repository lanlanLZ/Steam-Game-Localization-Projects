"""Batch A of the VT1 translation: first 98 rows of the UI table.

Rules applied (agreed 2026-10-25):
  * VT2 official wording wins (厄贝斯雷克, 奥莱斯雅, 阿克夏, 艾索洛伦, 艾斯瑞,
    铁龙炮, 教练枪, 鼠巨魔, 风暴鼠 ...);
  * our own VCNFix corrections override VT2 where they conflict
    (毒气掷弹鼠 not 毒气掷弹手, 阴沟奔行鼠 not 阴沟鼠);
  * ALI213 was consulted for flavour only -- several of its lines are plainly
    wrong ("Apprentice Fencing Sword" -> "学徒避开击剑"), so nothing is copied;
  * placeholders (%s/%d/%i) and numbers are preserved verbatim.

Merges into _build/corpus/vt1_zh.csv (source=human, status=ready).
"""
import csv
import os
import re
import sys

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

T = {
    "1": "%s丢掉了一本魔典",
    "2": "%s丢掉了一本古籍",
    "5": "%s拾取了%i颗战利品骰子",
    "6": "“拉诺德的选民。幸运的化身。”",
    "7": "2006 - 2015 AUDIOKINETIC INC. 保留所有权利",
    "8": "值得一讲的故事 II",
    "9": "一枚印记，令持有者获得老练斥候般的迅捷身法。",
    "12": "第一幕",
    "13": "再添加%d件物品",
    "16": "怎么突然之间，这水就不能喝了。该死的鼠人。",
    "18": "学徒决斗剑",
    "19": "阿克夏长剑",
    "21": "古老的奥术能量在这根神秘的导管中震动。",
    "22": "艾斯瑞短弓",
    "23": "艾索洛伦是木精灵的家园。",
    "24": "攻击速度",
    "26": "巴丁",
    "27": "泛光",
    "28": "烈焰法师余烬法杖",
    "29": "抗弹",
    "30": "已取消",
    "31": "分类标题",
    "32": "角色美术与外包主管",
    "34": "氏族鼠/奴隶鼠击杀数",
    "35": "陶管帽",
    "36": "合作",
    "37": "教练枪",
    "38": "彗星帽",
    "40": "制作人员",
    "41": "下蹲",
    "42": "匕首",
    "43": "达尔·格里马祖尔",
    "44": "设计主管",
    "48": "完成",
    "49": "铁龙炮",
    "51": "德拉卡·巴拉格",
    "52": "德拉卡·斯伦迪",
    "53": "杜鲁克·斯伦德",
    "54": "接地符文（普通攻击）",
    "55": "简单",
    "56": "白鹭羽骑士",
    "57": "恩德林·阿兹·昂·卡林",
    "60": "离开会话时出错",
    "61": "乘奥莱斯雅的马车逃离",
    "66": "经验",
    "70": "信念与狂怒十字弓",
    "71": "决斗剑",
    "72": "燃烧之剑",
    "73": "凸缘钉头锤",
    "74": "闪焰烈火剑",
    "75": "弗卢根海姆路",
    "77": "游戏模式",
    "78": "手柄设置",
    "79": "手柄缩放灵敏度",
    "80": "加拉兹·斯伦德",
    "81": "林间队长之刃",
    "82": "微光碎片",
    "83": "鼠人露出丑恶嘴脸的地方，就是我们要去的地方。",
    "84": "已收集的粮袋",
    "85": "手雷不多，但对付成群的斯卡文鼠人极为有效！",
    "86": "格罗布赞卡·阿兹",
    "87": "格罗布赞卡·阿兹·昂·卡林",
    "88": "格龙·格伦德",
    "89": "群体治疗",
    "90": "霰弹枪",
    "92": "赤铁矿",
    "93": "厄贝斯雷克史",
    "94": "历史：危机时代",
    "95": "坚守",
    "96": "希望你受得了高处，因为你要上城墙了。",
    "97": "我喜欢爆炸——那让我高兴。可我们的火药不多了。",
    "98": "物品栏",
    "100": "帝国魔法学院",
    "101": "炼狱烬笼法杖",
    "103": "卡扎利德语入门·第32课 | 罗尔卡兹 = 非正式的吼叫比赛",
    "104": "卡扎利德语入门·第33课 | 文格林 = 复仇",
    "105": "猎人大街",
    "106": "加入",
    "107": "加入游戏",
    "108": "初级动画师",
    "109": "卡拉克·弗拉格·格伦德罗基",
    "110": "卡拉基·德雷克马卡兹",
    "111": "卡扎克德雷基·斯伦德",
    "112": "按键设置",
    "114": "地点、武器、角色及其独特形象均属",
    "115": "灯光与特效技术总监",
    "117": "主厅",
    "118": "镇守城墙",
    "120": "地图快捷键",
    "124": "任务失败",
    "125": "莫莱海格",
    "126": "莫格林·达马兹·斯伦德",
    "129": "夜行者的圆柱盒",
    "130": "普通",
    "133": "古老废墟",
    "134": "奥莱斯雅·皮梅诺娃",
    "135": "PU：高 CPU：低",
    "136": "第四部分",
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    problems = []
    for r in rows:
        if r["id"] in T and r["table"] == "table_ui":
            zh = T[r["id"]]
            ph_en = re.findall(r"%(?:[sdif]|%)", r["en"])
            ph_zh = re.findall(r"%(?:[sdif]|%)", zh)
            if sorted(ph_en) != sorted(ph_zh):
                problems.append((r["id"], "placeholder", r["en"], zh))
            r["zh"] = zh
            r["source"] = "human"
            r["status"] = "ready"
            r["note"] = ""
            n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "table", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("applied %d rows" % n)
    if problems:
        print("placeholder problems:")
        for p in problems:
            print("  ", p)
    else:
        print("all placeholders preserved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
