import zlib, sys, re, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def scan(path, maxmb=64):
    d = open(path,'rb').read()
    outs = []
    i = 0
    while i < len(d)-2:
        if d[i] == 0x78 and d[i+1] in (0x01,0x5e,0x9c,0xda):
            try:
                o = zlib.decompressobj()
                part = o.decompress(d[i:]) + o.flush()
                if len(part) > 32:
                    outs.append(part)
                    i = len(d) - len(o.unused_data)
                    continue
            except Exception:
                pass
        i += 1
    return b"".join(outs), len(outs)

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
for name in ["ec181385e7000cf1"]:
    data, n = scan(os.path.join(g,name))
    print(name, "streams", n, "out", len(data))
    strs = re.findall(rb'[\x20-\x7e]{5,}', data)
    print("ascii runs", len(strs))
    for kw in [b'font', b'hell_shark', b'.ttf', b'gw_body']:
        hits = [s for s in strs if kw.lower() in s.lower()]
        uniq = []
        for h in hits:
            t = h.decode('latin1')
            if t not in uniq: uniq.append(t)
        print(kw, len(hits), uniq[:15])
