# -*- coding: utf-8 -*-
import glob, io, os, re, zlib, codecs, json

GAME = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
TL = GAME + "tl/chinese/"
pat = re.compile(r'Action\(\s*"((?:[^"\\]|\\.)*)"')

names = {}
for fn in glob.glob(GAME + "*.rpyc"):
    try:
        raw = zlib.decompress(io.open(fn, "rb").read()).decode("utf-8", "replace")
    except Exception:
        continue
    for m in pat.finditer(raw):
        s = m.group(1).replace('\\"', '"').replace("\\\\", "\\")
        if s not in names:
            names[s] = os.path.basename(fn)

olds = set()
for fn in glob.glob(TL + "*.rpy"):
    for line in codecs.open(fn, encoding="utf-8", errors="replace"):
        line = line.strip()
        if line.startswith(u'old "'):
            olds.add(line[5:-1])

missing = sorted(n for n in names if n not in olds)
print("actions", len(names), "missing", len(missing))
io.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/actions_missing.json", "w", encoding="utf-8").write(
    json.dumps(missing, ensure_ascii=False, indent=1))
for s in missing[:40]:
    print(s.encode("utf-8"))
