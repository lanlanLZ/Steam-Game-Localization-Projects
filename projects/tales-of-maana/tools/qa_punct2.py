# -*- coding: utf-8 -*-
import io, json, os, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG_RE = re.compile(r"\{[^{}]*\}"); INTERP_RE = re.compile(r"\[[^\[\]]*\]"); FMT_RE = re.compile(r"%(?:\([^)]*\))?[-+#0 .\d]*[diouxXeEfFgGcrsa%]")
def load(p): return json.load(io.open(p, encoding="utf-8"))
def strip(s): return FMT_RE.sub("", INTERP_RE.sub("", TAG_RE.sub("", s)))
tpl = load(os.path.join(BASE,"data","zz_template.json"))
frd = {r["id"]: r["fr"] for r in tpl if r["type"]=="dialogue"}
frs = {r["fr"]: r["fr"] for r in tpl if r["type"]=="string"}
fin_d = load(os.path.join(BASE,"data","final_dialogue.json")); fin_s = load(os.path.join(BASE,"data","final_strings.json"))
items = [("dialogue",k,v,frd.get(k,"")) for k,v in fin_d.items()] + [("string",k,v,frs.get(k,"")) for k,v in fin_s.items()]
END = "。！？…—～"
problems = {k:[] for k in ["fr_end_zh_no_end","fr_no_end_zh_end","fr_ellipsis_zh_diff","zh_lead_ellipsis_fr_not","multi_ellipsis","quote_imbalance","colon_space","double_terminal","ellipsis_in_string"]}
for kind,key,zh,fr in items:
    z = strip(zh).strip(); f = strip(fr).strip()
    if not z or not f: continue
    fe = f[-1] in ".!?…"; ze = z[-1] in END
    if fe and not ze: problems["fr_end_zh_no_end"].append((kind,key,zh,fr))
    if (not fe) and ze: problems["fr_no_end_zh_end"].append((kind,key,zh,fr))
    if f.endswith("...") and not z.endswith("……") and not z.endswith("…"): problems["fr_ellipsis_zh_diff"].append((kind,key,zh,fr))
    if z.startswith("……") and not f.startswith("..."): problems["zh_lead_ellipsis_fr_not"].append((kind,key,zh,fr))
    if z.count("……") >= 3: problems["multi_ellipsis"].append((kind,key,zh,fr))
    if z.count("“") != z.count("”"): problems["quote_imbalance"].append((kind,key,zh,fr))
    if re.search(r"：[^0-9]", z) and kind=="string": pass
    if re.search(r"[。！？…][。！？…]", z): problems["double_terminal"].append((kind,key,zh,fr))
out=[]
for name,lst in problems.items():
    out.append("[%s] %d 条" % (name, len(lst)))
    for kind,key,zh,fr in lst[:10]:
        out.append("    %s %s" % (kind,key))
        out.append("      FR: " + fr[:110])
        out.append("      ZH: " + zh[:110])
    out.append("")
io.open(os.path.join(BASE,"data","qa_punct2_report.txt"),"w",encoding="utf-8",newline="\n").write("\n".join(out)+"\n")
print("done")
