import UnityPy, struct, sys
env = UnityPy.load(r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\level1")
sf = env.file
raw_map = {}
for pid,obj in sf.objects.items():
    try: raw_map[pid] = obj.get_raw_data()
    except Exception: pass

def pp(raw, off): return struct.unpack_from('<iq', raw, off)
def rstr(raw, off):
    n = struct.unpack_from('<i', raw, off)[0]
    s = raw[off+4:off+4+n].decode('utf-8','replace'); return s, off+4+n
def ralign(raw, off):
    # Unity string: after bytes, pad to 4
    n = struct.unpack_from('<i', raw, off-4-n if False else 0)
    return off

def read_str(raw, off):
    n = struct.unpack_from('<i', raw, off)[0]
    s = raw[off+4:off+4+n].decode('utf-8','replace')
    off2 = off+4+n
    off2 = (off2 + 3) & ~3
    return s, off2

labels = []
loc = []
for pid,obj in sf.objects.items():
    if obj.type.name != 'MonoBehaviour': continue
    raw = raw_map.get(pid)
    if not raw or len(raw) < 40: continue
    fid, spid = pp(raw, 16)
    if spid == 401:
        off = 32
        off += 12  # mMat
        off += 16  # mColor
        off += 4   # mPivot
        off += 4   # mDepth
        ffid, fpid = pp(raw, off); off += 12
        try: txt, _ = read_str(raw, off)
        except Exception: txt = '<err>'
        labels.append((pid, ffid, fpid, txt))
    elif spid == 378:
        off = 32
        try: key, off = read_str(raw, off)
        except Exception: key = '<err>'
        try: sh, off = read_str(raw, off)
        except Exception: sh = '<err>'
        loc.append((pid, key, sh))

print("labels:", len(labels), " labelLoc:", len(loc))
from collections import Counter
print("font refs:", Counter((f,p) for _,f,p,_ in labels))
for pid,f,p,t in labels[:60]:
    print(pid, (f,p), repr(t)[:80])
print("---- loc keys ----")
for pid,k,s in loc[:80]:
    print(pid, s, k)
