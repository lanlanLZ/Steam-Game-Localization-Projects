import json,re
t=json.load(open('after_hours_texts.json'))
names=["Henry Rearden","Yan Nard","Ragnar Dustshield","Ekks Karyykh","Mos"]
SPK=re.compile(r'(?m)^\s*[A-Za-z_][A-Za-z0-9_]{1,15}\s*:')
TOK=re.compile(r'[A-Z]{4,}|\d')
safe=[];chat=[];risky=[]
for it in t:
    en=it['en']; b=len(en.encode())
    reasons=[]
    if SPK.search(en): reasons.append('chat/speaker')
    if TOK.search(en): reasons.append('token')
    if any(n in en for n in names): reasons.append('propername')
    if '"' in en or '“' in en: reasons.append('quote')
    if b<40: reasons.append('short')
    if reasons: risky.append((it['id'],reasons,b))
    else:
        safe.append(dict(id=it['id'],en=en,bytes=b,max_chars=b//3))
print("safe",len(safe),"risky",len(risky))
from collections import Counter
print(Counter(r for _,rs,_ in risky for r in rs))
json.dump(safe,open('a_zh_todo.json','w'),ensure_ascii=False,indent=1)
print("safe bytes total",sum(s['bytes'] for s in safe), "chars budget",sum(s['max_chars'] for s in safe))
for s in safe[:5]:
    print(s['id'],s['bytes'],s['max_chars'],repr(s['en'][:80]))
