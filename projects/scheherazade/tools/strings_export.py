# -*- coding: utf-8 -*-
import io, json, glob, os, re
GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
dump = json.load(io.open(r"__WORKSPACE__\cn_dump\dump.json", encoding="utf-8"))
pat = re.compile(ur'^\s*old\s+"((?:\\.|[^"\\])*)"\s*$')
def unq(s):
    out=[];i=0
    while i < len(s):
        c=s[i]
        if c=="\\" and i+1<len(s):
            n=s[i+1]; out.append({"n":"\n","t":"\t",'"':'"',"\\":"\\"}.get(n,n)); i+=2
        else: out.append(c); i+=1
    return "".join(out)
olds=set()
for p in glob.glob(os.path.join(GAME,"tl","chinese","*.rpy")):
    for line in io.open(p, encoding="utf-8"):
        m=pat.match(line)
        if m: olds.add(unq(m.group(1)))
seen={}
for s in dump["strings"]:
    t=s["s"]
    if t in olds: continue
    if t in seen: continue
    seen[t]={"file":s["file"],"line":s["line"],"s":t}
print("unique missing strings", len(seen), "chars", sum(len(k) for k in seen))
open(r"__WORKSPACE__\cn_all\strings_missing.json","wb").write(json.dumps(list(seen.values()), ensure_ascii=False).encode("utf-8"))
