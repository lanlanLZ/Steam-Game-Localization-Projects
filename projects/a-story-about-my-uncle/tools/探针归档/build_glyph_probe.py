"""Probe the glyph-index <-> character mapping of a cooked GFX font.

Copies the shape blob of glyph `SRC` over the blob of glyph `DST` inside the
'Florencesans SC' tag of gfxfontlib, splices the movie back into Startup.upk and
leaves a package ready to install.  No shape encoding is invented here: only an
existing blob is duplicated, so any visible change proves which character the
slot belongs to.
"""
import os
import sys
import struct

sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')
import gfx_tag as G
import append_export

HERE = r'__PROJECT_ROOT__'
SRC, DST = 66, 65

movie = open(os.path.join(HERE, 'work', 'gfxfontlib.gfx'), 'rb').read()
tag = G.split_font_tag(movie, 64499)
assert tag['n'] == 266

shapes = list(tag['shapes'])
print('before: len(dst)=%d len(src)=%d' % (len(shapes[DST]), len(shapes[SRC])))
shapes[DST] = shapes[SRC]
new_tag = G.rebuild_font_tag(tag, shapes)
old_total = tag['end'] - tag['off']
out_movie = G.splice_movie(movie, tag['off'], old_total, new_tag)
print('movie %d -> %d bytes, new tag %d bytes' % (len(movie), len(out_movie), len(new_tag)))

open(os.path.join(HERE, 'work', 'gfxfontlib_probe.gfx'), 'wb').write(out_movie)
res = append_export.build(
    os.path.join(HERE, '_backup_poc', 'Startup.upk'),
    out_movie, 35839,
    os.path.join(HERE, 'work', 'Startup_glyphprobe.upk'))
print(res)
