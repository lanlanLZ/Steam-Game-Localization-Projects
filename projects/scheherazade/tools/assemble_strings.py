# -*- coding: utf-8 -*-
"""Assemble translated UI/menu strings into a translate chinese strings file."""
import io, json, os, glob, re

BASE = r"__WORKSPACE__\cn_all"
GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
OUTP = os.path.join(BASE, "tl", "strings_more.rpy")

def unq(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            n = s[i + 1]
            out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(n, n))
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)

def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")

pat = re.compile(ur'^\s*old\s+"((?:\\.|[^"\\])*)"\s*$')
olds = set()
for p in glob.glob(os.path.join(GAME, "tl", "chinese", "*.rpy")):
    if os.path.basename(p) == "strings_more.rpy":
        continue
    for line in io.open(p, encoding="utf-8"):
        m = pat.match(line)
        if m:
            olds.add(unq(m.group(1)))

translate = {}
for p in sorted(glob.glob(os.path.join(BASE, "sparts", "*.json"))):
    d = json.load(io.open(p, encoding="utf-8"))
    translate.update(d)

items = json.load(io.open(os.path.join(BASE, "strings_missing.json"), encoding="utf-8"))
import hashlib
lines = [u"# -*- coding: utf-8 -*-", u"translate chinese strings:", u""]
n = 0
for s in items:
    k = hashlib.md5(s["s"].encode("utf-8")).hexdigest()[:12]
    zh = translate.get(k)
    if zh is None or s["s"] in olds:
        continue
    lines.append(u'    # %s' % s["s"].replace(u"\n", u"\\n"))
    lines.append(u'    old "%s"' % esc(s["s"]))
    lines.append(u'    new "%s"' % esc(zh))
    lines.append(u"")
    n += 1

if n:
    if not os.path.isdir(os.path.dirname(OUTP)):
        os.makedirs(os.path.dirname(OUTP))
    open(OUTP, "wb").write(u"\n".join(lines).encode("utf-8"))
print("strings_written=%d" % n)
