import json, re
rows=json.load(open("after_hours_texts.json",encoding="utf-8"))
CODE=re.compile(r'\b[A-Z][A-Z0-9]{2,}\b')          # PARANORMAL / GALT / 128K
NUM=re.compile(r'\d')
EMAIL=re.compile(r'\S+@\S+\.\w+')
PROPER=re.compile(r'\b[A-Z][a-z]{2,}\b')            # Henry / Sarah / Mos
t1=t2=t3=0; ex3=[]
for r in rows:
    s=r["en"]
    heavy = CODE.search(s) or EMAIL.search(s) or re.search(r'\b(?:password|passcode)\b', s, re.I)
    num = NUM.search(s)
    prop = PROPER.search(s)
    if heavy or num: t3+=1; ex3.append((r["id"],s[:120]))
    elif prop: t2+=1
    else: t1+=1
print("纯叙述(无专名/数字/代码):",t1)
print("含专名(人名等):",t2)
print("含数字/全大写码/邮箱/password:",t3)
print("\n高风险样例:")
for i,s in ex3[:12]: print(f"[{i}] {s.replace(chr(13)+chr(10),' | ')}")
