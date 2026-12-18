# -*- coding: utf-8 -*-
import json, re, os
BASE = r"__WORKSPACE__"
src = json.load(open(os.path.join(BASE, "dlc_keys.json"), encoding="utf-8"))
zh = json.load(open(os.path.join(BASE, "dlc_zh.json"), encoding="utf-8"))

print("len:", len(zh))
print("ellipsis entries:", [(k, zh[k], src[k][1]) for k in zh if zh[k] in ("……", "...")])

# any value containing latin letters
lat = re.compile(r"[A-Za-z]")
hits = [(k, src[k][1], zh[k]) for k in zh if lat.search(zh[k])]
print("values with latin letters:", len(hits))
for h in hits:
    print("  ", h)

# suspicious: value identical to English source (untranslated)
same = [(k, src[k][1]) for k in zh if src[k][1] and zh[k].strip() == src[k][1].strip()]
print("identical to source:", same)

# XML escape check
badxml = [k for k in zh if re.search(r"[&<>]", zh[k])]
print("xml chars:", badxml)

# trailing/leading whitespace mismatch
ws = [(k, repr(src[k][1][-3:]), repr(zh[k][-3:])) for k in zh if src[k][1].endswith("\n") != zh[k].endswith("\n")]
print("newline mismatch:", ws)

# length outliers
long_short = [(k, src[k][1], zh[k]) for k in zh if src[k][1] and len(zh[k]) > 4 * len(src[k][1]) + 12]
print("suspiciously long translations:", long_short)
