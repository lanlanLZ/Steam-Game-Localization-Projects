"""Write the 28-item number review table."""
import csv
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
OUT = ROOT / "review"

ROWS = [
    (1, "Trial by Plague III: Grail Knight", "瘟疫审判3：圣杯骑士", "误报", "罗马数字", "III = 3，正确", ""),
    (2, "Trial by Plague IV: Grail Knight", "瘟疫审判4：圣杯骑士", "误报", "罗马数字", "IV = 4，正确", ""),
    (3, "Use the Bretonnian Longsword to riposte a monster three times ...", "使用巴托尼亚长剑回击怪物3次，并且扮演圣杯骑士无伤击杀它。", "误报", "数词", "three = 3，正确", ""),
    (4, "Trial by Plague I: Grail Knight", "瘟疫审判1：圣杯骑士", "误报", "罗马数字", "I = 1，正确", ""),
    (5, "Complete Act 2 without failing a mission ...", "扮演圣杯骑士以传奇或以上难度完成第二幕。", "误报", "序数词", "第二幕 = Act 2，正确", ""),
    (6, "Trial by Plague II: Grail Knight", "瘟疫审判2：圣杯骑士", "误报", "罗马数字", "II = 2，正确", ""),
    (7, "Have you notice how Azumgi keeps speaking of himself in the 3rd person?", "你注意到大块头会用第三人称称呼自己了吗？……", "误报", "序数词", "第三人称 = 3rd person，正确", ""),
    (8, "Complete Act 1 without failing a mission ...", "扮演圣杯骑士以传奇或以上难度完成第一幕。", "误报", "序数词", "第一幕 = Act 1，正确", ""),
    (9, "Quest Season 3", "第三季任务", "误报", "序数词", "第三季 = Season 3，正确", ""),
    (10, "Complete Act 3 without failing a mission ...", "扮演圣杯骑士以传奇或以上难度完成第三幕。", "误报", "序数词", "第三幕 = Act 3，正确", ""),
    (11, "Raiment of the True King (Unverified)", "给你最喜欢的英雄穿上经验丰富的旅者服饰……", "配对错误", "低置信表", "该表（0x130411）中英顺序不一致，非翻译问题", "已从审计中剔除"),
    (12, "Protect thyself from the fell winds of winter. The Frost-Guard Collection contains 10 cosmetics ...", "尽管乍一看，克鲁泊尔似乎不太可能……", "配对错误", "低置信表", "同上（0x129a2a）", "已剔除"),
    (13, "Wanderers in the Wild Collection", "保护自己免造冬日寒风的侵袭。御霜系列包含10款装饰品……", "配对错误", "低置信表", "同上", "已剔除"),
    (14, "Clad your favorite hero in the garb of a seasoned traveller ...", "阿特维斯寒霜大师", "配对错误", "低置信表", "同上", "已剔除"),
    (15, "Heal for a grand total of 2,000 health.", "恢复总计2000生命值。", "误报", "千分位", "2,000 = 2000", ""),
    (16, "An animated portrait frame (usable on all careers)", "1 个动态头像框（适用于所有职业）", "误报", "量词补充", "译文补了“1 个”，不算错", ""),
    (17, "Have the Thorn Wall soak 1,000 attacks from enemies.", "使用荆棘之墙吸收1000次敌人的攻击。", "误报", "千分位", "1,000 = 1000", ""),
    (18, "As Sister of the Thorn deal Bleed damage 2,000 times.", "使用荆棘姐刺妹造成2000次流血伤害。", "误报", "千分位（但有错字）", "数字无误；但“荆棘姐刺妹”是错字，应为“荆棘姐妹”", "另记：错字"),
    (19, "Have three specials lifted by the Deepwood Staff's Curse of Anraheir at the same time.", "使用安拉海尔的深林法杖同时击飞3名特殊敌人。", "误报", "数词", "three = 3", ""),
    (20, "Grab yourself a new set of armour and honour the Unsung Heroes ... contains 10 premium cosmetics ...", "真正的狂信徒碰到了一道哑谜……", "配对错误", "低置信表", "同上（0x318b6a）", "已剔除"),
    (21, "Back to Ubersreik send the players back to Warhammer: End Times - Vermintide with 3 remastered Ubersreik levels. ...", "重返厄贝斯雷克将给玩家们带来全新重置的3个末世鼠疫1中的厄贝斯雷克关卡。……", "误报", "标题里的 2", "中文多出的数字来自“末世鼠疫2”", ""),
    (22, "Five Hundred Secret Words", "500个秘密词语", "误报", "数词", "Five Hundred = 500", ""),
    (23, "Season 1", "第一季", "误报", "序数词", "第一季 = Season 1", ""),
    (24, "...yes, yes, yes, we're all going to die. But everyone dies, darlings!", "……对对对，我们都会死的。但是众生皆有一死啊，亲爱的们1", "真错", "错字", "句末“1”应为“！”", "……亲爱的们！"),
    (25, "Heroes unlock a talent point on levels 5, 10, 15, 20 and 25.", "英雄们在升到5级、10级、15级以及20级时，将会解锁天赋点。", "真错", "漏数字", "漏掉 25 级", "英雄们在升到5级、10级、15级、20级以及25级时解锁天赋点。天赋可在要塞进行变更。"),
    (26, "Every five levels, up until level 30 ... {#color(255, 193, 91)}Hero{#reset()} ...", "30级之前每提升5级，{#color(255, 193, 91)}英雄{#reset()}……", "误报", "颜色码", "额外数字来自“每提升5级”，正确", ""),
    (27, "The man-things will smell you from a hundred tail-lengths away.", "人类玩意儿能从100条尾巴之外闻到你的味道。", "误报（但有误译）", "数词", "a hundred = 100；但 tail-lengths 译成“条尾巴”不对，应为“尾巴长度/身位”", "另记：误译"),
    (28, "Game will end when the timer reaches 0.", "当计时器归零时，游戏将结束。", "误报", "意译", "归零 = 0，正确", ""),
]

with (OUT / "number_mismatch_review.csv").open("w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "en", "zh", "verdict", "kind", "note", "fix"])
    for r in ROWS:
        w.writerow(r)

from collections import Counter
c = Counter(r[3] for r in ROWS)
print("verdicts:", dict(c))
