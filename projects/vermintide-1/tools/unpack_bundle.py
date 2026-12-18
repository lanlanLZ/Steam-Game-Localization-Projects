import zlib, sys, os, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def unpack(path, limit=None):
    d = open(path,'rb').read()
    out = bytearray()
    pos = 16
    chunks = 0
    while pos < len(d) and (limit is None or chunks < limit):
        try:
            o = zlib.decompressobj()
            part = o.decompress(d[pos:])
            part += o.flush()
        except Exception as e:
            print("  stop at", pos, e); break
        if not part:
            break
        out += part
        chunks += 1
        if not o.unused_data:
            break
        pos = len(d) - len(o.unused_data)
    return bytes(out), chunks

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
for name in ["33c9b8d393acaf70", "ab0abf5ac607baf5"]:
    p = os.path.join(g, name)
    data, n = unpack(p)
    print(f"{name}: file={os.path.getsize(p)} chunks={n} out={len(data)}")
    strs = re.findall(rb'[\x20-\x7e]{6,}', data)
    print("  ascii runs:", len(strs))
    for kw in [b'hell_shark', b'.ttf', b'font', b'gw_body']:
        hits = [s for s in strs if kw.lower() in s.lower()]
        print("   ", kw, len(hits), [h[:70] for h in hits[:8]])
