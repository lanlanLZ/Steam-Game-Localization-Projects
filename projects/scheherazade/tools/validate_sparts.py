# -*- coding: utf-8 -*-
"""Validate one translated string part against its schunk."""
import io, json, os, re, sys, collections

try:
    string_types = (str, unicode)  # Python 2: json returns unicode
except NameError:
    string_types = (str,)

BASE = r"__WORKSPACE__\cn_all"
idx = sys.argv[1] if len(sys.argv) > 1 else ""
idx3 = "%03d" % int(idx)

schunk = json.load(io.open(os.path.join(BASE, "schunks", "schunk_%s.json" % idx3), encoding="utf-8"))
part_p = os.path.join(BASE, "sparts", "spart_%s.json" % idx3)
if not os.path.exists(part_p):
    print("spart_%s: MISSING" % idx3)
    sys.exit(1)
part = json.load(io.open(part_p, encoding="utf-8"))

src = {}
for e in schunk:
    src[e["key"]] = e["text"]

tag_re = re.compile(r"\{[^{}]*\}|\[[^\]]*\]")
bad = []

missing = [k for k in src if k not in part]
extra = [k for k in part if k not in src]
if missing:
    bad.append("missing=%d %s" % (len(missing), missing[:5]))
if extra:
    bad.append("extra=%d %s" % (len(extra), extra[:5]))

for k, zh in part.items():
    en = src.get(k)
    if en is None:
        continue
    if not isinstance(zh, string_types) or not zh.strip():
        bad.append("empty:%s" % k)
        continue
    if zh.strip() == en.strip():
        bad.append("same:%s" % k)
    if re.search(u"[\x00-\x08\x0b\x0c\x0e-\x1f]", zh):
        bad.append("ctrl:%s" % k)
    if u"\\" in zh:
        bad.append("backslash:%s" % k)
    if u'"' in zh:
        bad.append("ascii-quote:%s" % k)
    a = collections.Counter(tag_re.findall(en))
    b = collections.Counter(tag_re.findall(zh))
    if a != b:
        bad.append("tag:%s en=%s zh=%s" % (k, dict(a), dict(b)))
    if en.count(u"\n") != zh.count(u"\n"):
        bad.append("nl:%s" % k)

print("spart_%s: %d/%d keys ok, issues=%d" % (idx3, len(src) - len(missing), len(src), len(bad)))
for b in bad[:12]:
    print("  " + b)
sys.exit(1 if bad else 0)
