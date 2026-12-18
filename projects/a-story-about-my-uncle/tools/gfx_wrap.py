# -*- coding: utf-8 -*-
"""Replace a SwfMovie's RawData with an arbitrary GFX movie.

Layout of the SwfMovie export (measured on Startup.upk / export 35837):
    tag @222: Name(8) Type(8) Size(4) ArrayIndex(4)
    Size @238  = 4 + len(movie)
    payload @246: u32 len(movie)
    movie starts @250 ('GFX'...)
    trailing bytes after the movie belong to the next property -> keep them.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ue3pkg2
import append_export

ORIG = os.environ.get('PKG', r'__PROJECT_ROOT__\01_原版备份\_backup_poc\Startup.upk')


def wrap(movie, export_index=35837, orig=ORIG, out_path=None):
    p = ue3pkg2.Pkg(orig)
    e = p.exports[export_index]
    off = p.lo(e['ser_off'])
    blob = p.logical[off:off + e['ser_size']]
    gi = blob.find(b'GFX')
    assert gi > 0, 'no GFX'
    data_off = gi
    len_off = gi - 4
    old_len = int.from_bytes(blob[len_off:gi], 'little')
    size_off = len_off - 8
    new_blob = bytearray(blob[:len_off])
    new_blob[size_off:size_off + 4] = (4 + len(movie)).to_bytes(4, 'little')
    new_blob += len(movie).to_bytes(4, 'little')
    new_blob += movie
    new_blob += blob[data_off + old_len:]
    append_export.build(orig, bytes(new_blob), export_index, out_path)
    q = ue3pkg2.Pkg(out_path)
    e2 = q.exports[export_index]
    print('export %d: %d -> %d bytes' % (export_index, e['ser_size'], e2['ser_size']))
    print('wrote', out_path, os.path.getsize(out_path))


if __name__ == '__main__':
    m = open(sys.argv[1], 'rb').read()
    idx = int(sys.argv[3]) if len(sys.argv) > 3 else 35837
    wrap(m, idx, out_path=sys.argv[2])
