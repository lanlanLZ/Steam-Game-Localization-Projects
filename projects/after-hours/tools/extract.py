import struct, json, re, os
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
base=4244400
f.seek(base); ln=struct.unpack('<I',f.read(8)[4:])[0]
cnt=struct.unpack('<I',f.read(4))[0]
offs=struct.unpack(f'<{cnt}I', f.read(4*cnt))
def get(i):
    f.seek(offs[i]); l=struct.unpack('<I',f.read(4))[0]; return f.read(l).decode('utf-8','replace')
rows=[]
for i in range(cnt):
    try: s=get(i)
    except Exception: s=''
    rows.append(s)
# heuristic: dialogue = contains space and length>=30, or contains \r\n, and not gml_/room_ identifiers
def is_text(s):
    if not s: return False
    if s.startswith(('gml_','obj_','rm_','spr_','snd_','fnt_','bg_','scr_')): return False
    if re.fullmatch(r'[A-Za-z0-9_\.]+', s): return False
    return (' ' in s) and len(s) >= 25
texts=[(i,s) for i,s in enumerate(rows) if is_text(s)]
tot=sum(len(s) for _,s in texts)
print("total strings", cnt, "| dialogue-like", len(texts), "| chars", tot, "| words", sum(len(s.split()) for _,s in texts))
json.dump([{"id":i,"en":s} for i,s in texts], open("after_hours_texts.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump([{"id":i,"s":s} for i,s in enumerate(rows)], open("after_hours_allstrings.json","w",encoding="utf-8"), ensure_ascii=False)
print("written after_hours_texts.json", os.path.getsize("after_hours_texts.json"), "bytes")
# sample markup chars used
from collections import Counter
c=Counter()
for _,s in texts:
    for ch in s:
        if not ch.isalnum() and ch not in ' .,!?\'"-():;': c[ch]+=1
print("special chars:", c.most_common(15))
