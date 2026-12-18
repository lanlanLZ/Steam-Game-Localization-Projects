# -*- coding: utf-8 -*-
"""Quality/coverage analysis for the zh translation set. Writes UTF-8 report."""
import io, json, random, re, sys, collections

T = json.load(io.open("data/zz_template.json", encoding="utf-8"))
Z = json.load(io.open("data/zh_blocks.json", encoding="utf-8"))
t_dia = {r["id"]: r for r in T if r["type"] == "dialogue"}
z_dia = {r["id"]: r for r in Z if r["type"] == "dialogue"}
t_str = {r["fr"]: r for r in T if r["type"] == "string"}
z_str = {r["fr"]: r for r in Z if r["type"] == "string"}

out = io.open("data/analysis.txt", "w", encoding="utf-8", newline="\n")

def w(*a):
    out.write(" ".join(str(x) for x in a) + "\n")

w("## coverage")
w("dialogue: template %d, zh %d, missing %d, stale %d" % (
    len(t_dia), len(z_dia), len([i for i in t_dia if i not in z_dia]),
    len([i for i in z_dia if i not in t_dia])))
w("strings : template %d, zh %d, missing %d, stale %d" % (
    len(t_str), len(z_str), len([f for f in t_str if f not in z_str]),
    len([f for f in z_str if f not in t_str])))
w("")
w("## missing strings in zh (will show as source-language text)")
for fr in t_str:
    if fr not in z_str:
        r = t_str[fr]
        w("  %s:%s  old=%r" % (r["source"], r["line"], fr))
w("")
w("## stale strings in zh (no longer referenced)")
for fr in z_str:
    if fr not in t_str:
        r = z_str[fr]
        w("  %s:%s  old=%r zh=%r" % (r["source"], r["line"], fr, r["zh"]))

CJK = re.compile(r"[\u4e00-\u9fff]")
def cjk(s):
    return len(CJK.findall(s))

w("")
w("## per-file zh/fr char ratio (dialogue)")
rows = []
for f in sorted(set(r["file"] for r in t_dia.values())):
    ids = [i for i in t_dia if t_dia[i]["file"] == f]
    frn = sum(len(t_dia[i]["fr"]) for i in ids)
    zhn = sum(cjk(z_dia[i]["zh"]) for i in ids if i in z_dia)
    rows.append((round(zhn / max(1, frn), 3), len(ids), frn, zhn, f))
rows.sort()
for r in rows:
    w("ratio=%.3f n=%3d fr=%6d zh=%6d %s" % r)
tot_fr = sum(r[2] for r in rows); tot_zh = sum(r[3] for r in rows)
w("TOTAL fr chars=%d zh cjk=%d ratio=%.3f" % (tot_fr, tot_zh, tot_zh / tot_fr))

w("")
w("## term counts")
allfr = "\n".join(r["fr"] for r in T)
allzh = "\n".join(r["zh"] for r in Z)
frt = ["démoniste", "démon", "Maître", "maître", "Ordre", "pacte", "chimère", "chimerique",
       "sceau", "magie", "mana", "guilde", "académie", "Baal", "Lucy", "Marian", "Sradiff",
       "Auraly", "Storl", "Magni", "Rose", "Siegfried", "Lola", "templier", "inquisiteur"]
w("FR counts: " + ", ".join("%s=%d" % (t, len(re.findall(t, allfr, re.I))) for t in frt))
zht = ["驱魔", "恶魔", "恶魔使", "召唤", "术士", "法师", "大师", "师父", "老师", "教团", "教派",
       "结社", "公会", "契约", "魔契", "印记", "魔法", "魔力", "巴尔", "露西", "玛丽安",
       "斯图尔", "斯托尔", "奥拉里", "神殿", "骑士", "审判"]
w("ZH counts: " + ", ".join("%s=%d" % (t, len(re.findall(t, allzh))) for t in zht))

w("")
w("## sample dialogue blocks")
random.seed(11)
ids = sorted(t_dia)
for i in random.sample(ids, 30):
    r = t_dia[i]
    z = z_dia.get(i)
    w("--- %s:%s [%s]" % (r["source"], r["line"], r["speaker"]))
    w("FR %s" % r["fr"])
    w("ZH %s" % (z["zh"] if z else "<none>"))

w("")
w("## sample strings")
ks = sorted(t_str)
for fr in ks[:: max(1, len(ks) // 30)]:
    z = z_str.get(fr)
    w("S FR %r" % fr)
    w("  ZH %r" % (z["zh"] if z else None))
out.close()
print("wrote data/analysis.txt")
