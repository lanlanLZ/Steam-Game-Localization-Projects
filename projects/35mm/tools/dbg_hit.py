import json, struct, os
import patch_assets as P
HITS = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
ORIG_DIR = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"; NEW_DIR = r"__WORKSPACE__\patch_out\35MM_Data"
def pad4(n): return (4 - n % 4) % 4
h = [x for x in HITS if x["pc_id"] in ("27627","27907") or True][0]
for h in HITS:
    if h["pc_id"] == 27627: break
print({k: h[k] for k in ("pc_id","file","pos","off","length","obj")}, repr(h["raw"]), "ZH", h["zh"][:30])
f = h["file"]; pid, cls, tid, start, end = h["obj"]
raw_o = open(os.path.join(ORIG_DIR, f), "rb").read(); raw_n = open(os.path.join(NEW_DIR, f), "rb").read()
ob_o = raw_o[start:end]
info_n = P.parse_sf(raw_n)
ob_n = None
for o in info_n["objs"]:
    if o["path_id"] == pid:
        ob_n = raw_n[o["byte_start"]:o["byte_start"]+o["byte_size"]]; break
print("obj orig size", len(ob_o), "new size", len(ob_n))
l_off = h["pos"] - start; s_off = h["off"] - start
print("local lenfield off", l_off, "local str off", s_off, "orig len field", struct.unpack("<i", ob_o[l_off:l_off+4])[0])
print("orig hex head:", ob_o[:20].hex())
print("orig around string end:", ob_o[s_off+ (h['length'])-6 : s_off + h['length'] + 8].hex())
print("new  around string end:", ob_n[s_off+len(h['zh'])-6 : s_off + len(h['zh'].encode())+8].hex())
print("orig tail 30:", ob_o[-30:].hex(), "new tail 30:", ob_n[-30:].hex())
print("new len field", struct.unpack("<i", ob_n[l_off:l_off+4])[0] if l_off+4<=len(ob_n) else None)
