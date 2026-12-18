import json, struct, os
import patch_assets as P
HITS = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
ORIG_DIR = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
NEW_DIR = r"__WORKSPACE__\patch_out\35MM_Data"
def pad4(n): return (4 - n % 4) % 4
cache = {}
def load(d, f):
    k = (d, f)
    if k not in cache: cache[k] = open(os.path.join(d, f), "rb").read()
    return cache[k]
newinfo = {}
def parse_new(f):
    if f not in newinfo:
        info = P.parse_sf(load(NEW_DIR, f))
        newinfo[f] = (info, {o["path_id"]: o for o in info["objs"]})
    return newinfo[f]
bad = g132 = ok = 0
for h in HITS:
    f = h["file"]; pid, cls, tid, start, end = h["obj"]
    ob_o = load(ORIG_DIR, f)[start:end]
    l_off = h["pos"] - start
    orig_len = struct.unpack("<i", ob_o[l_off:l_off+4])[0]
    s_off = l_off + 4
    info, byid = parse_new(f)
    o = byid.get(pid)
    if o is None: bad += 1; print("MISSING", f, pid); continue
    raw_n = load(NEW_DIR, f)
    b0 = info["data_off"] + o["byte_start"]
    ob_n = raw_n[b0:b0+o["byte_size"]]
    zb = h["zh"].encode(); blob = struct.pack("<i", len(zb)) + zb + b"\x00"*pad4(len(zb))
    exp = ob_o[:l_off] + blob + ob_o[s_off+orig_len+pad4(orig_len):]
    if cls == 132:
        exp2 = exp[:-30] + struct.pack("<ii", 0, 0) + exp[-22:]
        ob_n2 = ob_n[:-30] + struct.pack("<ii", 0, 0) + ob_n[-22:]
        if exp2 == ob_n2:
            g132 += 1
            pair = struct.unpack("<ii", ob_n[-30:-22])
            if pair[1] != 769: print("PAIR?", f, pid, pair)
            continue
    elif exp == ob_n:
        ok += 1; continue
    bad += 1
    if bad <= 5: print("MISMATCH", f, pid, cls, len(exp), len(ob_n), repr(h["raw"][:40]))
print("ok", ok, "g132_ok", g132, "bad", bad, "total", len(HITS))
