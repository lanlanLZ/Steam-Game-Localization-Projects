import json
hits = json.load(open("en_hits2.json", encoding="utf-8"))
bad = []
for h in hits:
    pid, cls, tid, start, end = h["obj"]
    local = h["off"] - start
    if local % 4 != 0:
        bad.append((h["file"], h["pc_id"], cls, local, h["length"], repr(h["raw"][:40])))
print("total hits", len(hits), "unaligned string starts:", len(bad))
for b in bad[:20]:
    print(b)
