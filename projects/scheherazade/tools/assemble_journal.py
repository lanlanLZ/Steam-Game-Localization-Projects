# encoding: utf-8
"""Assemble journal translations + short relationship names into one
`translate chinese strings:` file."""
import glob, io, json, os, re

ROOT = r"__WORKSPACE__\scheherazade_cn"
TL = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
CH = os.path.join(ROOT, "data", "jchunks")
PA = os.path.join(ROOT, "data", "jparts")
OUT = os.path.join(ROOT, "data", "tl", "strings_journal.rpy")

OLDS = re.compile(r'old\s+"((?:[^"\\]|\\.)*)"')


def unesc(s):
    if "\\\\" in s or '\\"' in s:
        try:
            return s.decode("string_escape").decode("utf-8")
        except Exception:
            return s
    return s


existing = set()
for fn in glob.glob(os.path.join(TL, "*.rpy")):
    if os.path.basename(fn) == "strings_journal.rpy":
        continue
    raw = io.open(fn, "rb").read()
    if raw.startswith("\xef\xbb\xbf"):
        raw = raw[3:]
    for m in OLDS.findall(raw.decode("utf-8")):
        existing.add(unesc(m))

pairs = []
for cf in sorted(glob.glob(os.path.join(CH, "jchunk_*.json"))):
    idx = os.path.basename(cf)[7:10]
    src = json.load(io.open(cf, "rb"))
    part = json.load(io.open(os.path.join(PA, "jpart_%s.json" % idx), "rb"))
    for s in src:
        zh = part[s]
        if s not in existing:
            pairs.append((s, zh))

names = {
    u"Felix": u"费利克斯",
    u"Roland": u"罗兰",
    u"Sterling": u"斯特林",
    u"Ahmose": u"阿摩斯",
    u"Nigel": u"奈杰尔",
    u"Anna": u"安娜",
    u"Evelyn": u"伊芙琳",
    u"Aunt Evelyn": u"伊芙琳姑妈",
    u"Felix Weber": u"费利克斯·韦伯",
    u"Roland Smith": u"罗兰·史密斯",
    u"Sterling Evans": u"斯特林·埃文斯",
    u"Nigel Hemsworth": u"奈杰尔·赫姆斯沃思",
    u"Tomb": u"古墓",
}
added_names = 0
for k, v in names.items():
    if k not in existing:
        pairs.append((k, v))
        added_names += 1

def esc(s):
    s = s.replace("\\", "\\\\")
    s = s.replace("\n", "\\n")
    return s.replace('"', '\\"')


lines = [u"# -*- coding: utf-8 -*-",
         u"# 日记正文、人物关系介绍与短名（自动生成，勿手改）。",
         u"",
         u"translate chinese strings:",
         u""]
for s, zh in pairs:
    old = esc(s)
    new = esc(zh)
    lines.append(u'    old "%s"' % old)
    lines.append(u'    new "%s"' % new)
    lines.append(u"")

io.open(OUT, "wb").write(u"\n".join(lines).encode("utf-8"))
print("journal_pairs=%d names=%d total=%d bytes=%d" % (
    len(pairs) - added_names, added_names, len(pairs), len(u"\n".join(lines))))
