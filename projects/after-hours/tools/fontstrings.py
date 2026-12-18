import re
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb'); f.seek(3653632); blob=f.read(14296+8)
for m in re.finditer(rb'[\x20-\x7e]{3,}', blob):
    s=m.group().decode()
    print(m.start()+3653632, repr(s))
