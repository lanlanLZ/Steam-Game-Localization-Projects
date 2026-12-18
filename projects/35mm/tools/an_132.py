import struct
import patch_assets as P
def pad4(n): return (4 - n % 4) % 4
raw = open(r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data\level0", "rb").read()
info = P.parse_sf(raw)
data_off = info["data_off"]
objs = info["objs"]
shown = 0
for o in objs:
    if o["class_id"] != 132: continue
    b0 = data_off + o["byte_start"]
    ob = raw[b0:b0+o["byte_size"]]
    ln = struct.unpack("<i", ob[12:16])[0]
    if ln <= 0 or ln > 600: continue
    text = ob[16:16+ln]
    try: t = text.decode("utf-8")
    except Exception: continue
    if not any(c.isalpha() for c in t): continue
    fo = 16 + ln + pad4(ln) + 20
    mid = ob[16+ln+pad4(ln):16+ln+pad4(ln)+20]
    tail = ob[fo+8:]
    i16a, i16b, u32 = struct.unpack("<HH I", mid[:8])
    f1, f2 = struct.unpack("<ff", mid[8:16])
    f3 = struct.unpack("<f", mid[16:20])[0]
    print(f"pid={o['path_id']:6d} sz={o['byte_size']:3d} t={t[:36]!r}")
    print(f"   mid={mid.hex()} a={i16a} b={i16b} u32={u32} f@8={f1:.3f} f@12={f2:.3f} f@16={f3:.3f}")
    print(f"   tail={tail.hex()}")
    shown += 1
    if shown >= 12: break
