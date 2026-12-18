import json, sys
sys.path.insert(0, r"__PROJECT_ROOT__/04_工具")
from patch_assets import parse_sf

DATA = r"__STEAM_DIR__/steamapps/common/35MM/35MM_Data/"
FILES = ["level0", "level1", "level12", "level13"]
words = set(["Continue","New game","Settings","Instructions","Okay","Language","Subtitles",
             "Brightness","Aberration","Camera sens.","Sound","Invert Cam.","Head bob",
             "English","Russian","Wound effect","Reload","Exit","Quit","Back","Resume",
             "Pause","Menu","Save","Load","Photo","Camera","Start","Play","Restart","Rotate","Move","Select","Action","Use -"])
d = json.load(open(r"__PROJECT_ROOT__/03_素材与数据/35mm_analysis/strings_all.json", encoding="utf-8"))
for fn in FILES:
    raw = open(DATA + fn, "rb").read()
    info = parse_sf(raw)
    data_off = info["data_off"]
    objs = sorted([(o["byte_start"], o["byte_start"]+o["byte_size"], o["path_id"], o["class_id"]) for o in info["objs"]])
    print("="*90); print(fn, "data_off", data_off, "objs", len(objs))
    for pos, ln, t in d.get(fn, []):
        if t in words:
            start = pos + 4
            # find object containing this string
            hit = None
            lo, hi = 0, len(objs)
            for s,e,pid,cid in objs:
                if s <= start < e:
                    hit = (pid, cid, e-s, start-s)
                    break
            print("pos=%d len=%d %r -> obj %s" % (pos, ln, t, hit))
