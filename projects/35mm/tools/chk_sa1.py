import struct, sys
sys.path.insert(0, r"__PROJECT_ROOT__\04_工具")
import patch_assets as P
for label, path in [
    ("v2_test", r"__WORKSPACE__\35MM_test\35MM_Data\sharedassets1.assets"),
    ("orig", r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data\sharedassets1.assets"),
]:
    raw = open(path, "rb").read()
    info = P.parse_sf(raw)
    objs = info["objs"]
    ends = [o["byte_start"] + o["byte_size"] for o in objs]
    sizes = sorted(objs, key=lambda o: -o["byte_size"])[:5]
    print(label, "filesize", len(raw), "data_off", info["data_off"], "meta", info["meta_size"],
          "table_off", info["table_off"], "objs", len(objs), "sum_sizes", sum(o["byte_size"] for o in objs),
          "max_end", max(ends))
    print("   top sizes", [(o["path_id"], o["class_id"], o["byte_size"]) for o in sizes])
    print("   ends>441003930:", [e for e in ends if e > 441003930][:5])
    print("   data area size", len(raw) - info["data_off"])
