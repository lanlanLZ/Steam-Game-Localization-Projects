import struct
import patch_assets as P
for label, path in [("orig", r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data\level16.assets"),
                    ("new", r"__WORKSPACE__\patch_out\35MM_Data\level16")]:
    raw = open(path, "rb").read()
    info = P.parse_sf(raw)
    objs = info["objs"]
    print(label, "size", len(raw), "meta", info["meta_size"], "data_off", info["data_off"], "table_off", info["table_off"], "count", len(objs))
    print("   first", objs[:2], "last", objs[-2:])
    pids = [o["path_id"] for o in objs]
    print("   max pid", max(pids), "min", min(pids), "sum sizes", sum(o["byte_size"] for o in objs))
    print("   max end", max(o["byte_start"]+o["byte_size"] for o in objs))
    # header raw
    print("   header", struct.unpack(">IIII", raw[:16]))
