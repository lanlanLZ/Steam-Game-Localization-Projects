# -*- coding: utf-8 -*-
"""Validate one final-part translation against its fchunk."""
import io, json, os, re, sys, collections

BASE = r"__WORKSPACE__\cn_all"
try:
    string_types = (str, unicode)
except NameError:
    string_types = (str,)

idx3 = "%03d" % int(sys.argv[1] if len(sys.argv) > 1 else "0")
schunk = json.load(io.open(os.path.join(BASE, "fchunks", "fchunk_%s.json" % idx3), encoding="utf-8"))
p = os.path.join(BASE, "fparts", "fpart_%s.json" % idx3)
if not os.path.exists(p):
    print("fpart_%s: MISSING" % idx3)
    sys.exit(1)
part = json.load(io.open(p, encoding="utf-8"))

src = dict((e["key"], e["text"]) for e in schunk)
bad = []
for k in src:
    if k not in part:
        bad.append("missing:%s" % k)
for k in part:
    if k not in src:
        bad.append("extra:%s" % k)

tag_re = re.compile(r"\{[^{}]*\}|\[[^\]]*\]")
for k, zh in part.items():
    en = src.get(k)
    if en is None:
        continue
    if not isinstance(zh, string_types) or not zh.strip():
        bad.append("empty:%s" % k)
        continue
    if zh.strip() == en.strip():
        bad.append("same:%s" % k)
    if u"\\" in zh:
        bad.append("backslash:%s" % k)
    if u'"' in zh:
        bad.append("quote:%s" % k)
    if collections.Counter(tag_re.findall(en)) != collections.Counter(tag_re.findall(zh)):
        bad.append("tag:%s" % k)
    if en[:3].count(u" ") and not zh.startswith(u" "):
        bad.append("indent:%s" % k)

print("fpart_%s: %d/%d keys ok, issues=%d" % (idx3, len(src) - len([b for b in bad if b.startswith("missing")]), len(src), len(bad)))
for b in bad[:10]:
    print("  " + b)
sys.exit(1 if bad else 0)
