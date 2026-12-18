# -*- coding: utf-8 -*-
import zlib, io, re

base = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
raw = zlib.decompress(io.open(base + "action_finder.rpyc", "rb").read()).decode("utf-8", "replace")
needles = [u'join', u'* ', u'\\n*', u'tooltip_header', u'setTooltip', u'showTooltip', u'displayTooltip']
out = []
for nd in needles:
    idx = 0
    while True:
        i = raw.find(nd, idx)
        if i < 0:
            break
        out.append(u"##### needle=%r pos=%d\n%s" % (nd, i, raw[max(0, i - 500):i + 500]))
        idx = i + len(nd)
        if len(out) > 14:
            break
    if len(out) > 14:
        break
with io.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/finder_ctx2.txt", "w", encoding="utf-8") as f:
    f.write(u"\n\n".join(out[:14]))
print("hits", len(out))
