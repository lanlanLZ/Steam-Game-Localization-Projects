# -*- coding: utf-8 -*-
"""Find every SwfMovie export in the game's packages."""
import glob, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ue3pkg2

GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC'
paths = sorted(glob.glob(os.path.join(GAME, '*.upk')) + glob.glob(os.path.join(GAME, 'Maps', '*.asamu')))
for f in paths:
    try:
        p = ue3pkg2.Pkg(f)
    except Exception as e:
        print('skip', os.path.basename(f), e)
        continue
    hits = []
    for i, e in enumerate(p.exports):
        try:
            if p.class_name(e) == 'SwfMovie':
                hits.append((i, p.export_name(e), p.outer_path(e), e['ser_size']))
        except Exception:
            pass
    if hits:
        print('==', os.path.basename(f))
        for h in hits:
            print('   ', h)
