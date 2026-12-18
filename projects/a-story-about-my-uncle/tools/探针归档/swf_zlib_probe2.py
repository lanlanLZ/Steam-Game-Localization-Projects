import sys, zlib
sys.path.insert(0, r'__PROJECT_ROOT__')
from ue3pkg2 import Pkg
G = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC'
p = Pkg(G + r'\ASAMUFrontEndFlash.upk')
d = p.logical
cands = [i for i in range(len(d)-2) if d[i] == 0x78]
print('candidates', len(cands))
best = []
for i in cands:
    for wbits in (15, -15, 47):
        try:
            out = zlib.decompressobj(wbits).decompress(d[i:i+700000], 20000000)
        except Exception:
            continue
        if len(out) > 1000:
            best.append((i, wbits, len(out), out[:16]))
            break
print('decompressed streams', len(best))
for b in best[:20]:
    print(b[0], b[1], b[2], b[3])
