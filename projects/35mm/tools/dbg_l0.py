import struct
import patch_assets as P
O = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data\level0"
N = r"__WORKSPACE__\patch_out\35MM_Data\level0"
ro = open(O,"rb").read(); rn = open(N,"rb").read()
io, info_n = P.parse_sf(ro), P.parse_sf(rn)
print("orig size", len(ro), "meta", io["meta_size"], "data_off", io["data_off"], "count", len(io["objs"]))
print("new  size", len(rn), "meta", info_n["meta_size"], "data_off", info_n["data_off"], "count", len(info_n["objs"]))
print("orig sum", sum(o["byte_size"] for o in io["objs"]), "max_end", max(o["byte_start"]+o["byte_size"] for o in io["objs"]))
print("new  sum", sum(o["byte_size"] for o in info_n["objs"]), "max_end", max(o["byte_start"]+o["byte_size"] for o in info_n["objs"]))
# find pid 27907 entries
for label, inf in (("orig", io), ("new", info_n)):
    e = [o for o in inf["objs"] if o["path_id"] == 27907]
    print(label, "entries for 27907:", e)
# locate zh in new file
zh = "*躲在帶襯墊的夾克後面*".encode()
pos = rn.find(zh)
print("zh found at", pos)
if pos > 0:
    for o in info_n["objs"]:
        if o["byte_start"] <= pos < o["byte_start"]+o["byte_size"]:
            print("containing object:", o)
# print first 5 new objects and the raw bytes there
for o in info_n["objs"][:3]:
    print(o, rn[o["byte_start"]:o["byte_start"]+min(40,o["byte_size"])].hex())
