import json, re
rows=json.load(open("after_hours_texts.json",encoding="utf-8"))
KEY=re.compile(r'password|passcode|code|encrypt|decrypt|login|log in|search|google|email|mail|@|http|www|\.com|number|digit|letter|spell|anagram|name|username|pin|cipher|key\b',re.I)
DIG=re.compile(r'\d')
cat={}
for r in rows:
    s=r["en"]
    tags=[]
    if KEY.search(s): tags.append("puzzleword")
    if DIG.search(s): tags.append("digit")
    if ":" in s.split("\n")[0][:40] and re.match(r'^[A-Z][a-z]+:', s): tags.append("speaker")
    if "??" in s or "[" in s: tags.append("format")
    key=",".join(tags) or "plain"
    cat.setdefault(key,[]).append(r["id"])
for k,v in sorted(cat.items(), key=lambda x:-len(x[1])):
    print(f"{k}: {len(v)}")
print("\n=== puzzleword samples ===")
shown=0
for r in rows:
    if KEY.search(r["en"]) and shown<8:
        print(f"[id {r['id']}]", r["en"][:200].replace("\r\n"," | "))
        print()
        shown+=1
