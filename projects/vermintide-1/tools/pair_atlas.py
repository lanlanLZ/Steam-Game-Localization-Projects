"""Pair each parsed font table with each runtime atlas and crop known glyphs.

We proved one pairing was wrong (table-32px vs atlas 43 showed H ( F ... instead
of A B W ...).  This tries every combination so we can see which table really
describes which atlas.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from font_scan import fonts_in
from PIL import Image

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
TEX = r"__WORKSPACE__\_build\tex"
OUT = r"__WORKSPACE__\_build\tex"

WANT = [65, 66, 87, 77, 49, 48, 64]


def load_tables(bundle='ec181385e7000cf1'):
    data, _ = read_bundle(os.path.join(G, bundle))
    out = []
    for foff, info in fonts_in(data):
        if int(info['atlas'][0]) != 512 or int(info['atlas'][1]) != 512:
            continue
        recs = {}
        for i in range(info['count']):
            o = foff + 48 + i * 32
            cp = struct.unpack_from('<I', data, o)[0]
            recs[cp] = struct.unpack_from('<4f', data, o + 4)
        out.append((info['font_size'], recs))
    return out


def load_atlas(name):
    im = Image.open(os.path.join(TEX, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def sheet(tag, table, atlas):
    cell = 56
    canvas = Image.new('RGB', (cell * len(WANT), cell), (25, 25, 25))
    ok = 0
    for i, cp in enumerate(WANT):
        if cp not in table:
            continue
        u, v, w, h = [int(x) for x in table[cp]]
        if w <= 0 or h <= 0 or u + w > atlas.size[0] or v + h > atlas.size[1]:
            continue
        c = atlas.crop((u, v, u + w, v + h)).resize((cell - 4, cell - 4), Image.LANCZOS)
        canvas.paste(c, (i * cell + 2, 2))
    path = os.path.join(OUT, 'pair_%s.png' % tag)
    canvas.save(path)
    return path


def main():
    tables = load_tables()
    atlases = {n: load_atlas(n) for n in ('42_512x512_f27', '43_512x512_f27')}
    print('tables found:', [(sz, len(r)) for sz, r in tables])
    made = []
    for sz, recs in tables:
        for an, atlas in atlases.items():
            tag = 't%d_%s' % (int(sz), an.split('_')[0])
            made.append(sheet(tag, recs, atlas))
            print('made', tag)
    # vertical stack for one image
    imgs = [Image.open(p) for p in made]
    h = sum(i.size[1] for i in imgs)
    canvas = Image.new('RGB', (imgs[0].size[0], h), (0, 0, 0))
    y = 0
    for im in imgs:
        canvas.paste(im, (0, y))
        y += im.size[1]
    canvas.save(os.path.join(OUT, 'pair_matrix.png'))
    print('order:')
    for p in made:
        print('   ', os.path.basename(p))


if __name__ == '__main__':
    main()
