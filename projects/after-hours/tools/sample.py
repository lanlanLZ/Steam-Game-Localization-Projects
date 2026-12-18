import json, random
rows=[r["s"] if isinstance(r,dict) else r for r in json.load(open("after_hours_texts.json",encoding="utf-8"))]
print(len(rows))
for s in rows[:6]:
    print("---")
    print(s[:260].replace("\r\n"," | ").replace("\n"," | "))
