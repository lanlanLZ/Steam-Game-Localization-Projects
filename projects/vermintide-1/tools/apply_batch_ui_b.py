"""Batch B: the rest of the UI table (82 rows).

Some entries are fragments rather than full strings ("akk Az Un Karin",
"art III", "lame Beam"): the string-table extractor split at a common prefix.
They are translated for completeness but flagged `fragment` so the QA pass can
re-check them against the table they came from.
"""
import csv
import re
import sys

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

T = {
    "137": "普法尔茨火绳枪",
    "138": "拾取木桶。",
    "139": "燃烧穿甲弩矢",
    "140": "药水是一种魔法液体，与寻常的治疗药剂不同。",
    "141": "舒缓草药袋",
    "142": "安神叶袋",
    "143": "按 [X] 查看你的英雄。",
    "145": "制作人",
    "146": "制作助理",
    "147": "制作主管",
    "148": "序章区域",
    "149": "代理",
    "152": "稀有单位",
    "155": "抵达奥莱斯雅的马车",
    "156": "抵达马车",
    "157": "抵达马车",
    "158": "真实感",
    "159": "录音工程师",
    "160": "回春（蓄力攻击）",
    "162": "赖克瓦尔德",
    "164": "此武器的装填速度加快%.1f%%。",
    "166": "结果",
    "167": "鲁因战锤",
    "168": "尚有改进余地",
    "169": "罗尔卡兹",
    "173": "SSAO",
    "178": "正在寻找玩家……",
    "179": "西耶娜",
    "180": "西格玛",
    "181": "沉默是金",
    "182": "莎莉亚修女",
    "183": "皮肤着色",
    "184": "碎颅者",
    "185": "走私者小径",
    "186": "特殊单位",
    "189": "正在启动主持的游戏……",
    "190": "施托姆多夫",
    "191": "横扫攻击对多个敌人有效。",
    "193": "塔尔·多瓦尔战刃",
    "195": "烈焰法师的故事",
    "196": "卡夫扎的末日 第五部分",
    "197": "卡夫扎的末日 第一部分",
    "198": "大门",
    "199": "毁灭之力",
    "200": "斯卡文鼠人",
    "201": "地下帝国",
    "202": "厄贝斯雷克之战已经打赢，但战争才刚刚开始。",
    "203": "与你一同游戏的玩家",
    "204": "这下糟了。我们得警告所有人。",
    "206": "总经验",
    "210": "双生塔尔·埃斯特之刃",
    "211": "厄贝斯雷克，第三幕",
    "213": "已装备的独特特性",
    "215": "胜利",
    "216": "语音",
    "218": "守望者瞭望台",
    "219": "警告！",
    "221": "要是保不住水源，我们就打不下去了。",
    "222": "水井哨站",
    "223": "命中敌人时，有%.1f%%的几率将其击退。",
    "224": "白盒_ai",
    "225": "凯瑞莲为何行走于人类之地？木精灵很少离开艾索洛伦。",
    "226": "使用治疗物品",
    "228": "法师法杖",
    "230": "你受伤了。去找一件治疗物品。",
    "231": "你已力竭，无法推击或格挡。",
    "233": "赞里尔·格伦德罗基",
    "235": "支援仓库",
    "236": "阿兹·昂·卡林",
    "238": "第三幕",
    "239": "那次进攻只是一次尝试，是未来之事的预兆。",
    "241": "德雷克马卡兹",
    "248": "野木毒怨",
    "250": "火焰光束",
    "251": "炽烈淬火剑",
    "252": "警示镇民守卫",
    "254": "雷铳",
    "255": "开启/关闭：语音通话需按键说话",
    "256": "远古盟友",
    "257": "奖励骰",
    "261": "拾取爆炸木桶",
    "262": "开始游戏",
}

FRAGMENTS = {"235", "236", "238", "239", "241", "248", "250", "251", "252", "254",
             "255", "256", "257", "261", "262"}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    bad = []
    for r in rows:
        if r["id"] in T and r["table"] == "table_ui":
            zh = T[r["id"]]
            pe = re.findall(r"%(?:[sdif]|%)", r["en"])
            pz = re.findall(r"%(?:[sdif]|%)", zh)
            if sorted(pe) != sorted(pz):
                bad.append((r["id"], r["en"], zh))
            r["zh"] = zh
            r["source"] = "human"
            r["status"] = "ready"
            r["note"] = "fragment" if r["id"] in FRAGMENTS else ""
            n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "table", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("applied %d rows" % n)
    print("placeholder mismatches:", bad if bad else "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
