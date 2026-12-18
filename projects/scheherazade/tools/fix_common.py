# -*- coding: utf-8 -*-
# 把 common.rpy 里“new 与 old 相同”的常见 UI 词条替换成中文。
import codecs, io, re

P = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/tl/chinese/common.rpy"

M = {
    u"%b %d, %H:%M": u"%m月%d日 %H:%M",
    u"Fullscreen": u"全屏",
    u"Quick save complete.": u"快速存档完成。",
    u"Skip Mode": u"跳过模式",
    u"Empty Slot.": u"空存档位",
    u"Previous": u"上一页",
    u"Next": u"下一页",
    u"Quick": u"快速",
}

raw = codecs.open(P, "r", "utf-8").read()
lines = raw.split(u"\n")
out = []
i = 0
while i < len(lines):
    out.append(lines[i])
    m = re.match(u'^(\s*)old "(.*)"\s*$', lines[i])
    if m and m.group(2) in M and i + 1 < len(lines):
        m2 = re.match(u'^(\s*)new "(.*)"\s*$', lines[i + 1])
        if m2 and m2.group(2) == m.group(2):
            out.append(u'%snew "%s"' % (m2.group(1), M[m.group(2)]))
            i += 2
            continue
    i += 1

codecs.open(P, "w", "utf-8").write(u"\n".join(out))
print("done", len(M))
