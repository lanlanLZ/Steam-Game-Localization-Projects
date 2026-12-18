# -*- coding: utf-8 -*-
import zlib, io, re, glob, os

base = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
out = []
pats = [r'"[*] "', r"\* ", r"tooltip", r"Tooltip"]
for fn in glob.glob(base + "*.rpyc"):
    try:
        raw = zlib.decompress(io.open(fn, "rb").read()).decode("utf-8", "replace")
    except Exception:
        continue
    if '"[*] "' in raw or "tooltip" in raw.lower():
        hit = raw.find('"[*] "')
        if hit >= 0:
            out.append((os.path.basename(fn), 1, raw[max(0, hit - 500):hit + 400]))
        elif "tooltip" in raw.lower():
            hit = raw.lower().find("tooltip")
            out.append((os.path.basename(fn), 2, raw[max(0, hit - 400):hit + 400]))

with io.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/ctx_star.txt", "w", encoding="utf-8") as f:
    for name, kind, ctx in out[:12]:
        f.write(u"===== %s kind=%d\n%s\n\n" % (name, kind, ctx))
print("files", len(out))
