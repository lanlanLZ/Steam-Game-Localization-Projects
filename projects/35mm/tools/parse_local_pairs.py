import os
import re
import json

OUT = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis"
TAGS = ["_Lang", "_Mail", "_Mail_2List", "_Partner", "_Petrovich",
        "_Mind_Petrovich", "_Universal", "_OtherText"]


def read_local(name):
    with open(os.path.join(OUT, name + ".txt"), encoding="utf-8", newline="") as f:
        return f.read()


def parse_local(text):
    """Return list of (section, block_index, raw_block_text)."""
    # cut prolog and wrapper
    i = text.find("<_Lang")
    body = text[i:] if i >= 0 else text
    # split on opening tags in order
    parts = []
    pos = 0
    for tag in TAGS:
        m = re.search(r"<" + tag + r"\s*>", body[pos:])
        if not m:
            continue
        start = pos + m.end()
        # find next opening tag (any known) or end
        nxt = None
        for t2 in TAGS:
            m2 = re.search(r"<" + t2 + r"\s*>", body[start:])
            if m2 and (nxt is None or m2.start() < nxt):
                nxt = m2.start()
        end = start + nxt if nxt is not None else len(body)
        parts.append((tag, body[start:end]))
        pos = start + (nxt if nxt is not None else len(body))
    blocks = []
    for tag, content in parts:
        content = re.sub(r"</[_A-Za-z0-9]+>", "", content)
        chunks = content.split("#")
        for bi, ch in enumerate(chunks[1:], start=1):
            blocks.append((tag, bi, ch))
    return blocks


def clean(t):
    t = t.replace("\r\n", "\n")
    # strip markup markers: $, ... are formatting; keep text
    t = re.sub(r"[ \t]+", " ", t)
    # drop lines that are only markers
    lines = []
    for ln in t.split("\n"):
        s = ln.strip()
        s2 = s.replace("$", "").strip()
        if not s2:
            continue
        lines.append(s2)
    return "\n".join(lines)


eng = parse_local(read_local("Local_Eng"))
chi = parse_local(read_local("Local_Chi"))
print("Eng blocks:", len(eng), "Chi blocks:", len(chi))

# pair by (section, block index)
eng_map = {(t, i): c for t, i, c in eng}
chi_map = {(t, i): c for t, i, c in chi}
keys = [k for k in eng_map if k in chi_map]
keys.sort(key=lambda k: (TAGS.index(k[0]), k[1]))
print("paired blocks:", len(keys))

pairs = []
for k in keys:
    e = clean(eng_map[k])
    c = clean(chi_map[k])
    if not e or not c:
        continue
    pairs.append({"section": k[0].lstrip("_"), "block": k[1],
                  "en": e, "zh": c})
print("pairs after clean:", len(pairs))

# save
with open(OUT + "/ns_blocks.json", "w", encoding="utf-8") as f:
    json.dump(pairs, f, ensure_ascii=False, indent=1)

# check line counts inside blocks (after clean)
mc = [(p["section"], p["block"], len(p["en"].split("\n")), len(p["zh"].split("\n")))
      for p in pairs if len(p["en"].split("\n")) != len(p["zh"].split("\n"))]
print("blocks with line-count mismatch after clean:", len(mc))
for x in mc[:20]:
    print("  ", x)

# print a few samples per section
seen = set()
for p in pairs:
    if p["section"] in seen:
        continue
    seen.add(p["section"])
    print(f"\n=== {p['section']} block {p['block']} ===")
    print("EN:", repr(p["en"][:300]))
    print("ZH:", repr(p["zh"][:300]))
