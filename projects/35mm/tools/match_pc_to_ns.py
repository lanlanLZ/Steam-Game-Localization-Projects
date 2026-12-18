import re
import difflib

OUT = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis"
eng = open(OUT + "/Local_Eng.txt", encoding="utf-8", newline="").read()
for probe in ["Look around", "house is", "no way", "infected water", "fuel in the village"]:
    print(f"search {probe!r}:", probe.lower() in eng.lower())

# NS EN lines from pairs
ns_en = []
with open(OUT + "/ns_pairs.tsv", encoding="utf-8") as f:
    next(f)
    for line in f:
        cols = line.rstrip("\n").split("\t")
        if len(cols) == 4:
            ns_en.append(cols[2])

# PC EN
pc = []
with open(r"__PROJECT_ROOT__/03_素材与数据/35mm_analysis/en_text_inventory.tsv", encoding="utf-8") as f:
    next(f)
    for line in f:
        cols = line.rstrip("\n").split("\t")
        if len(cols) >= 7:
            pc.append(cols)


def key(t):
    t = (t.replace("\u2019", "'").replace("\u2018", "'")
          .replace("\u201c", '"').replace("\u201d", '"')
          .replace("\u2026", "...").replace("\u2014", "-"))
    t = t.lower()
    t = re.sub(r"[^a-z0-9 ]+", "", t)
    return re.sub(r"\s+", " ", t).strip()


ns_keys = [key(x) for x in ns_en]
ns_map = {}
for i, k in enumerate(ns_keys):
    ns_map.setdefault(k, []).append(i)

rows = []
for c in pc:
    k = key(c[6])
    best_i, best_r = -1, 0.0
    if k in ns_map:
        best_i, best_r = ns_map[k][0], 1.0
    else:
        for i, nk in enumerate(ns_keys):
            r = difflib.SequenceMatcher(None, k, nk).ratio()
            if r > best_r:
                best_r, best_i = r, i
    rows.append((best_r, c[0], c[1], c[6], ns_en[best_i] if best_i >= 0 else ""))

rows.sort(key=lambda x: -x[0])
buckets = {"1.0": 0, ">=0.95": 0, ">=0.9": 0, ">=0.8": 0, ">=0.6": 0, "<0.6": 0}
for r, *_ in rows:
    if r == 1.0:
        buckets["1.0"] += 1
    elif r >= 0.95:
        buckets[">=0.95"] += 1
    elif r >= 0.9:
        buckets[">=0.9"] += 1
    elif r >= 0.8:
        buckets[">=0.8"] += 1
    elif r >= 0.6:
        buckets[">=0.6"] += 1
    else:
        buckets["<0.6"] += 1
print("\nPC->NS EN match histogram:", buckets, "total PC:", len(pc))

print("\nworst 25 PC strings:")
for r, pid, cat, pct, nsen in rows[-25:]:
    print(f"  {r:.3f} [{pid} {cat}] PC={pct[:70]!r}")
    print(f"           NS={nsen[:70]!r}")
