import sys, struct
sys.path.insert(0, r'__PROJECT_ROOT__')
from ue3pkg2 import Pkg
G = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC'
p = Pkg(G + r'\ASAMUFrontEndFlash.upk')
d = p.logical; n = p.export_count; nm = len(p.names)
print('export_offset field', p.export_offset, 'count', n, 'names', nm, 'hdr', p.headers_size, 'import_off', p.import_offset, 'name_off', p.name_offset)
# search for the export table: 17 rows, stride s, base o
best = []
for s in range(56, 84):
    for o in range(max(0, p.export_offset-128), p.export_offset+129):
        rows = 0; score = 0
        for i in range(n):
            q = o + i*s
            if q+s > len(d): break
            cls, sup, outer, name, num = struct.unpack_from('<5i', d, q)
            size, off = struct.unpack_from('<2i', d, q+32)
            rows += 1
            if 0 <= name < nm: score += 2
            if -len(p.imports)-1 <= cls < n: score += 1
            if 0 < size < len(d)*2 and 0 <= off < len(d): score += 1
        if rows == n:
            best.append((score, s, o))
best.sort(reverse=True)
print('top fits:')
for b in best[:8]:
    print(b)
# dump best candidate rows
score, s, o = best[0]
print('--- best stride', s, 'offset', o)
for i in range(min(n, 17)):
    q = o + i*s
    f = struct.unpack_from('<17i', d, q)
    name = f[3]
    print(i, 'name', name, p.names[name] if 0 <= name < len(p.names) else '?', f)
