# -*- coding: utf-8 -*-
import json, os
BASE = r"__WORKSPACE__"
src = json.load(open(os.path.join(BASE, "dlc_keys.json"), encoding="utf-8"))
zh = json.load(open(os.path.join(BASE, "dlc_zh.json"), encoding="utf-8"))
lines = []
for i, (k, (f, en)) in enumerate(src.items(), 1):
    lines.append("%03d\t%s\nEN: %s\nZH: %s" % (i, k, en.replace("\n", "\\n"), zh[k].replace("\n", "\\n")))
open(os.path.join(BASE, "review_dump.txt"), "w", encoding="utf-8").write("\n".join(lines))

# duplicate English sources -> translation consistency
from collections import defaultdict
d = defaultdict(list)
for k, (f, en) in src.items():
    if en.strip():
        d[en.strip()].append(k)
print("duplicated EN groups:", sum(1 for v in d.values() if len(v) > 1))
for en, ks in d.items():
    vals = {zh[k] for k in ks}
    if len(vals) > 1:
        print("INCONSISTENT:", en)
        for k in ks:
            print("   ", k, "=>", zh[k])
