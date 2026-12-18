# -*- coding: utf-8 -*-
"""Print the next N pending chunk numbers and overall progress."""
import io, json, os, sys

BASE = r"__WORKSPACE__\cn_all"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8

work = json.load(io.open(os.path.join(BASE, "work.json"), encoding="utf-8"))
done = []
pending = []
for w in work:
    name = w["chunk"]
    p = os.path.join(BASE, "parts", name.replace("chunk_", "part_") + ".json")
    (done if os.path.exists(p) else pending).append(name)

print("done=%d pending=%d" % (len(done), len(pending)))
print("next " + ",".join(x.replace("chunk_", "") for x in pending[:N]))
