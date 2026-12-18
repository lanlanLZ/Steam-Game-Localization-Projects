import zlib, sys, re, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle\33c9b8d393acaf70"
d = open(p,'rb').read()
outs = []
i = 0
while i < len(d)-2:
    if d[i] in (0x78,) and d[i+1] in (0x01,0x5e,0x9c,0xda):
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
print("streams", len(outs), "total", sum(map(len,outs)))
data = b"".join(outs)
strs = re.findall(rb'[\x20-\x7e]{5,}', data)
print("ascii runs", len(strs))
kw = [b'ttf', b'font', b'glyph', b'otf', b'atlas', b'freetype', b'arial', b'hell_shark']
for k in kw:
    hits = [s for s in strs if k.lower() in s.lower()]
    print(k, len(hits), [h.decode('latin1')[:90] for h in hits[:10]])
