import json, struct, os
import patch_assets as P

HITS = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
ORIG_DIR = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
NEW_DIR = r"__WORKSPACE__\patch_out\35MM_Data"

def pad4(n): return (4 - n % 4) % 4

cache = {}
def load(d, f):
    k = (d, f)
    if k not in cache:
        cache[k] = open(os.path.join(d, f), "rb").read()
    return cache[k]

# patched parse cache per file
newinfo = {}
def parse_new(f):
    if f not in newinfo:
        newinfo[f] = {o["path_id"]: o for o in P.parse_sf(load(NEW_DIR, f))["objs"]}
    return newinfo[f]

bad = g132 = ok = 0
for h in HITS:
    f = h["file"]; pid = h["obj"][0]; cls = h["obj"][1]
    start, end = h["obj"][3], h["obj"][4]
    ob_o = load(ORIG_DIR, f)[start:end]
    l_off = h["pos"] - start
    orig_len = struct.unpack("<i", ob_o[l_off:l_off+4])[0]
    s_off = l_off + 4
    assert s_off % 4 == 0, (f, pid, s_off)
    o = parse_new(f).get(pid)
    if o is None:
        bad += 1; print("MISSING", f, pid); continue
    raw_n = load(NEW_DIR, f)
    ob_n = raw_n[o["byte_start"]:o["byte_start"]+o["byte_size"]]
    zh = h["zh"]; zb = zh.encode("utf-8")
    blob = struct.pack("<i", len(zb)) + zb + b"\x00" * pad4(len(zb))
    exp = ob_o[:l_off] + blob + ob_o[s_off + orig_len + pad4(orig_len):]
    if cls == 132:
        # font pair replaced at end-30
        pair = struct.unpack("<ii", exp[-30:-22])
        exp = exp[:-30] + struct.pack("<ii", 0, 0) + exp[-22:]
        ob_n2 = ob_n[:-30] + struct.pack("<ii", 0, 0) + ob_n[-22:]
        if exp == ob_n2:
            g132 += 1; continue
    elif exp == ob_n:
        ok += 1; continue
    bad += 1
    if bad <= 5:
        print("MISMATCH", f, pid, cls, len(exp), len(ob_n), repr(h["raw"][:40]))
print("ok", ok, "g132_ok", g132, "bad", bad, "total", len(HITS))
