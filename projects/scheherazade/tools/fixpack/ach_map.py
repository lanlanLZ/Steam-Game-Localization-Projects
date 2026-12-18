# -*- coding: utf-8 -*-
import zlib, re, os, io, collections

GAME = r"__STEAM_DIR__/steamapps/common/Scheherazade/game"

def load(p):
    return zlib.decompress(open(p, "rb").read())

def strings(raw):
    return [s.decode("latin-1") for s in re.findall(rb"[\x20-\x7e]{3,}", raw)]

files = {}
for n in os.listdir(GAME):
    if n.endswith(".rpyc"):
        files[n] = strings(load(os.path.join(GAME, n)))

# 1) achievements registered in steam.rpyc
reg = collections.OrderedDict()
if "steam.rpyc" in files:
    joined = "\n".join(files["steam.rpyc"])
    for m in re.finditer(r"achievementsList\.append\('([^']+)'\)", joined):
        reg[m.group(1)] = True

# 2) all SetAchievement literals across files
set_lit = collections.defaultdict(set)
set_dyn = collections.defaultdict(set)
for n, ss in files.items():
    j = "\n".join(ss)
    for m in re.finditer(r"steamApi\.SetAchievement\('([^']+)'\)", j):
        set_lit[m.group(1)].add(n)
    for m in re.finditer(r"steamApi\.SetAchievement\('([^']*)'\s*\+", j):
        set_dyn[m.group(1)].add(n)

out = io.open("ach_map.txt", "w", encoding="utf-8")
out.write("=== registered in steam.rpyc: %d ===\n" % len(reg))
for k in reg:
    src = sorted(set_lit.get(k, []))
    out.write("%-34s %s\n" % (k, ",".join(src) if src else "*** NEVER SET (literal) ***"))
out.write("\n=== IDs set but NOT registered ===\n")
for k in sorted(set_lit):
    if k not in reg:
        out.write("%-34s %s\n" % (k, ",".join(sorted(set_lit[k]))))
out.write("\n=== dynamic prefixes ===\n")
for k, v in sorted(set_dyn.items()):
    out.write("%-34r %s\n" % (k, ",".join(sorted(v))))
out.write("\n=== count summary ===\n")
out.write("registered=%d set_literal_unique=%d never_set=%d unregistered=%d\n" % (
    len(reg), len(set_lit),
    sum(1 for k in reg if k not in set_lit),
    sum(1 for k in set_lit if k not in reg)))
out.close()
print("done")
