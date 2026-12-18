# -*- coding: utf-8 -*-
"""Build the final strings file from fparts, fixing stray leading spaces."""
import io, os, json, glob, re

BASE = r"__WORKSPACE__\cn_all"
GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
OUT = os.path.join(BASE, "tl", "strings_final.rpy")


def esc(s):
    return s.replace(u"\\", u"\\\\").replace(u'"', u'\\"').replace(u"\n", u"\\n")


def unquote(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == u"\\" and i + 1 < len(s):
            n = s[i + 1]
            out.append({u"n": u"\n", u"t": u"\t", u'"': u'"', u"\\": u"\\"}.get(n, n))
            i += 2
        else:
            out.append(c)
            i += 1
    return u"".join(out)


pat = re.compile(ur'^\s*old\s+"((?:\\.|[^"\\])*)"\s*$')
olds = set()
for p in glob.glob(os.path.join(GAME, "tl", "chinese", "*.rpy")):
    if os.path.basename(p) == "strings_final.rpy":
        continue
    for line in io.open(p, encoding="utf-8"):
        m = pat.match(line)
        if m:
            olds.add(unquote(m.group(1)))

src = {}
for p in sorted(glob.glob(os.path.join(BASE, "fchunks", "*.json"))):
    for e in json.load(io.open(p, encoding="utf-8")):
        src[e["key"]] = e["text"]

tr = {}
for p in sorted(glob.glob(os.path.join(BASE, "fparts", "*.json"))):
    tr.update(json.load(io.open(p, encoding="utf-8")))

lines = [u"# -*- coding: utf-8 -*-", u"translate chinese strings:", u""]
n = 0
fixed = 0
for k, en in src.items():
    zh = tr.get(k)
    if not zh:
        continue
    if en.startswith(u" "):
        if not zh.startswith(u" "):
            zh = u" " * (len(en) - len(en.lstrip(u" "))) + zh
    else:
        stripped = zh.lstrip(u" ")
        if stripped != zh:
            fixed += 1
            zh = stripped
    if en in olds:
        continue
    lines.append(u"    # %s" % en.replace(u"\n", u"\\n"))
    lines.append(u'    old "%s"' % esc(en))
    lines.append(u'    new "%s"' % esc(zh))
    lines.append(u"")
    n += 1

if n:
    if not os.path.isdir(os.path.dirname(OUT)):
        os.makedirs(os.path.dirname(OUT))
    open(OUT, "wb").write(u"\n".join(lines).encode("utf-8"))
print("final_strings=%d stripped_leading=%d" % (n, fixed))
