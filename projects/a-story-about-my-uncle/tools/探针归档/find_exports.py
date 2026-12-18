import sys
sys.path.insert(0, r'__PROJECT_ROOT__')
from ue3pkg2 import Pkg
G = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC'
keywords = [k.lower() for k in sys.argv[2:]]
p = Pkg(G + '\\' + sys.argv[1])
print(p.summary_line())
hits = []
for i, e in enumerate(p.exports):
    try:
        name = p.export_name(e)
        cls = p.class_name(e)
    except Exception as ex:
        continue
    if any(k in name.lower() for k in keywords):
        hits.append((i, name, cls, e['ser_size'], e['ser_off']))
print('hits', len(hits))
for h in hits[:80]:
    print('  [%5d] %-28s %-18s size=%-9d off=%d' % h)
