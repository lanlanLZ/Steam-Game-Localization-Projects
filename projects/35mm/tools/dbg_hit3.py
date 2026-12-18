import json, struct
import patch_assets as P
HITS = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
h = next(x for x in HITS if x["file"]=="level0" and x["obj"][0]==27907)
print(h)
f = h["file"]; pid, cls, tid, start, end = h["obj"]
raw_o = open(r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data\\"+f, "rb").read()
raw_n = open(r"__WORKSPACE__\patch_out\35MM_Data\\"+f, "rb").read()
ob_o = raw_o[start:end]
o = next(o for o in P.parse_sf(raw_n)["objs"] if o["path_id"] == pid)
ob_n = raw_n[o["byte_start"]:o["byte_start"]+o["byte_size"]]
print("orig", len(ob_o), ob_o.hex())
print("new ", len(ob_n), ob_n.hex())
print("zh", h["zh"], len(h["zh"].encode()))
l_off = h["pos"] - start; orig_len = struct.unpack("<i", ob_o[l_off:l_off+4])[0]
def pad4(n): return (4-n%4)%4
zb = h["zh"].encode(); blob = struct.pack("<i", len(zb)) + zb + b"\x00"*pad4(len(zb))
s_off = l_off+4
exp = ob_o[:l_off] + blob + ob_o[s_off+orig_len+pad4(orig_len):]
print("exp", len(exp), exp.hex())
