import struct, collections
import patch_assets as P
DATA = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
def pad4(n): return (4 - n % 4) % 4
files = ["level0","level1","level2","level12","level13","level14","level16","sharedassets0.assets","sharedassets1.assets","sharedassets13.assets","resources.assets","mainData"]
mid_pos = collections.defaultdict(collections.Counter)
tail_pos = collections.defaultdict(collections.Counter)
total = 0
for fn in files:
    import os
    p = os.path.join(DATA, fn)
    raw = open(p,"rb").read()
    info = P.parse_sf(raw); do = info["data_off"]
    for o in info["objs"]:
        if o["class_id"] != 132: continue
        b0 = do+o["byte_start"]; ob = raw[b0:b0+o["byte_size"]]
        if len(ob) < 50: continue
        ln = struct.unpack("<i", ob[12:16])[0]
        if ln <= 0 or 16+ln+pad4(ln)+50 != len(ob): 
            continue
        mid = ob[16+ln+pad4(ln):16+ln+pad4(ln)+20]
        tail = ob[-22:]
        total += 1
        for i in range(0, 20, 4):
            mid_pos[i][mid[i:i+4].hex()] += 1
        for i in range(0, 22, 2):
            tail_pos[i][tail[i:i+2].hex()] += 1
print("total class132 text objects:", total)
for i in range(0,20,4):
    print(f"mid[{i}:{i+4}]", mid_pos[i].most_common(6))
for i in range(0,22,2):
    print(f"tail[{i}:{i+2}]", tail_pos[i].most_common(6))
