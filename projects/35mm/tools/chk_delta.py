import json
hits = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
def p4(n): return (4-n%4)%4
from collections import Counter
d = Counter(); c = Counter()
for h in hits:
    f = h["file"]
    zh = h["zh"].encode()
    old = h["raw"].encode()
    d[f] += (len(zh)+p4(len(zh))) - (len(old)+p4(len(old)))
    c[f] += 1
for f in sorted(d): print(f, "hits", c[f], "bytes_delta_sum", d[f])
# sample level13
print("--- level13 samples")
for h in hits:
    if h["file"] == "level13":
        print(h["pc_id"], h["obj"][1], len(h["raw"].encode()), len(h["zh"].encode()), repr(h["raw"][:40]), repr(h["zh"][:20]))
