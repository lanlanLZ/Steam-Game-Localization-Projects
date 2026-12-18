import struct, sys
sys.path.insert(0, r'__PROJECT_ROOT__')
from ue3pkg2 import Pkg
p = Pkg(r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC\Startup.upk')
d = p.logical
base = p.export_offset
cnt = p.export_count
print('exp_off', base, 'count', cnt, 'hdr', p.headers_size)
for stride in (68, 72, 64, 76):
    ok = 0; tot = 0
    prev_off = prev_size = None
    for i in range(min(cnt, 5000)):
        o = base + i*stride
        if o + stride > p.headers_size: break
        size, off = struct.unpack_from('<ii', d, o+32)
        if prev_off is not None:
            tot += 1
            if prev_size == 0 or off == prev_off + prev_size or off == prev_off:
                ok += 1
        prev_off, prev_size = off, size
    print(f'stride {stride}: contiguity {ok}/{tot} = {ok/max(tot,1):.1%}')
# dump first 3 entries as hex at 68 stride
for i in range(4):
    o = base + i*68
    print(i, d[o:o+68].hex(' '))
