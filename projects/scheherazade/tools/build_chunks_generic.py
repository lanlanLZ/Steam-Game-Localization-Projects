# -*- coding: utf-8 -*-
"""Generic chunk builder: python build_chunks_generic.py <json> <outdir> <per>"""
import io, os, sys, json

src, outdir, per = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.path.isdir(outdir) or os.makedirs(outdir)
d = json.load(io.open(src, encoding='utf-8'))
keys = sorted(d.keys())
chunks = [keys[i:i + per] for i in range(0, len(keys), per)]
for i, ch in enumerate(chunks):
    payload = [{"k": k, "f": d[k][0]} for k in ch]
    io.open(os.path.join(outdir, "chunk_%03d.json" % i), 'wb').write(
        json.dumps(payload, ensure_ascii=False, indent=1).encode('utf-8'))
print('chunks=%d keys=%d' % (len(chunks), len(keys)))
