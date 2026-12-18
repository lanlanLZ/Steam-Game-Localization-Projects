import re
import difflib

OUT = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis"
eng = open(OUT + "/Local_Eng.txt", encoding="utf-8", newline="").read()
chi = open(OUT + "/Local_Chi.txt", encoding="utf-8", newline="").read()
print("contains 'The house is nothing':", "The house is nothing" in eng)
print("contains 'Handle wrapped in rope':", "Handle wrapped in rope" in eng)
print("contains 'Hey, do not get lost':", "Hey, do not get lost" in eng)

# load pairs
pairs = []
with open(OUT + "/ns_pairs.tsv", encoding="utf-8") as f:
    next(f)
    for line in f:
        cols = line.rstrip("\n").split("\t")
        if len(cols) == 4:
            pairs.append(cols)

# load pc
pc = []
with open(r"__PROJECT_ROOT__/03_素材与数据/35mm_analysis/en_text_inventory.tsv", encoding="utf-8") as f:
    next(f)
    for line in f:
        cols = line.rstrip("\n").split("\t")
        if len(cols) >= 7:
            pc.append(cols)

def norm(t):
    t = (t.replace("\u2019", "'").replace("\u2018", "'")
          .replace("\u201c", '"').replace("\u201d", '"')
          .replace("\u2026", "...").replace("\u2014", "-").replace("\u2013", "-")
          .replace("\u00a0", " "))
    t = re.sub(r"[ \t\r\n]+", " ", t).strip()
    return t

pc_norm = [norm(c[6]) for c in pc]

def key(t):
    t = norm(t).lower()
    t = re.sub(r"[^a-z0-9 ]+", "", t)
    return re.sub(r"\s+", " ", t).strip()

pc_key = [key(x) for x in pc_norm]
pc_key_set = {}
for i, k in enumerate(pc_key):
    pc_key_set.setdefault(k, []).append(i)

exact = 0
fuzzy_best = []
miss = []
for tag, blk, en, zh in pairs:
    k = key(en)
    if k in pc_key_set:
        exact += 1
        continue
    # fuzzy top-3
    best = difflib.get_close_matches(k, pc_key, n=1, cutoff=0.0)
    if best:
        b = best[0]
        ratio = difflib.SequenceMatcher(None, k, b).ratio()
        fuzzy_best.append((ratio, tag, en, b, pc_norm[pc_key.index(b)]))
    else:
        miss.append((tag, en))

fuzzy_best.sort(reverse=True)
print(f"\npairs={len(pairs)} exact_key_matches={exact} fuzzy_candidates={len(fuzzy_best)}")
print("\ntop 10 fuzzy matches:")
for r, tag, en, _b, pctext in fuzzy_best[:10]:
    print(f"  {r:.3f} [{tag}] NS={en[:70]!r}")
    print(f"         PC={pctext[:70]!r}")
print("\nlowest 10 fuzzy:")
for r, tag, en, _b, pctext in fuzzy_best[-10:]:
    print(f"  {r:.3f} [{tag}] NS={en[:60]!r}")
