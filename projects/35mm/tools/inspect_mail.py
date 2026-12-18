import re

OUT = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis"
eng = open(OUT + "/Local_Eng.txt", encoding="utf-8", newline="").read()
TAG = re.compile(r"<_([A-Za-z0-9_]+)\s*>")

ms = list(TAG.finditer(eng))
secs = []
for i, m in enumerate(ms):
    start = m.end()
    end = ms[i + 1].start() if i + 1 < len(ms) else len(eng)
    secs.append((m.group(1), eng[start:end]))

mail = dict(secs)["Mail"]
blocks = mail.split("#")
print("Mail blocks:", len(blocks))
print("block 0 (preamble):", repr(blocks[0][:200]))
for i in range(1, 4):
    print(f"\n--- Mail block {i} ---")
    print(repr(blocks[i][:900]))

# find 'Medical history'
for i, b in enumerate(blocks):
    if "Medical history" in b:
        print(f"\n=== block {i} with Medical history ===")
        print(repr(b[:1500]))

# PC document example
pc = {}
with open(r"__PROJECT_ROOT__/03_素材与数据/35mm_analysis/en_text_inventory.tsv", encoding="utf-8") as f:
    next(f)
    for line in f:
        cols = line.rstrip("\n").split("\t")
        if len(cols) >= 7:
            pc[cols[0]] = cols
for pid in ("27", "176"):
    print(f"\n### PC {pid} ({pc[pid][1]}) ###")
    print(repr(pc[pid][6][:1200]))
