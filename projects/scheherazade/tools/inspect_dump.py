# -*- coding: utf-8 -*-
import io, json
d = json.load(io.open(r"__WORKSPACE__\cn_dump\dump.json", encoding="utf-8"))
print("files", len(d["files"]))
for f in d["files"][:3]:
    print("FILE", f["file"], "blocks", len(f["blocks"]))
    for b in f["blocks"][:3]:
        print("  ", b["line"], b["id"], repr(b.get("codes"))[:180])
# counts of codes length
from collections import Counter
c = Counter()
for f in d["files"]:
    for b in f["blocks"]:
        c[len(b.get("codes") or [])] += 1
print("codes len dist", c.most_common(5))
# sample block with 2+ codes
for f in d["files"]:
    for b in f["blocks"]:
        if len(b.get("codes") or []) > 1:
            print("MULTI", f["file"], b["line"], b["id"])
            for x in b["codes"]: print("   ", repr(x)[:160])
            raise SystemExit
