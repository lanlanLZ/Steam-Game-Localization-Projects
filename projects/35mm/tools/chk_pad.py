import json, os, struct
DATA = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
hits = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
files = {}
for h in hits:
    if h["length"] % 4 == 0: continue
    raw = files.setdefault(h["file"], open(os.path.join(DATA, h["file"]), "rb").read())
    off = h["off"]; ln = h["length"]
    after = raw[off+ln:off+ln+8]
    print(f'{h["file"]:18s} cls{h["obj"][1]:3d} len{ln:4d} pad{(-ln)%4}  after={after.hex()}  {h["raw"][:25]!r}')
