# -*- coding: utf-8 -*-
import json, re, os
BASE = r"__WORKSPACE__"
src = json.load(open(os.path.join(BASE, "dlc_keys.json"), encoding="utf-8"))
zh = json.load(open(os.path.join(BASE, "dlc_zh.json"), encoding="utf-8"))

pats = {
    "doubled char": r"(的的|了了|是是|在在|我我|你你|他他)",
    "double punct": r"(。。|，，|！！|？？|……。|。？|，。)",
    "space before punct": r"\s+[，。！？：；]",
    "halfwidth punct in sent": r"[\u4e00-\u9fff][,.!?;:][\u4e00-\u9fff]",
    "term 生命值": r"生命值|血量|血条",
    "term 魔法值": r"魔法值|魔力值",
    "term 轮/回合": r"轮合|回合制",
    "term 等级": r"级别|等级数",
    "missed 酒馆老板": r"(?<!酒馆)老板：(?!老板)",
    "untranslated 的的": r"的了",
    "start punct": r"^[，。、；：]",
    "latin word": r"[A-Za-z]{2,}",
}
for name, p in pats.items():
    hits = [(k, src[k][1], zh[k]) for k in zh if re.search(p, zh[k])]
    if hits:
        print("== %s: %d" % (name, len(hits)))
        for k, en, z in hits[:25]:
            print("   %s\n      EN: %s\n      ZH: %s" % (k, en, z))

# keys whose ZH ends without sentence punctuation but EN ends with one
endmap = {".": "。", "!": "！", "?": "？"}
odd = []
for k in zh:
    en, z = src[k][1].strip(), zh[k].strip()
    if not en or not z:
        continue
    if en[-1] in ".!?" and z[-1] not in "。！？…":
        odd.append((k, en, z))
print("== EN ends with sentence punct but ZH does not: %d" % len(odd))
for k, en, z in odd[:40]:
    print("   %s\n      EN: %s\n      ZH: %s" % (k, en, z))
