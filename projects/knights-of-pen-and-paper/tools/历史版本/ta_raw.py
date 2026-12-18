import UnityPy, struct
def read_cstr(d, off=0):
    end=d.index(b'\x00',off)
    return d[off:end].decode('utf-8','replace'), end+1
for tag,p in [("OLD",r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"),
              ("NEW",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets")]:
    env=UnityPy.load(p)
    print("="*60, tag)
    for o in env.objects:
        if o.type.name!='TextAsset': continue
        d=o.get_raw_data()
        try:
            name, off = read_cstr(d)
            ln = struct.unpack_from('<i', d, off)[0]
            ok = (0 <= ln <= len(d)-off-4)
        except Exception as e:
            print(o.path_id, "RAW FAIL", e, d[:16].hex()); continue
        if not ok:
            print(f"  pid={o.path_id} name={name!r} firstlen={ln} rawlen={len(d)} head={d[off:off+16].hex()}")
