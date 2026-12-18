import sys, struct, os, collections
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\fonttools_pkg")
import UnityPy
from fontTools.ttLib import TTFont
import io

GAME = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"

def script_names(sf):
    out = {}
    for o in sf.objects.values():
        if o.type.name == "MonoScript":
            try:
                out[o.path_id] = o.read_typetree().get("m_ClassName", "")
            except Exception:
                pass
    return out

cache = {}
def get_font(path, pid):
    key = (path, pid)
    if key in cache:
        return cache[key]
    env = UnityPy.load(path)
    sf = list(env.files.values())[0]
    o = sf.objects.get(pid)
    cmap = set()
    if o is not None and o.type.name == "Font":
        t = o.read_typetree()
        data = bytes(t["m_FontData"])
        f = TTFont(io.BytesIO(data))
        cmap = set(f.getBestCmap().keys())
        f.close()
    cache[key] = cmap
    return cmap

def main():
    total_missing = collections.Counter()
    for lvl in ("level2", "level3", "level4"):
        p = os.path.join(GAME, lvl)
        env = UnityPy.load(p)
        sf = list(env.files.values())[0]
        sn = script_names(sf)
        ext = [e.path for e in sf.externals]
        for pid, o in sf.objects.items():
            if o.type.name != "MonoBehaviour":
                continue
            raw = o.get_raw_data()
            if len(raw) < 260:
                continue
            fid, spid = struct.unpack_from("<iq", raw, 16)
            cls = sn.get(spid) if fid == 0 else ""
            if cls != "Text":
                continue
            n = struct.unpack_from("<i", raw, 252)[0]
            if n <= 0 or n > 4000:
                continue
            s = raw[256:256 + n].decode("utf-8", "ignore")
            chars = {c for c in s if ord(c) > 0x2E80}
            if not chars:
                continue
            ffid, fpid = struct.unpack_from("<iq", raw, 196)
            if ffid == 0:
                fpath = p
            elif 0 < ffid <= len(ext):
                fpath = os.path.join(GAME, os.path.basename(ext[ffid - 1]))
            else:
                fpath = None
            if not fpath or not os.path.exists(fpath):
                print("  font unresolved", lvl, pid, ffid, fpid)
                continue
            cmap = get_font(fpath, fpid)
            miss = chars - {chr(c) for c in cmap}
            if miss:
                total_missing.update(miss)
                print(f"MISSING {lvl} pid={pid} font={os.path.basename(fpath)}:{fpid} chars={''.join(sorted(miss))} text={s[:40]!r}")
    print("total missing chars:", len(total_missing), "".join(sorted(total_missing)))

if __name__ == "__main__":
    main()
