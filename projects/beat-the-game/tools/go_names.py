# -*- coding: utf-8 -*-
"""解析 level4 的 GameObject 名与组件列表。GameObject: i32 count + count*(i32 fid,i64 pid) + i32 layer + string name"""
import sys, json
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

GAME = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"

def read_string(raw, off):
    ln = int.from_bytes(raw[off:off+4], "little")
    if not (0 <= ln < 4096) or off + 4 + ln > len(raw):
        return None, off
    try:
        return raw[off+4:off+4+ln].decode("utf-8"), off + 4 + ln + ((-ln) % 4)
    except UnicodeDecodeError:
        return None, off

def main():
    env = UnityPy.load(GAME + r"\level4")
    sf = list(env.files.values())[0]
    out = {}
    for pid, obj in sf.objects.items():
        if obj.type.name != "GameObject":
            continue
        raw = obj.get_raw_data()
        n = int.from_bytes(raw[0:4], "little")
        if n > 200:
            continue
        comps = []
        pos = 4
        for _ in range(n):
            fid = int.from_bytes(raw[pos:pos+4], "little", signed=True)
            ppid = int.from_bytes(raw[pos+4:pos+12], "little", signed=True)
            comps.append([fid, ppid])
            pos += 12
        layer = int.from_bytes(raw[pos:pos+4], "little", signed=True)
        pos += 4
        name, _ = read_string(raw, pos)
        out[pid] = {"name": name, "handle": obj.read().m_GameObject if False else None}
        comps and None
        out[pid]["comps"] = comps
        out[pid]["layer"] = layer
    json.dump({str(k): v for k, v in out.items()}, open(r"__PROJECT_ROOT__\00_勘察\go_level4.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("GO:", len(out))
    for kw in ["nven", "alloon", "Icon_"]:
        hit = [(k, v["name"]) for k, v in out.items() if kw in (v["name"] or "")]
        print(f"--- {kw}: {len(hit)}")
        for k, v in sorted(hit, key=lambda x: x[1])[:25]:
            print(f"   {k:6d} {v}")

if __name__ == "__main__":
    main()
