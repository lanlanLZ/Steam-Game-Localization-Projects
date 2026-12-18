# -*- coding: utf-8 -*-
# 生成 strings_credits.rpy：把结局制作人员名单里的“职位标题”译成中文，人名/网址保持原样。
import codecs, codecs as c2, zlib

SRC = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/ending.rpyc"
OUT = r"__WORKSPACE__/scheherazade_cn/data/tl/strings_credits.rpy"

raw = zlib.decompress(open(SRC, "rb").read())
key = b"1931: Scheherazade at the Library of Pergamum"
i = raw.find(key)
start = raw.rfind(b'"', 0, i)
end = raw.find(b'"', i)
lit = raw[start + 1:end].decode("utf-8")
lit = lit.replace(b"\\n".decode("utf-8"), u"\n")

REPL = [
    (u"1931: Scheherazade at the Library of Pergamum", u"1931：舍赫拉查德与佩加马图书馆"),
    (u"PROJECT LEADER & LEAD DESIGNER", u"项目负责人兼首席设计师"),
    (u"WORLD LEAD & DESIGN", u"世界观负责人兼设计"),
    (u"ARTISTS", u"美术"),
    (u"PROGRAMMERS", u"程序"),
    (u"VISUAL NOVEL ENGINE", u"视觉小说引擎"),
    (u"PROJECT EDITOR", u"项目编辑"),
    (u"STORY EDITOR", u"剧情编辑"),
    (u"SENIOR EDITORS/AUTHORS", u"资深编辑／作者"),
    (u"SENIOR AUTHORS", u"资深作者"),
    (u"AUTHORS", u"作者"),
    (u"DATA ENTRY", u"数据录入"),
    (u"PROJECT PRODUCER", u"项目制作人"),
    (u"HUMAN RESOURCES", u"人力资源"),
    (u"CORPORATE COUNSEL", u"公司法律顾问"),
    (u"QUALITY ASSURANCE", u"质量保证"),
    (u"MAPS & PHOTOGRAPHS", u"地图与照片"),
    (u"MUSIC", u"音乐"),
    (u"SUPPORT, FRIENDSHIP & ADDITIONAL HELP", u"支持、友谊与额外帮助"),
    (u"All our Beta Testers", u"全体测试人员"),
    (u"All International Rights Reserved", u"保留所有国际权利"),
]

new = lit
for a, b in REPL:
    new = new.replace(a, b)

def esc(s):
    s = s.replace(u"\\", u"\\\\").replace(u'"', u'\\"')
    return s.replace(u"\n", u"\\n")

out = [u"# -*- coding: utf-8 -*-", u"", u"translate chinese strings:", u"",
       u'    old "%s"' % esc(lit), u'    new "%s"' % esc(new), u""]
codecs.open(OUT, "w", "utf-8").write(u"\n".join(out))
print("ok", len(lit), len(new), OUT)
