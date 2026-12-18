# -*- coding: utf-8 -*-
import io, json, glob, os, re
GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
dump = json.load(io.open(r"__WORKSPACE__\cn_dump\dump.json", encoding="utf-8"))
strings = dump["strings"]
olds = set()
pat = re.compile(ur'^\s*old\s+"((?:\\.|[^"\\])*)"\s*$')
def unq(s):
    out=[];i=0
    while i < len(s):
        c=s[i]
        if c=="\\" and i+1<len(s):
            n=s[i+1]; out.append({"n":"\n","t":"\t",'"':'"',"\\":"\\"}.get(n,n)); i+=2
        else: out.append(c); i+=1
    return "".join(out)
for p in glob.glob(os.path.join(GAME,"tl","chinese","*.rpy")):
    for line in io.open(p, encoding="utf-8"):
        m=pat.match(line)
        if m: olds.add(unq(m.group(1)))
missing=[s for s in strings if s["s"] not in olds]
print("strings", len(strings), "covered", len(olds), "missing", len(missing))
from collections import Counter
c=Counter(s["file"] for s in missing)
print(sorted(c.items(), key=lambda x:-x[1])[:12])
print([s["s"] for s in missing[:8]])
