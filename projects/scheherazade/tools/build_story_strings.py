# -*- coding: utf-8 -*-
# 生成故事名（Story X / X）的翻译表。
import codecs, glob, io

TL = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/tl/chinese/"
OUT = r"__WORKSPACE__/scheherazade_cn/data/tl/strings_story.rpy"

MAP = {
    u"Ahmose: The Adventure in New Orleans": u"阿摩斯：新奥尔良冒险",
    u"Ahmose: The Australian Adventure": u"阿摩斯：澳大利亚冒险",
    u"Ahmose: The Egyptian Adventure": u"阿摩斯：埃及冒险",
    u"Ahmose: The Indian Adventure": u"阿摩斯：印度冒险",
    u"Ahmose: The Kheper Conversations": u"阿摩斯：凯佩尔对谈",
    u"Ahmose: The Main Adventure": u"阿摩斯：主线冒险",
    u"Ahmose: The Peruvian Adventure": u"阿摩斯：秘鲁冒险",
    u"Ahmose: The Turkish Adventure": u"阿摩斯：土耳其冒险",
    u"Australia: The Blood and Art Adventure": u"澳大利亚：血与艺术冒险",
    u"Australia: The Main Adventure": u"澳大利亚：主线冒险",
    u"Australia: The Platypus Adventure": u"澳大利亚：鸭嘴兽冒险",
    u"Egypt: The Main Adventure": u"埃及：主线冒险",
    u"Egypt: The Royal Family Adventure": u"埃及：王室冒险",
    u"Felix: The Adventure in New Orleans": u"费利克斯：新奥尔良冒险",
    u"Felix: The Australian Adventure": u"费利克斯：澳大利亚冒险",
    u"Felix: The Egyptian Adventure": u"费利克斯：埃及冒险",
    u"Felix: The Indian Adventure": u"费利克斯：印度冒险",
    u"Felix: The Main Adventure": u"费利克斯：主线冒险",
    u"Felix: The Peruvian Adventure": u"费利克斯：秘鲁冒险",
    u"Felix: The Turkish Adventure": u"费利克斯：土耳其冒险",
    u"India: The Film Studies Adventure": u"印度：电影研究冒险",
    u"India: The Great Game Adventure": u"印度：大博弈冒险",
    u"India: The Main Adventure": u"印度：主线冒险",
    u"New Orleans: The Albino Alligator Adventure": u"新奥尔良：白化鳄鱼冒险",
    u"New Orleans: The Main Adventure": u"新奥尔良：主线冒险",
    u"New Orleans: The Quickfinger Adventure": u"新奥尔良：快手杰克冒险",
    u"Nigel: The Adventure in New Orleans": u"奈杰尔：新奥尔良冒险",
    u"Nigel: The Australian Adventure": u"奈杰尔：澳大利亚冒险",
    u"Nigel: The Egyptian Adventure": u"奈杰尔：埃及冒险",
    u"Nigel: The Indian Adventure": u"奈杰尔：印度冒险",
    u"Nigel: The Main Adventure": u"奈杰尔：主线冒险",
    u"Nigel: The Peruvian Adventure": u"奈杰尔：秘鲁冒险",
    u"Nigel: The Turkish Adventure": u"奈杰尔：土耳其冒险",
    u"Peru: The Main Adventure": u"秘鲁：主线冒险",
    u"Peru: The Stolen Scholar Adventure": u"秘鲁：被拐学者冒险",
    u"Roland: The Adventure in New Orleans": u"罗兰：新奥尔良冒险",
    u"Roland: The Australian Adventure": u"罗兰：澳大利亚冒险",
    u"Roland: The Egyptian Adventure": u"罗兰：埃及冒险",
    u"Roland: The Indian Adventure": u"罗兰：印度冒险",
    u"Roland: The Main Adventure": u"罗兰：主线冒险",
    u"Roland: The Peruvian Adventure": u"罗兰：秘鲁冒险",
    u"Roland: The Turkish Adventure": u"罗兰：土耳其冒险",
    u"Sterling: The Adventure in New Orleans": u"斯特林：新奥尔良冒险",
    u"Sterling: The Australian Adventure": u"斯特林：澳大利亚冒险",
    u"Sterling: The Big Decision": u"斯特林：重大抉择",
    u"Sterling: The Egyptian Adventure": u"斯特林：埃及冒险",
    u"Sterling: The Indian Adventure": u"斯特林：印度冒险",
    u"Sterling: The Main Adventure": u"斯特林：主线冒险",
    u"Sterling: The Peruvian Adventure": u"斯特林：秘鲁冒险",
    u"Sterling: The Turkish Adventure": u"斯特林：土耳其冒险",
    u"The Adventure Upstate": u"上州冒险",
    u"The Anna Adventure": u"安娜冒险",
    u"The Big Movie Star Adventure": u"大电影明星冒险",
    u"The Bigglesworth Adventure": u"比格尔斯沃思冒险",
    u"The Book from the Low Countries Adventure": u"低地之国来的书冒险",
    u"The Ebbets Field Frame-Up Adventure": u"埃贝茨球场陷害冒险",
    u"The Evelyn Adventure": u"伊芙琳冒险",
    u"The Golden Scarab Adventure": u"金圣甲虫冒险",
    u"The Library Adventure": u"图书馆冒险",
    u"The Serpent Empire Adventure": u"蛇之帝国冒险",
    u"The Third Eye Gang Adventure": u"第三只眼帮冒险",
    u"The Zul in New York Adventure": u"祖尔在纽约冒险",
    u"Turkey: The Main Adventure": u"土耳其：主线冒险",
    u"Turkey: Two Adventures Together": u"土耳其：两人的冒险",
    u"The Adventure Upstate": u"上州冒险",
    u"Egypt: The Royal Family Adventure": u"埃及：王室冒险",
}

olds = set()
for fn in glob.glob(TL + "*.rpy"):
    for line in codecs.open(fn, "r", "utf-8", "replace"):
        line = line.strip()
        if line.startswith(u'old "'):
            olds.add(line[5:-1])

lines = [u"# -*- coding: utf-8 -*-",
         u"# 剧情名（Story X）与单独出现的故事名。",
         u"",
         u"translate chinese strings:",
         u""]
n = 0
for en, zh in sorted(MAP.items()):
    for key in (u"Story " + en, en):
        if key in olds:
            continue
        olds.add(key)
        lines.append(u'    old "%s"' % key.replace(u'"', u'\\"'))
        lines.append(u'    new "%s"' % zh.replace(u'"', u'\\"'))
        n += 1
f = io.open(OUT, "wb")
f.write(u"\n".join(lines).encode("utf-8") + b"\n")
f.close()
print("pairs", n)
