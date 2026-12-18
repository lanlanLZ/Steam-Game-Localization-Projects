import json, re, difflib, sys

rows = []
with open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/pc_to_ns_map.tsv", encoding="utf-8") as f:
    hdr = f.readline()
    for line in f:
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 11:
            rows.append({"pc_id": parts[0], "category": parts[1], "first_file": parts[2],
                         "occurrences": parts[3], "pc": parts[4], "status": parts[5],
                         "ratio": parts[6], "section": parts[7], "block": parts[8],
                         "ns_en": parts[9], "ns_zh": parts[10]})
blocks = json.load(open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/ns_blocks.json", encoding="utf-8"))
print("rows", len(rows), "blocks", len(blocks))

used = set()
for r in rows:
    if r["status"] != "none" and r["section"]:
        used.add((r["section"], r["block"]))
unused = [b for i, b in enumerate(blocks) if (b["section"], str(i)) not in used]
print("unmapped pc:", sum(1 for r in rows if r["status"] == "none"), "unused ns:", len(unused))

def norm(s):
    s = s.replace("\\r\\n", " ").replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def words(s):
    w = [x for x in norm(s).split() if len(x) >= 3]
    return set(w)

out = []
for r in rows:
    if r["status"] != "none":
        continue
    pcn = norm(r["pc"]); pcw = words(r["pc"])
    cands = []
    for i, b in enumerate(blocks):
        nsn = norm(b["en"]); nsw = words(b["en"])
        if not pcn or not nsn:
            continue
        ratio = difflib.SequenceMatcher(None, pcn, nsn).ratio()
        cov = len(pcw & nsw) / max(1, len(pcw))
        cov2 = len(pcw & nsw) / max(1, len(nsw))
        score = max(ratio, (cov + cov2) / 2)
        cands.append((score, ratio, cov, i, b["section"], str(b["block"]), b["en"], b["zh"]))
    cands.sort(reverse=True)
    out.append((r, cands[:3]))

unmatched = [r for r in rows if r["status"] == "none"]
print("unmatched count:", len(unmatched))
print("=" * 100)
for r, cands in out[:200]:
    print("[%s] (%s, %s, x%s) %r" % (r["pc_id"], r["category"], r["first_file"], r["occurrences"], r["pc"][:90]))
    for c in cands:
        print("    score=%.3f ratio=%.3f cov=%.3f  ns#%d %s/%s  %r" % (c[0], c[1], c[2], c[3], c[4], c[5], c[6][:80]))
    print()
