# -*- coding: utf-8 -*-
"""Normalize inconsistent proper-noun spellings across all part files (in place)."""
import io, json, glob, os

BASE = r"__WORKSPACE__\cn_all"
MAP = [
    (u"那拉卡", u"那罗迦"),
    (u"祖勒·赞", u"祖尔·阿尔·赞"),
    (u"菲利克斯", u"费利克斯"),
    (u"图兰大学", u"杜兰大学"),
    (u"图兰", u"杜兰"),
    (u"贝加马", u"贝尔加马"),
    (u"鲍威利", u"鲍厄里"),
    (u"黑手号", u"黑缅因号"),
    (u"帕加马", u"帕加马"),
]

changed = 0
files = 0
for p in sorted(glob.glob(os.path.join(BASE, "parts", "*.json"))):
    d = json.load(io.open(p, encoding="utf-8"))
    hit = False
    for k, v in d.items():
        nv = v
        for a, b in MAP:
            if a in nv and a != b:
                nv = nv.replace(a, b)
        if nv != v:
            d[k] = nv
            changed += 1
            hit = True
    if hit:
        open(p, "wb").write(json.dumps(d, ensure_ascii=False, indent=0).encode("utf-8"))
        files += 1
print("changed_values=%d files=%d" % (changed, files))
