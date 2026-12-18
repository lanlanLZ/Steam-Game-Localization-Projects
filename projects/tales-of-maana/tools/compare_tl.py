# -*- coding: utf-8 -*-
"""Compare existing translation set against canonical template set."""
import io, json, sys, collections

TEMPLATE = json.load(io.open(sys.argv[1], encoding="utf-8"))
CURRENT = json.load(io.open(sys.argv[2], encoding="utf-8"))

t_dia = {r["id"]: r for r in TEMPLATE if r["type"] == "dialogue"}
c_dia = {r["id"]: r for r in CURRENT if r["type"] == "dialogue"}
t_str = {r["fr"]: r for r in TEMPLATE if r["type"] == "string"}
c_str = {r["fr"]: r for r in CURRENT if r["type"] == "string"}

missing = [r for i, r in t_dia.items() if i not in c_dia]
stale = [r for i, r in c_dia.items() if i not in t_dia]
dup_zh = [i for i, n in collections.Counter(r["id"] for r in CURRENT if r["type"] == "dialogue").items() if n > 1]

print("dialogue: template %d, current %d, missing(no zh) %d, stale(extra zh) %d, dup %d"
      % (len(t_dia), len(c_dia), len(missing), len(stale), len(dup_zh)))
print("strings : template %d, current %d, missing %d, extra %d"
      % (len(t_str), len(c_str), len([k for k in t_str if k not in c_str]),
         len([k for k in c_str if k not in t_str])))

byfile = collections.Counter()
for r in missing:
    byfile[r["file"]] += 1
print("\n-- missing zh by file (template has no zh translation) --")
for f, n in byfile.most_common(20):
    print("%4d %s" % (n, f))

print("\n-- sample missing (fr) --")
for r in missing[:15]:
    print("%s:%s %r" % (r["source"], r["line"], r["fr"][:110]))

print("\n-- stale zh ids (template no longer has them) sample --")
for r in stale[:15]:
    print("%s:%s zh=%r" % (r["source"], r["line"], r["zh"][:80]))

# per-file stats on template: blocks and chars
print("\n-- template per-file dialogue blocks/chars --")
agg = collections.defaultdict(lambda: [0, 0])
for r in TEMPLATE:
    if r["type"] == "dialogue":
        a = agg[r["file"]]
        a[0] += 1
        a[1] += len(r["fr"])
for f in sorted(agg, key=lambda x: -agg[x][1]):
    print("%5d blocks %7d chars  %s" % (agg[f][0], agg[f][1], f))
