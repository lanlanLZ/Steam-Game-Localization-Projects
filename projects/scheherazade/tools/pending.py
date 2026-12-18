# -*- coding: utf-8 -*-
import io, json, os
BASE = r"__WORKSPACE__\cn_all"
work = json.load(io.open(os.path.join(BASE, "work.json"), encoding="utf-8"))
pending = []
for w in work:
    name = w["chunk"].replace("chunk_", "")
    p = os.path.join(BASE, "parts", "part_" + name + ".json")
    if not os.path.exists(p):
        pending.append(name)
print(json.dumps(pending))
