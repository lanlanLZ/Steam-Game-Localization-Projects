"""List the font-related imports of vermintide.exe (GDI32 / USER32 / IMM32).

Tells us whether the engine rasterises glyphs through GDI -- if it does, the
runtime atlas and the glyph rects are generated on the fly, which would explain
why every edit to the font resources inside the bundles had no effect.
"""
import struct

EXE = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\binaries\vermintide.exe"


def main():
    d = open(EXE, 'rb').read()
    pe = struct.unpack_from('<I', d, 0x3C)[0]
    nsec = struct.unpack_from('<H', d, pe + 6)[0]
    opt = pe + 24
    magic = struct.unpack_from('<H', d, opt)[0]
    imp_rva = struct.unpack_from('<I', d, opt + (0x68 if magic == 0x10b else 0x78))[0]
    secs = []
    for i in range(nsec):
        o = pe + 24 + struct.unpack_from('<H', d, pe + 20)[0] + i * 40
        vsz, va, rsz, ra = struct.unpack_from('<IIII', d, o + 8)
        secs.append((va, vsz, ra, rsz))

    def r2o(rva):
        for va, vsz, ra, rsz in secs:
            if va <= rva < va + max(vsz, rsz):
                return ra + (rva - va)
        return None

    def cstr(p):
        out = []
        while p < len(d) and d[p] != 0:
            c = d[p]
            out.append(chr(c) if 32 <= c < 127 else '?')
            p += 1
        return ''.join(out)

    want = {'GDI32.dll', 'USER32.dll', 'IMM32.dll'}
    o = r2o(imp_rva)
    while o and o + 20 <= len(d):
        ent = d[o:o + 20]
        if ent == b'\x00' * 20:
            break
        oft = struct.unpack_from('<I', d, o)[0]
        nm_rva = struct.unpack_from('<I', d, o + 12)[0]
        ft = struct.unpack_from('<I', d, o + 16)[0]
        if nm_rva == 0:
            break
        name = cstr(r2o(nm_rva))
        o += 20
        if name not in want:
            continue
        print('===', name)
        t = r2o(oft or ft)
        while t and t + 4 <= len(d):
            fr = struct.unpack_from('<I', d, t)[0]
            if fr == 0:
                break
            if fr & 0x80000000:
                print('    #%d' % (fr & 0xffff))
            else:
                print('   ', cstr(r2o(fr & 0x7fffffff)))
            t += 4


if __name__ == '__main__':
    main()
