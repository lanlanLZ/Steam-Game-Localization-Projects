import os
import re
import json
import unicodedata

OUT = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis"
LANGS = ["Local_Eng", "Local_Chi", "Local_Rus", "Local_Ger", "Local_Spa",
         "Local_Fre", "Local_Ita", "Local_Jap", "Local_Kor"]

blobs = {}
for name in LANGS:
    with open(os.path.join(OUT, name + ".txt"), encoding="utf-8", newline="") as f:
        blobs[name] = f.read()

TAG = re.compile(r"<_([A-Za-z0-9_]+)\s*>")


def sections(text):
    parts = []
    ms = list(TAG.finditer(text))
    for i, m in enumerate(ms):
        start = m.end()
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        parts.append((m.group(1), text[start:end]))
    return parts


secs = {name: sections(text) for name, text in blobs.items()}
sec_names = [t for t, _ in secs["Local_Eng"]]

blocks = {}
for name in LANGS:
    for tag, body in secs[name]:
        chunks = body.split("#")
        # drop the header chunk before the first '#' (xml padding)
        blocks[(name, tag)] = chunks[1:]

print("block counts:")
for tag in sec_names:
    counts = {n.replace("Local_", ""): len(blocks[(n, tag)]) for n in LANGS}
    print(f"  <_{tag}>: {counts}")

# ---- compare Eng/Chi block by block, then line by line ----
def norm(t):
    return re.sub(r"[ \t\r\n]+", " ", t).strip()

pairs = []
mismatch = []
for tag in sec_names:
    en_blocks = blocks[("Local_Eng", tag)]
    zh_blocks = blocks[("Local_Chi", tag)]
    n = min(len(en_blocks), len(zh_blocks))
    for i in range(n):
        en_lines = [x.strip() for x in en_blocks[i].strip("\r\n ").split("\r\n")]
        zh_lines = [x.strip() for x in zh_blocks[i].strip("\r\n ").split("\r\n")]
        en_lines = [x for x in en_lines if x]
        zh_lines = [x for x in zh_lines if x]
        if len(en_lines) == len(zh_lines):
            for a, b in zip(en_lines, zh_lines):
                pairs.append((tag, i, a, b))
        else:
            mismatch.append((tag, i, len(en_lines), len(zh_lines), en_lines[:2], zh_lines[:2]))
            # fall back: pair whole blocks
            pairs.append((tag, i, "\\n".join(en_lines), "\\n".join(zh_lines)))

print(f"\npairs: {len(pairs)}, blocks with line-count mismatch: {len(mismatch)}")
for m in mismatch[:15]:
    print("  MISMATCH", m[0], "block", m[1], f"en={m[2]} zh={m[3]}")

# ---- compare NS English blocks with PC English inventory ----
pc_path = r"__PROJECT_ROOT__/03_素材与数据/35mm_analysis/en_text_inventory.tsv"
pc = []
with open(pc_path, encoding="utf-8") as f:
    header = f.readline()
    for line in f:
        cols = line.rstrip("\n").split("\t")
        if len(cols) >= 6:
            pc.append(cols)
print("\nPC inventory rows:", len(pc), "cols:", header.strip())

pc_norm = {norm(c[-1]): c for c in pc}
pc_lower = {}
for c in pc:
    pc_lower.setdefault(norm(c[-1]).lower(), c)

matched, unmatched = 0, []
for tag, i, en, zh in pairs:
    key = norm(en)
    if key in pc_norm:
        matched += 1
    elif key.lower() in pc_lower:
        matched += 1
    else:
        unmatched.append((tag, i, en, zh))

print(f"NS EN lines matched PC inventory: {matched}/{len(pairs)}")
print("unmatched samples:")
for t, i, en, zh in unmatched[:12]:
    print(f"  [{t}:{i}] {en[:90]!r}  ||  {zh[:30]!r}")

with open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/ns_pairs.json", "w", encoding="utf-8") as f:
    json.dump({"pairs": pairs, "mismatch": mismatch}, f, ensure_ascii=False, indent=1)

with open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/ns_pairs.tsv", "w", encoding="utf-8") as f:
    f.write("section\tblock\tenglish\thant\n")
    for tag, i, en, zh in pairs:
        f.write(f"{tag}\t{i}\t{en}\t{zh}\n")
print("written ns_pairs.tsv / ns_pairs.json")
