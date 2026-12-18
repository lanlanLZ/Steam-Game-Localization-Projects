"""Rasterise a glyph set into a packed RGBA8 atlas plus a glyph table.

This is the piece every remaining plan needs: whatever route we take, Chinese
text requires our own atlas whose format the engine (or our proxy) can consume.

Output format mirrors the engine's font resources so the data can be dropped
into either a patched resource or a runtime texture upload:

    atlas.png        RGBA8, white RGB + glyph alpha
    glyphs.csv       cp,u,v,w,h,offx,offy,advance   (pixels)
    glyphs.bin       u32 cp + 7 x f32, little endian, 32 bytes per glyph

Usage:
    python build_atlas.py <font.ttf|ttc> <chars.txt|--ascii> <outdir> [size]
"""
import csv
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

PAD = 2


def load_chars(spec):
    if spec == '--ascii':
        chars = [chr(c) for c in range(32, 127)]
    else:
        with open(spec, encoding='utf-8') as f:
            chars = list(f.read())
    seen, out = set(), []
    for ch in chars:
        if ch in ('\n', '\r', '\t') or ch in seen:
            continue
        seen.add(ch)
        out.append(ch)
    return out


def pack(sizes, max_width):
    """Shelf packing; sizes is [(w, h)]. Returns positions and total height."""
    x = y = shelf_h = 0
    places = []
    for w, h in sizes:
        if x + w + PAD > max_width:
            x = 0
            y += shelf_h + PAD
            shelf_h = 0
        places.append((x, y))
        x += w + PAD
        shelf_h = max(shelf_h, h)
    return places, y + shelf_h + PAD


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    font_path, char_spec, outdir = argv[1], argv[2], argv[3]
    size = int(argv[4]) if len(argv) > 4 else 20
    chars = load_chars(char_spec)
    if not chars:
        print('no characters')
        return 1

    font = ImageFont.truetype(font_path, size)
    ascent, descent = font.getmetrics()

    metrics = []
    for ch in chars:
        try:
            adv = int(round(font.getlength(ch)))
        except Exception:
            adv = size
        bbox = font.getbbox(ch)
        if bbox and (bbox[2] > bbox[0] or bbox[3] > bbox[1]):
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            offx, offy = bbox[0], bbox[1]
        else:
            w = h = 0
            offx = offy = 0
        metrics.append((ch, w, h, offx, offy, adv))

    max_width = 2048
    sizes = [(max(1, m[1]), max(1, m[2])) if m[1] and m[2] else (1, 1) for m in metrics]
    places, total_h = pack(sizes, max_width)
    total_h = max(total_h, 16)

    atlas = Image.new('RGBA', (max_width, total_h), (255, 255, 255, 0))
    draw = ImageDraw.Draw(atlas)
    rows = []
    for (ch, w, h, offx, offy, adv), (x, y) in zip(metrics, places):
        if w > 0 and h > 0:
            draw.text((x - offx, y - offy), ch, font=font, fill=(255, 255, 255, 255))
        rows.append((ord(ch), x, y, w, h, offx, offy, adv))

    os.makedirs(outdir, exist_ok=True)
    atlas.save(os.path.join(outdir, 'atlas_%d.png' % size))
    with open(os.path.join(outdir, 'glyphs_%d.csv' % size), 'w',
              encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['cp', 'u', 'v', 'w', 'h', 'offx', 'offy', 'advance'])
        for r in rows:
            w.writerow(r)
    with open(os.path.join(outdir, 'glyphs_%d.bin' % size), 'wb') as f:
        for cp, u, v, w_, h_, ox, oy, adv in rows:
            f.write(struct.pack('<I7f', cp, u, v, w_, h_, ox, oy, adv))

    covered = sum(1 for r in rows if r[3] > 0)
    print('font=%s size=%d' % (os.path.basename(font_path), size))
    print('  requested glyphs : %d' % len(chars))
    print('  with pixels      : %d' % covered)
    print('  atlas            : %dx%d' % (max_width, total_h))
    print('  -> %s' % outdir)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
