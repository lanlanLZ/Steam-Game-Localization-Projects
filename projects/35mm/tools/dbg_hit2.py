import json, struct
import patch_assets as P
HITS = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
h = next(x for x in HITS if x["pc_id"] == 289)
f = h["file"]; pid, cls, tid, start, end = h["obj"]
raw_o = open(r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data\\"+f, "rb").read()
raw_n = open(r"__WORKSPACE__\patch_out\35MM_Data\\"+f, "rb").read()
ob_o = raw_o[start:end]
info_n = P.parse_sf(raw_n)
o_n = next(o for o in info_n["objs"] if o["path_id"] == pid)
ob_n = raw_n[o_n["byte_start"]:o_n["byte_start"]+o_n["byte_size"]]
print("orig", len(ob_o), ob_o.hex())
print("new ", len(ob_n), ob_n.hex())
print("new obj table entry", o_n)
print("zh", h["zh"], len(h["zh"]), len(h["zh"].encode()))
