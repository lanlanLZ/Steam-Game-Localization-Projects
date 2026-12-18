"""Install / remove the DrawIndexed probe DLL, and summarise a captured run.

Usage:
    python probe_tool.py install     # copy d3d11.dll into binaries/ (game must be closed)
    python probe_tool.py remove      # delete the proxy again
    python probe_tool.py status      # what is installed right now
    python probe_tool.py report      # parse d3d11.log + vcn_vtx dumps
"""
import os
import re
import struct
import sys

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BIN = os.path.join(GAME, "binaries")
BUILD = r"__WORKSPACE__\_build"
DLL = os.path.join(BUILD, "d3d11.dll")
LOG = os.path.join(BIN, "d3d11.log")
VTX = os.path.join(BIN, "vcn_vtx")
TEX = os.path.join(BIN, "vcn_tex")


def do_install():
    if not os.path.exists(DLL):
        print('missing %s -- build it first' % DLL)
        return 1
    target = os.path.join(BIN, 'd3d11.dll')
    try:
        with open(target, 'ab'):
            pass
    except PermissionError:
        print('binaries/d3d11.dll is locked -- close the game first')
        return 1
    except FileNotFoundError:
        pass
    with open(DLL, 'rb') as src, open(target, 'wb') as dst:
        dst.write(src.read())
    for p in (LOG,):
        if os.path.exists(p):
            os.remove(p)
    for d in (VTX, TEX):
        if os.path.isdir(d):
            for n in os.listdir(d):
                os.remove(os.path.join(d, n))
    print('installed %s -> %s' % (DLL, target))
    print('launch the game, look at a few menu pages, then quit and run:')
    print('    python probe_tool.py report')
    return 0


def do_remove():
    for name in ('d3d11.dll', 'd3d11.log'):
        p = os.path.join(BIN, name)
        if os.path.exists(p):
            try:
                os.remove(p)
                print('removed', name)
            except PermissionError:
                print('locked:', name, '(close the game)')
    return 0


def do_status():
    for name in ('d3d11.dll', 'd3d11.log'):
        p = os.path.join(BIN, name)
        print('%-14s %s' % (name, ('%d bytes' % os.path.getsize(p)) if os.path.exists(p) else '-'))
    if os.path.isdir(VTX):
        print('vtx dumps      %d' % len(os.listdir(VTX)))
    return 0


DRAW_RE = re.compile(r'\[draw\] (\w+) count=(\d+) tex=([0-9A-Fa-f]+) atlas=(\d) stride=(\d+) vbdumps=(\d+)')
TEX_RE = re.compile(r'\[tex\] (\d+)x(\d+) fmt=(\d+) mips=(\d+) init=(\d)')


def do_report():
    if not os.path.exists(LOG):
        print('no log at %s -- install the probe and run the game once' % LOG)
        return 1
    draws, texs = [], []
    with open(LOG, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            m = DRAW_RE.search(line)
            if m:
                draws.append((m.group(1), int(m.group(2)), m.group(3),
                              int(m.group(4)), int(m.group(5)), int(m.group(6))))
                continue
            m = TEX_RE.search(line)
            if m:
                texs.append(tuple(int(m.group(i)) for i in range(1, 6)))

    print('=== texture creations seen: %d ===' % len(texs))
    for w, h, fmt, mips, init in texs[:20]:
        print('   %5dx%-5d fmt=%-3d mips=%-2d init=%d' % (w, h, fmt, mips, init))

    print('=== draws captured: %d ===' % len(draws))
    heroes = [d for d in draws if d[3] == 1]
    print('   with a known font atlas bound: %d' % len(heroes))
    for kind, count, tex, atlas, stride, vbd in draws[:25]:
        print('   %-12s count=%-5d tex=%s atlas=%d stride=%d vbdumps=%d'
              % (kind, count, tex, atlas, stride, vbd))

    # analyse vertex dumps: try to read UVs
    if not os.path.isdir(VTX):
        print('no vertex dumps found')
        return 0
    print('=== vertex dumps: %d ===' % len(os.listdir(VTX)))
    for name in sorted(os.listdir(VTX))[:8]:
        path = os.path.join(VTX, name)
        blob = open(path, 'rb').read()
        parts = name[:-4].split('_')
        try:
            stride = int(parts[1])
        except Exception:
            continue
        n = len(blob) // stride if stride else 0
        if stride < 8 or n == 0:
            continue
        floats = []
        for i in range(min(n, 4096)):
            off = i * stride
            row = struct.unpack_from('<%df' % (stride // 4), blob, off)
            floats.append(row)
        # last two floats of a vertex are usually the UV
        us = [r[-2] for r in floats]
        vs = [r[-1] for r in floats]
        print('   %-22s stride=%-3d verts=%-5d u=[%.3f..%.3f] v=[%.3f..%.3f]'
              % (name, stride, n, min(us), max(us), min(vs), max(vs)))
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == 'install':
        return do_install()
    if cmd == 'remove':
        return do_remove()
    if cmd == 'status':
        return do_status()
    if cmd == 'report':
        return do_report()
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
