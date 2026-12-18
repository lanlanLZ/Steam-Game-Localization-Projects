import struct, sys
sys.path.insert(0, r"__PROJECT_ROOT__/04_工具")
from patch_assets import parse_sf
DATA = r"__STEAM_DIR__/steamapps/common/35MM/35MM_Data/"
def cstr(b, o):
    ln = struct.unpack_from("<i", b, o)[0]
    if ln < 0 or ln > 2000 or o+4+ln > len(b): return None, o
    try: return b[o+4:o+4+ln].decode("utf-8"), o+4+ln
    except: return None, o
for fn in ["level0","level1","level12","level13","sharedassets0.assets","sharedassets1.assets","sharedassets13.assets","resources.assets"]:
    raw = open(DATA+fn,"rb").read()
    info = parse_sf(raw); data_off = info["data_off"]
    tex=[]
    for o in info["objs"]:
        if o["class_id"] != 28: continue
        start = data_off + o["byte_start"]
        name, p = cstr(raw, start)
        if not name: continue
        if p+12 <= len(raw):
            w,h,fmt = struct.unpack_from("<iii", raw, p)
        else: w=h=fmt=0
        if 0 < w <= 4096 and 0 < h <= 4096:
            tex.append((name,w,h,fmt,o["byte_size"],o["path_id"]))
    print("="*90); print(fn, "textures:", len(tex))
    import re
    pat = re.compile(r"(continue|setting|exit|language|bright|subtitle|reload|new.?game|menu|pause|option|invert|wound|sound|camera|instruction|okay|back|resume|quit|eng|rus|lang|knop|button|photo|cross|intro|logo)", re.I)
    for t in tex:
        if pat.search(t[0]):
            print("   %-40r %4dx%-4d fmt=%d size=%d pid=%d" % (t[0], t[1], t[2], t[3], t[4], t[5]))
