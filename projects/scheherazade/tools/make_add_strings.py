# -*- coding: utf-8 -*-
# 生成 strings_add.rpy：补漏的几条散字符串（角色名、动态对白）。
import codecs

PAIRS = [
    (u"Quick", u"快速"),
    (u"Rashad", u"拉沙德"),
    (u"Geoffrey", u"杰弗里"),
    (u"Professor, I promise you, that's not how Howard Carter worked, no matter what the textbook says.",
     u"教授，我向您保证，不管教科书上怎么写，霍华德·卡特根本不是这么干的。"),
    (u"Professor Hemsworth, I'm way ahead on the reading. Anything else you'd recommend?",
     u"赫姆斯沃思教授，我的阅读进度早就超前了。您还有什么推荐的吗？"),
]

def esc(s):
    return s.replace(u"\\", u"\\\\").replace(u'"', u'\\"')

out = [u"# -*- coding: utf-8 -*-", u"", u"translate chinese strings:", u""]
for old, new in PAIRS:
    out.append(u'    old "%s"' % esc(old))
    out.append(u'    new "%s"' % esc(new))
    out.append(u"")

p = r"__WORKSPACE__/scheherazade_cn/data/tl/strings_add.rpy"
codecs.open(p, "w", "utf-8").write(u"\n".join(out))
print("written", len(PAIRS), p)

