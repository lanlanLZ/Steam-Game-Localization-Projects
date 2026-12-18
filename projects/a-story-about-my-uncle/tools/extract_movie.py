# -*- coding: utf-8 -*-
"""Extract a SwfMovie export's raw GFX movie bytes from a package.

usage: python extract_movie.py <package> <export_index> <out.gfx>
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ue3pkg2


def extract(pkg_path, index, out_path):
    p = ue3pkg2.Pkg(pkg_path)
    e = p.exports[index]
    off = p.lo(e['ser_off'])
    blob = p.logical[off:off + e['ser_size']]
    gi = blob.find(b'GFX')
    if gi < 0:
        raise SystemExit('no GFX magic in export %d' % index)
    ln = int.from_bytes(blob[gi + 4:gi + 8], 'little')
    movie = blob[gi:gi + ln]
    open(out_path, 'wb').write(movie)
    print('export %d %s: %d bytes -> %s' % (index, p.export_name(e), len(movie), out_path))
    return movie


if __name__ == '__main__':
    extract(sys.argv[1], int(sys.argv[2]), sys.argv[3])
