import sys, struct
sys.path.insert(0, r'__PROJECT_ROOT__')
from ue3pkg2 import Pkg
G = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC'
files = ['Startup.upk', 'ASAMUFrontEndFlash.upk', 'Startup_LOC_INT.upk']
for fn in files:
    try:
        p = Pkg(G + '\\' + fn)
    except Exception as e:
        print(fn, 'ERR', e); continue
    d = p.logical
    print(f'== {fn}  logical={len(d)}  base={getattr(p,"base",None)} exp_off={p.export_offset} exp_cnt={p.export_count}')
    idx = 0; found = []
    while True:
        hits = [d.find(m, idx) for m in (b'FWS', b'CWS', b'ZWS')]
        hits = [h for h in hits if h >= 0]
        if not hits: break
        h = min(hits)
        magic = d[h:h+3]
        ver = d[h+3]
        length = struct.unpack_from('<I', d, h+4)[0] if len(d) > h+8 else 0
        found.append((h, magic.decode(), ver, length))
        idx = h + 3
    print('  swf hits', len(found))
    for f in found[:15]:
        print('   off=%-9d %s v%d len=%d' % f)
