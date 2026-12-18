# -*- coding: utf-8 -*-
import io, json, os, re, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG_RE = re.compile(r"\{[^{}]*\}"); INTERP_RE = re.compile(r"\[[^\[\]]*\]"); FMT_RE = re.compile(r"%(?:\([^)]*\))?[-+#0 .\d]*[diouxXeEfFgGcrsa%]")
def load(p): return json.load(io.open(p, encoding="utf-8"))
def strip(s): return FMT_RE.sub("", INTERP_RE.sub("", TAG_RE.sub("", s))).strip()
tpl = load(os.path.join(BASE,"data","zz_template.json"))
frd = {r["id"]: r["fr"] for r in tpl if r["type"]=="dialogue"}
frs = {r["fr"]: r["fr"] for r in tpl if r["type"]=="string"}
fin_d = load(os.path.join(BASE,"data","final_dialogue.json")); fin_s = load(os.path.join(BASE,"data","final_strings.json"))
items = [("dialogue",k,v,frd.get(k,"")) for k,v in fin_d.items()] + [("string",k,v,frs.get(k,"")) for k,v in fin_s.items()]
pair = collections.Counter()
examples = collections.defaultdict(list)
for kind,key,zh,fr in items:
    f = strip(fr); z = strip(zh)
    if not f or not z: continue
    fe = f[-1] if f else ""
    ze = z[-1] if z else ""
    if fe in ".!?…,;:": pair[("FR"+fe, "ZH"+ze)] += 1
    else: pair[("FRother:"+fe, "ZH"+ze)] += 1
out = ["FR-ending -> ZH-ending 分布（按条数）:"]
for (a,b),c in pair.most_common(80):
    out.append("%6d  %s -> %s" % (c,a,b))
out.append("")
KEY = ["FR.","FR!","FR?","FR…","FR,"]
for kf in KEY:
    out.append("=== %s 但 ZH 结尾不是对应标点的样本 ===" % kf)
    want = {"FR.":set("。…"),"FR!":set("！…"),"FR?":set("？…"),"FR…":set("…"),"FR,":set("，…")}[kf]
    n=0
    for kind,key,zh,fr in items:
        f=strip(fr); z=strip(zh)
        if f and z and f[-1]==kf[-1] and z[-1] not in want:
            out.append("  %s %s | FRend:%s | ZHend:%s | FR:%s | ZH:%s" % (kind,key,f[-1],z[-1],f[-40:],z[-40:]))
            n+=1
            if n>=10: break
    out.append("")
io.open(os.path.join(BASE,"data","qa_endings.txt"),"w",encoding="utf-8",newline="\n").write("\n".join(out)+"\n")
print("dots", sum(c for (a,b),c in pair.items()))
