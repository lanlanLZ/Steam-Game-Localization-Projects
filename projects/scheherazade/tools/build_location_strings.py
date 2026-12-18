# -*- coding: utf-8 -*-
"""Build a `translate chinese strings:` file for map location titles."""
import io, json, os, codecs

ROOT = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
SRC = r"__WORKSPACE__\scheherazade_cn\data\cn_dump\location_cn.json"
OUT = r"__WORKSPACE__\scheherazade_cn\data\tl\strings_locations.rpy"


def esc(s):
    return s.replace(u"\\", u"\\\\").replace(u'"', u'\\"').replace(u"\n", u"\\n")


def load_existing():
    olds = set()
    for fn in os.listdir(ROOT) if os.path.isdir(ROOT) else []:
        if not fn.endswith(".rpy") or fn == "strings_locations.rpy":
            continue
        for line in codecs.open(os.path.join(ROOT, fn), encoding="utf-8", errors="replace"):
            line = line.strip()
            if line.startswith(u'old "'):
                olds.add(line[5:-1])
    return olds


def main():
    data = json.load(io.open(SRC, encoding="utf-8"))
    olds = load_existing()
    lines = [u"translate chinese strings:", u""]
    n = 0
    for k in sorted(data):
        if k in olds:
            continue
        lines.append(u'    # ' + k)
        lines.append(u'    old "' + esc(k) + u'"')
        lines.append(u'    new "' + esc(data[k]) + u'"')
        lines.append(u"")
        n += 1
    if not os.path.isdir(os.path.dirname(OUT)):
        os.makedirs(os.path.dirname(OUT))
    io.open(OUT, "wb").write(u"\n".join(lines).encode("utf-8"))
    print("locations_written=%d" % n)


main()
