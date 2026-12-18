"""Wrap raw D3D11 texture dumps as DDS and save PNG for inspection.

The proxy writes <n>_<w>x<h>_f<fmt>.bin containing the top mip exactly as the
engine uploaded it.  We rebuild a DDS header for the common formats and let
Pillow do the block decoding.

Supported fmt values (DXGI_FORMAT):
    70/71/72  BC1 (DXT1)
    76/77/78  BC3 (DXT5)
    27/28     R8G8B8A8_UNORM / _SRGB
    87/91     B8G8R8A8_UNORM / _SRGB
"""
import os
import struct
import sys

from PIL import Image

SRC = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\binaries\vcn_tex"
OUT = r"__WORKSPACE__\_build\tex"

FOURCC = {70: b'DXT1', 71: b'DXT1', 72: b'DXT1',
          76: b'DXT5', 77: b'DXT5', 78: b'DXT5'}


def dds_header(w, h, fmt, data_len):
    pf = bytearray()
    pf += struct.pack('<I', 32)            # pixelformat size
    if fmt in FOURCC:
        pf += struct.pack('<I', 0x4)       # DDPF_FOURCC
        pf += FOURCC[fmt]
        pf += b'\0' * 20
    else:
        pf += struct.pack('<I', 0x41)      # RGB | ALPHAPIXELS
        pf += b'\0' * 4
        pf += struct.pack('<I', 32)
        if fmt in (87, 91):
            pf += struct.pack('<IIII', 0x00ff0000, 0x0000ff00, 0x000000ff, 0xff000000)
        else:
            pf += struct.pack('<IIII', 0x000000ff, 0x0000ff00, 0x00ff0000, 0xff000000)
    assert len(pf) == 32, len(pf)

    hdr = bytearray()
    hdr += b'DDS '
    hdr += struct.pack('<I', 124)
    hdr += struct.pack('<I', 0x00001007 | 0x00080000 | 0x00000008)  # caps|h|w|pixfmt|linearsize
    hdr += struct.pack('<I', h)
    hdr += struct.pack('<I', w)
    hdr += struct.pack('<I', data_len)
    hdr += struct.pack('<I', 1)            # depth
    hdr += struct.pack('<I', 1)            # mipmap count
    hdr += b'\0' * 44                      # reserved1
    hdr += pf
    hdr += struct.pack('<I', 0x1000)       # caps: TEXTURE
    hdr += b'\0' * 16                      # caps2..4, reserved2
    assert len(hdr) == 128, len(hdr)
    return bytes(hdr)


def convert(name):
    base = name[:-4]
    parts = base.split('_')
    wh = parts[1]
    fmt = int(parts[2][1:])
    w, h = [int(x) for x in wh.split('x')]
    raw = open(os.path.join(SRC, name), 'rb').read()
    out = os.path.join(OUT, base + '.png')
    if fmt not in FOURCC and fmt not in (27, 28, 87, 91):
        return 'skip-fmt%d' % fmt
    dds = dds_header(w, h, fmt, len(raw)) + raw
    tmp = os.path.join(OUT, base + '.dds')
    open(tmp, 'wb').write(dds)
    try:
        im = Image.open(tmp)
        im.load()
    except Exception as ex:
        return 'decode-fail %s' % ex
    if im.mode != 'RGBA':
        im = im.convert('RGBA')
    im.save(out)
    # ink statistics: how much of the image is non-transparent
    px = im.load()
    ink = 0
    total = 0
    step = max(1, w // 64)
    for y in range(0, h, step):
        for x in range(0, w, step):
            total += 1
            r, g, b, a = px[x, y]
            if a > 8:
                ink += 1
    return 'ok ink=%.2f%%' % (100.0 * ink / total)


def main():
    os.makedirs(OUT, exist_ok=True)
    names = sorted(os.listdir(SRC), key=lambda n: int(n.split('_')[0]))
    for n in names:
        if not n.endswith('.bin'):
            continue
        print('%-24s %s' % (n, convert(n)))


if __name__ == '__main__':
    main()
