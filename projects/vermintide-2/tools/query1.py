import csv
rows = list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv", encoding="utf-8-sig")))
print("rows", len(rows))
def show(r): print("EN:", r["en"][:160]); print("ZH:", r["zh"][:160]); print("---")
hits = [r for r in rows if "驱役亡灵" in r["zh"]]
print("驱役亡灵 hits:", len(hits))
for r in hits[:6]: show(r)
print("=== attacks+80 ===")
for r in rows:
    e = r["en"].lower()
    if ("attack" in e) and ("80" in e or "3 " in e):
        show(r)
