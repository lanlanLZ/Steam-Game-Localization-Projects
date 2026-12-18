import sys, zlib, struct
sys.path.insert(0, r'__PROJECT_ROOT__')
from ue3pkg2 import Pkg
G = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC'
p = Pkg(G + r'\ASAMUFrontEndFlash.upk')
d = p.logical
print('len', len(d))
# try every offset that starts like zlib (78 9c / 78 01 / 78 da / 78 5e) and decompress
hits = []
for i in range(len(d)-2):
    if d[i] == 0x78 and d[i+1] in (0x01, 0x5e, 0x9c, 0xda):
        try:
            o = zlib.decompressobj()
            out = o.decompress(d[i:i+4000000], 20000000)
            if len(out) > 100 and out[:3] in (b'FWS', b'CWS', b'ZWS'):
                hits.append((i, len(out), out[:3]))
        except Exception:
            pass
print('zlib swf hits', hits[:10], 'total', len(hits))
