import sys
sys.path.insert(0, r'__PROJECT_ROOT__')
from ue3pkg2 import Pkg
p = Pkg(r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC\ASAMUFrontEndFlash.upk')
print(p.summary_line())
names = p.names
print('names:', len(names))
kw = [n for n in names if any(k in n.lower() for k in ('font','gfx','movie','swf','lib','asamu_'))]
print('matched', len(kw))
for n in kw[:120]: print('  ', n)
