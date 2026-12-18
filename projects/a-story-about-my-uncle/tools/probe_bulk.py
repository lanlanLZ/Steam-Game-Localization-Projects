# -*- coding: utf-8 -*-
"""Look for absolute file-offset fields (bulk data) inside SoundNodeWave blobs."""
import os, sys, struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '02_工具与依赖', '01_Python', 'lzokay_pkg'))
import patch_subs as P
import ue3pkg2 as U

orig = os.path.join(HERE, '..', '01_原版备份', '_backup_poc', 'AG-Workshop_LOC_INT.upk')
patched = os.path.join(HERE, '..', '..', '01_发布包', 'ASAMU', 'ASAMU_简体中文完整汉化_v1.3', 'files', 'Maps', 'AG-Workshop_LOC_INT.upk')

def probe(path, label):
    p = U.Pkg(path)
    P.NAME_TABLE = p.names
    P.NONE_IDX = p.names.index('None')
    print('==', label, 'size', p.size, 'headers', p.headers_size, 'base', p.base)
    for idx, e in enumerate(p.exports):
        cls = p.class_name(e)
        if cls != 'SoundNodeWave':
            continue
        s = p.lo(e['ser_off'])
        blob = bytes(p.logical[s:s + e['ser_size']])
        tags, end = P.read_tags(blob, 4)
        trailer = blob[end:]
        names = [t['name'] for t in tags]
        print('export %d %-40s ser_off %d ser_size %d' % (idx, p.export_name(e), e['ser_off'], e['ser_size']))
        print('   tags:', names)
        print('   blob head %d bytes; tags end at %d; trailer %d bytes' % (4, end, len(trailer)))
        print('   trailer head:', trailer[:48].hex())
        # absolute offsets inside trailer?
        hits = []
        for o in range(0, len(trailer) - 3, 4):
            v = struct.unpack_from('<i', trailer, o)[0]
            if p.headers_size <= v <= p.size:
                hits.append((o, v))
        print('   int32 in [headers,size] range: %d %s' % (len(hits), hits[:6]))
    return p

a = probe(orig, 'ORIGINAL')
print()
b = probe(patched, 'PATCHED')
