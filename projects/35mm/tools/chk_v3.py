import json, struct, os
import patch_assets as P

HITS = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
ORIG_DIR = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
NEW_DIR = r"__WORKSPACE__\patch_out\35MM_Data"

def pad4(n): return (4 - n % 4) % 4

orig_cache, new_cache = {}, {}
def load(d, f):
    c = orig_cache if d == ORIG_DIR else new_cache
    if f not in c:
        c[f] = open(os.path.join(d, f), "rb").read()
    return c[f]

bad = 0; checked = 0
by_file = {}
for h in HITS:
    f = h["file"]; pid, cls, tid, start, end = h["obj"]
    raw_o = load(ORIG_DIR, f); raw_n = load(NEW_DIR, f)
    ob_o = raw_o[start:end]
    info_n = P.parse_sf(raw_n)
    # find new object by path_id
    ob_n = None
    for o in info_n["objs"]:
        if o["path_id"] == pid:
            ob_n = raw_n[o["byte_start"]:o["byte_start"]+o["byte_size"]]; break
    if ob_n is None:
        bad += 1; print("MISSING OBJ", f, pid); continue
    l_off = h["pos"] - start          # local offset of length field
    s_off = h["off"] - start          # local offset of string
    zh = h["zh"]
    blob = struct.pack("<i", len(zh)) + zh.encode("utf-8")
    blob += b"\x00" * pad4(len(zh))
    ob_o_prefix = ob_o[:l_off]
    ob_o_suffix = ob_o[s_off + len(ob_o[s_off:s_off+0]) : ]  # placeholder
    tail_start = s_off + h["length"] + pad4(h["length"])
    suffix = ob_o[tail_start:]
    exp = ob_o_prefix + blob + suffix
    if exp == ob_n:
        checked += 1; continue
    # class-132: font pair replaced
    if cls == 132 and len(exp) == len(ob_n):
        # expected pair at exp end-30
        pairnew = struct.unpack("<ii", exp[-30:-22])
        exp2 = exp[:]
        exp2 = exp2[:len(exp2)-30] + struct.pack("<ii", 0, 0) + exp2[len(exp2)-22:]
        pair_n = struct.unpack("<ii", ob_n[-30:-22])
        if exp2 == ob_n[:len(ob_n)-30] + struct.pack("<ii", 0, 0) + ob_n[len(ob_n)-22:]:
            checked += 1
            by_file.setdefault(f, [0, 0]); by_file[f][1] += 1
            continue
    bad += 1
    by_file.setdefault(f, [0, 0]); by_file[f][0] += 1
    if bad <= 5:
        print("MISMATCH", f, pid, cls, len(exp), len(ob_n), repr(h["raw"][:40]))
print("checked", checked, "bad", bad)
for f, (b, g) in sorted(by_file.items()):
    print(f, "bad", b, "font132ok", g)
