# -*- coding: utf-8 -*-
import io, json, re
d = json.load(io.open(r"__WORKSPACE__\cn_dump\dump.json", encoding="utf-8"))
SAY_RE = re.compile(r'^(?P<who>.*?)\s*(?P<what>"(?:\\.|[^"\\])*")\s*(?P<tail>.*)$', re.S)
tails = {}
who_kinds = {}
for f in d["files"]:
    for b in f["blocks"]:
        m = SAY_RE.match(b["codes"][0])
        t = m.group("tail").strip()
        if t:
            tails[t] = tails.get(t, 0) + 1
        w = m.group("who").strip()
        k = "empty" if not w else ("quoted" if w.startswith("'") else "var")
        who_kinds[k] = who_kinds.get(k, 0) + 1
print("tails", sorted(tails.items(), key=lambda x: -x[1])[:10])
print("who", who_kinds)
