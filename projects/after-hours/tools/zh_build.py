# -*- coding: utf-8 -*-
"""Build a_zh_done.json: plan A' conservative pilot.

Scope: translate flat second-person narration only.
Keep verbatim (zh = en): backer credits (#-terminated name lists), the
Chatlog terminal UI text, and the three password-token strings.
"""
import json
import re
import sys

SRC = r"__WORKSPACE__\a_zh_todo.json"
OUT = r"__WORKSPACE__\a_zh_done.json"

CR = "\r\n"

# ---------------------------------------------------------------- translations
# key = id, value = full zh string (same \r\n layout as the source line blocks)
ZH = {
    113: "你觉得自己压根就不该醒来，还是呼呼大睡时的人生更合心意。" + CR
         + "你闭上小小的眼睛，重新睡去。",
    115: "你环顾四周。一面镜子，一扇窗。" + CR
         + "真不错！" + CR
         + "你注意到房间尽头有扇门，门本来就该立在那儿。" + CR
         + "房里堆满了纸箱。",
    119: "你又在地板上睡着了。反正谁在乎你是谁、身在何处？" + CR
         + "梦里你是一艘正在下沉的船的船长。海水灌满你的肺，你无法呼吸。你死了。哎呀。" + CR
         + CR
         + "游戏结束。" + CR
         + CR + CR + CR
         + "按重开键重新开始" + CR
         + "按退出键退出",
    122: "拿走它，回公共舱问问这是谁的" + CR
         + "顺便问问你能不能吃。",
    123: "你打量镜中的自己。" + CR
         + "你是个年轻的人类。你问自己：你是谁，又为什么让自己胖成这样。",
    124: "黑色，缀满圆点。你望向窗外时，脑中冒出的就是这个。" + CR
         + "几秒后你才意识到，自己一定是在外太空！好可怕！",
    126: "问问船员，有没有人把你打晕。",
    130: "去走廊走走，探索这艘飞船。",
    131: "比划一段小舞，试着让人听懂。",
    136: "你比划了一小段舞。船员们为你鼓掌。" + CR
         + "还不赖！埃克斯也比划着回应。她指指自己，再把手停在腰的高度。",
    137: "你猜埃克斯想聊童年。你朝她哼了一声，走开了。" + CR
         + "你走向一条走廊。",
    138: "你猜埃克斯想聊聊她的孩子。你试着问她。",
    139: "你没时间玩猜谜游戏。你决定继续探索飞船，走向走廊。",
    143: "哼，孩子不急。你要找到打你的人！你离开了房间",
    144: "寝舱里空荡荡的，乱作一团。椅子上挂着浴袍和毛巾。",
    147: "转身走回走廊。",
    155: "你在浴室里。味儿有点冲。",
    157: "离开浴室，回到走廊。",
    158: "你到了餐厅。看见残羹剩饭，你的肚子咕咕叫。",
    159: "你吃掉桌上找到的一包开过的薯片。",
    161: "你转回走廊。这里没有能帮你找到犯人的东西。",
    162: "妈的，这薯片真够怪的！它们压根不像薯片。更像长白点的红蘑菇。" + CR
         + "太奇怪了。味道也不好。吃了几口，你倒在地上，慢慢消散。" + CR
         + "你对自己那渺小又珍贵的一生还挺满意。" + CR
         + CR + CR
         + "游戏结束。" + CR
         + CR + CR + CR
         + "按重开键重新开始" + CR
         + "按退出键退出",
    165: "你打开冰箱。里面只有一颗发光的牛油果。",
    166: "拿走它，回公共舱问问这是谁的" + CR
         + "顺便问问你能不能吃它。",
    167: "你揣着牛油果回到公共舱。它发着光，还像脉搏一样跳动。" + CR
         + "你正要开口问，到底是哪个白痴把牛油果带上了飞船，却注意到储藏室门口站着一个小巴若拉。" + CR
         + "那到底是谁？" + CR
         + "他用担忧的眼神看着你，你感觉牛油果变暖了。",
    169: "你穿上浴袍，把毛巾搭在肩上。穿戴好之后，你注意到你拿走东西的地方，又出现了一件一模一样的浴袍和一模一样的毛巾。" + CR
         + "真聪明！",
    170: "走回寝舱中间。",
    171: "你睡着了。大脑切到自动驾驶，让你的脑溢血尽情生长。" + CR
         + "做了二十分钟噩梦之后，你在睡眠中离世。" + CR
         + CR + CR
         + "游戏结束。" + CR
         + CR + CR + CR
         + "按重开键重新开始" + CR
         + "按退出键退出",
    172: "你探索着脏兮兮的浴室。你真希望这艘飞船上的打扫工作不归你管。",
    175: "你接下寻找埃克斯孩子的挑战！太刺激了！",
    177: "你才不管那小鬼。找到孩子也帮不了你找出打你的人。",
    183: "你站在走廊里。想去哪里？",
    184: "你站在餐厅里。真希望那小鬼不在这里。" + CR
         + "看见残羹剩饭，你的肚子咕咕作响。",
    185: "你吃掉餐桌上找到的一包开过的薯片。",
    186: "你回到走廊。这里没有能帮你抓住犯人的东西。",
    200: "你在隔间里发现一台笔记本！你试着登录，一无所获。",
    202: "你离开电脑，也离开隔间。",
    205: "你拿走电脑。但愿这不会影响你的业力。",
    206: "去公共舱打探密码。",
    212: "你打开马桶盖减轻压力。马桶深处，你看见一条小小的金鱼！太神奇了！" + CR
         + "你把它拿起来，放进口袋。" + CR
         + "你乐颠颠地跑回公共舱，给大家看你找到的东西。" + CR
         + "在那里，你看见一个小巴若拉孩子！他站在通往储藏室的门旁，用担忧的眼神看着你。" + CR
         + "鱼在你的口袋里游来游去。",
    217: "你拿起电脑，返回公共舱",
    220: "你想登录电脑，但需要一个密码。",
    223: "你抱着电脑走向公共舱。" + CR
         + "储藏室的门框里站着一个小巴若拉。他刚才还不在这里。" + CR
         + "他担忧地看着你。",
    224: "你走到小孩身边，想和他说话。",
    231: "原谅他了，这小混蛋。吃掉你在马桶里发现的鱼。",
    235: "好啊，那就玩电脑游戏吧。",
    236: "原谅他了，这小混蛋。去盘问船员吧。",
    244: "你看着船员们，想着该盘问谁。" + CR
         + "最好跳过埃克斯，因为你听不懂她的话。" + CR
         + "电脑就在你手里，你想问谁？",
    248: "你看着船员们，想着该盘问谁。" + CR
         + "最好跳过埃克斯，因为你听不懂她的话。" + CR
         + "你口袋里有条鱼，你想问谁？",
    249: "你看着船员们，想着该盘问谁。" + CR
         + "最好跳过埃克斯，因为你听不懂她的话。" + CR
         + "你手里拿着牛油果，你想问谁？",
    250: "达戈巴星的小绿生物曾说过" + CR
         + CR
         + "仇恨通向痛苦。" + CR
         + CR
         + "你的仇恨如此巨大，不只通向痛苦，还径直通向纯粹的死亡。" + CR
         + CR + CR + CR
         + "游戏结束。" + CR
         + CR + CR + CR
         + "按重开键重新开始" + CR
         + "按退出键退出",
    251: "你把牛油果连皮一股脑塞进喉咙。" + CR
         + "那根本不是牛油果。尖刺从你喉咙里射出来，你倒地身亡。" + CR
         + "这事比你想象的还糟。" + CR
         + CR + CR + CR
         + "游戏结束。" + CR
         + CR + CR + CR
         + "按重开键重新开始" + CR
         + "按退出键退出",
    252: "你把鱼放进嘴里，咬了下去。鱼也回咬了你一口。" + CR
         + "不幸的是，它比你擅长得多。" + CR
         + "你成了马桶鱼的食物。" + CR
         + CR + CR
         + "游戏结束。" + CR
         + CR + CR + CR
         + "按重开键重新开始" + CR
         + "按退出键退出",
    264: "你问亨利那吉他的事。他说想和你在储藏室谈谈。",
    310: "你抱着吉他坐到床上，手指按上和弦，开口唱了起来。" + CR
         + CR
         + "来吧小伙伴，照我说的做" + CR
         + "邦纳走在前面，为我们带路" + CR
         + "我或许不认得北方" + CR
         + "但我们总会抵达" + CR
         + "等亨利的电脑为我们打开门" + CR
         + "透过窗户能看见第二个火星" + CR
         + "别怕漆黑的太空，那里群星闪亮" + CR
         + "别怕加尔特和埃克斯，不必有疑虑" + CR
         + "来吧小伙伴，真相很快就会揭晓",
}

# ids kept in English on purpose (plan A': not narration / must stay as-is)
KEEP = {
    225, 227, 253,          # password tokens the player must type / read
    358,                    # Chatlog terminal UI copy
    722,                    # credits header
    729, 730, 731, 732, 733, 734, 735, 736, 737, 738, 739, 740, 741,
    742, 743, 744, 745, 746, 747, 748, 751, 752, 753, 754, 755, 756, 757,
}

LATIN = re.compile(r"[A-Za-z0-9]")
PUNCT_BAD = re.compile(r"[\"'\[\]{}<>*_`|~]")


def main():
    src = json.load(open(SRC, encoding="utf-8"))
    ids = [e["id"] for e in src]
    errors = []

    if set(ZH) & KEEP:
        errors.append("id both translated and kept: %s" % sorted(set(ZH) & KEEP))
    missing = [i for i in ids if i not in ZH and i not in KEEP]
    if missing:
        errors.append("id uncovered: %s" % missing)

    out = []
    for e in src:
        i, en = e["id"], e["en"]
        zh = ZH[i] if i in ZH else en
        out.append({"id": i, "en": en, "zh": zh})

        nb = len(zh.encode("utf-8"))
        if nb > e["bytes"]:
            errors.append("OVER id=%d zh=%dB en=%dB (%+d) chars=%d"
                          % (i, nb, e["bytes"], nb - e["bytes"], len(zh)))
        if zh.count(CR) != en.count(CR):
            errors.append("NL id=%d zh=%d en=%d" % (i, zh.count(CR), en.count(CR)))
        if i in ZH:
            if LATIN.search(zh):
                errors.append("LATIN id=%d %r" % (i, LATIN.findall(zh)))
            if PUNCT_BAD.search(zh):
                errors.append("PUNCT id=%d %r" % (i, PUNCT_BAD.findall(zh)))
            if "  " in zh:
                errors.append("DBLSPACE id=%d" % i)

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    print("entries: %d (translated %d / kept-english %d)"
          % (len(out), len(ZH), len(out) - len(ZH)))
    print("ids match source:", [o["id"] for o in out] == ids)
    print("byte violations:", sum(1 for x in errors if x.startswith("OVER")))
    print("newline violations:", sum(1 for x in errors if x.startswith("NL")))
    print("latin violations (translated):", sum(1 for x in errors if x.startswith("LATIN")))
    print()
    for x in errors:
        print("!!", x)
    print("ALL CLEAN" if not errors else "ERRORS: %d" % len(errors))

    zh_all = {o["id"]: o["zh"] for o in out}
    lens = sorted(((len(z), i) for i, z in zh_all.items()), reverse=True)
    print("longest : id=%d %d chars" % (lens[0][1], lens[0][0]))
    print("shortest: id=%d %d chars" % (lens[-1][1], lens[-1][0]))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
