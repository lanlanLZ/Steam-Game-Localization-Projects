import json, struct, os
import patch_assets as P
HITS = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
ORIG_DIR = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
NEW_DIR = r"__WORKSPACE__\patch_out\35MM_Data"
def pad4(n): return (4 - n % 4) % 4
def build_132(ob, new_text, pair):
    ln = struct.unpack("<i", ob[12:16])[0]
    mid = 16 + ln + pad4(ln)
    out = ob[:12] + struct.pack("<i", len(new_text)) + new_text + b"\0" * pad4(len(new_text))
    out += ob[mid:mid+20] + struct.pack("<ii", pair[0], pair[1]) + ob[mid+28:]
    return out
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
groups = {}
for h in HITS:
    key = (h["file"], h["obj"][0])
    groups.setdefault(key, []).append(h)
bad = ok = 0
for (f, pid), hs in sorted(groups.items()):
    cls = hs[0]["obj"][1]; start, end = hs[0]["obj"][3], hs[0]["obj"][4]
    for h in hs[1:]:
        assert (h["obj"][3], h["obj"][4]) == (start, end), (f, pid)
    ob_o = load(ORIG_DIR, f)[start:end]
    info, byid = parse_new(f)
    o = byid.get(pid)
    raw_n = load(NEW_DIR, f)
    b0 = info["data_off"] + o["byte_start"]
    ob_n = raw_n[b0:b0+o["byte_size"]]
    if cls == 132:
        last = hs[-1]
        nt = P.build_replacement(last["raw"], last["zh"])
        exp = build_132(ob_o, nt, (0, 0))
        exp2 = exp[:-30] + struct.pack("<ii", 0, 0)[:0] + exp[-30:] if False else exp[:]
        # compare with pair zeroed on both
        cmp_exp = exp[:-30] + b"\0"*8 + exp[-22:]
        cmp_new = ob_n[:-30] + b"\0"*8 + ob_n[-22:]
        if cmp_exp == cmp_new: ok += 1
        else:
            bad += 1
            if bad <= 6: print("MISMATCH132", f, pid, len(cmp_exp), len(cmp_new), repr(last["raw"][:40]))
    else:
        mods = []
        for h in hs:
            l_off = h["pos"] - start
            ol = struct.unpack("<i", ob_o[l_off:l_off+4])[0]
            nt = P.build_replacement(h["raw"], h["zh"])
            blob = struct.pack("<i", len(nt)) + nt + b"\0" * pad4(len(nt))
            mods.append((l_off, l_off + 4 + ol + pad4(ol), blob))
        exp = ob_o
        for s, e, blob in sorted(mods, key=lambda m: m[0], reverse=True):
            exp = exp[:s] + blob + exp[e:]
        if exp == ob_n: ok += 1
        else:
            bad += 1
            if bad <= 6: print("MISMATCH", f, pid, len(exp), len(ob_n), [repr(h["raw"][:30]) for h in hs])
print("groups", len(groups), "ok", ok, "bad", bad, "hits", len(HITS))
