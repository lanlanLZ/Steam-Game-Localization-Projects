"""PE quick scan: machine type, imports, delay-imports, and renderer/model strings.

Usage:  python pe_scan.py <file-or-dir> [...]
Writes nothing; prints a compact report.
"""
import struct, sys, os

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

MACHINE = {0x14c: 'x86', 0x8664: 'x64', 0x1c0: 'ARM', 0xaa64: 'ARM64'}


class PE:
    def __init__(self, path):
        self.path = path
        self.d = open(path, 'rb').read()
        d = self.d
        if d[:2] != b'MZ':
            raise ValueError('not MZ')
        self.e = struct.unpack_from('<I', d, 0x3C)[0]
        if d[self.e:self.e + 4] != b'PE\0\0':
            raise ValueError('not PE')
        self.machine = struct.unpack_from('<H', d, self.e + 4)[0]
        self.nsec = struct.unpack_from('<H', d, self.e + 6)[0]
        self.ts = struct.unpack_from('<I', d, self.e + 8)[0]
        self.opt = self.e + 24
        self.magic = struct.unpack_from('<H', d, self.opt)[0]
        self.pe32plus = (self.magic == 0x20b)
        self.dd = self.opt + (112 if self.pe32plus else 96)
        self.hdr_size = struct.unpack_from('<H', d, self.e + 20)[0]

    def rva2off(self, rva):
        d = self.d
        for i in range(self.nsec):
            o = self.opt + self.hdr_size - (self.opt - (self.e + 24)) + i * 40
            vsize, vaddr, rsize, raddr = struct.unpack_from('<IIII', d, o + 8)
            if vaddr <= rva < vaddr + max(vsize, rsize):
                return raddr + (rva - vaddr)
        return None

    def cstr(self, off):
        if off is None or off >= len(self.d):
            return ''
        end = self.d.find(b'\0', off)
        return self.d[off:end].decode('latin1')

    def _thunks(self, ilt_rva, iat_rva, wide):
        out = []
        fmt = '<Q' if wide else '<I'
        step = 8 if wide else 4
        off = self.rva2off(ilt_rva or iat_rva)
        if off is None:
            return out
        flag = 0x8000000000000000 if wide else 0x80000000
        while True:
            v = struct.unpack_from(fmt, self.d, off)[0]
            if v == 0:
                break
            if v & flag:
                out.append('#%d' % (v & ~flag))
            else:
                out.append(self.cstr(self.rva2off(v) + 2))
            off += step
        return out

    def imports(self):
        imp_rva, imp_size = struct.unpack_from('<II', self.d, self.dd + 8)
        out = []
        if not imp_rva:
            return out
        off = self.rva2off(imp_rva)
        while off:
            ilt, ts, fc, name_rva, iat = struct.unpack_from('<IIIII', self.d, off)
            if name_rva == 0:
                break
            dll = self.cstr(self.rva2off(name_rva))
            out.append((dll, self._thunks(ilt, iat, self.pe32plus)))
            off += 20
        return out

    def delay_imports(self):
        rva, size = struct.unpack_from('<II', self.d, self.dd + 13 * 8)
        out = []
        if not rva:
            return out
        off = self.rva2off(rva)
        while off:
            attrs, name_rva, hmod, iat, int_, bound, unres, ts = struct.unpack_from('<8I', self.d, off)
            if name_rva == 0:
                break
            dll = self.cstr(self.rva2off(name_rva))
            out.append((dll, self._thunks(int_, iat, self.pe32plus)))
            off += 32
        return out

    def exports(self):
        rva, size = struct.unpack_from('<II', self.d, self.dd + 0)
        if not rva:
            return []
        eo = self.rva2off(rva)
        nfun, nnames = struct.unpack_from('<II', self.d, eo + 20)
        no = self.rva2off(struct.unpack_from('<I', self.d, eo + 32)[0])
        names = []
        for i in range(min(nnames, 5000)):
            nrva = struct.unpack_from('<I', self.d, no + i * 4)[0]
            names.append(self.cstr(self.rva2off(nrva)))
        return names


KEY_STRINGS = [
    'd3d9', 'd3d11', 'dxgi', 'opengl32', 'dinput8', 'dinput', 'xinput',
    'hell_shark', 'gw_body', 'gw_', 'font_size', 'UIFontByResolution',
    'steam_api', 'ali213', 'shader', 'IDXGISwapChain', 'Present',
]


def find_strings(pe, needles):
    d = pe.d
    hits = {}
    low = d.lower()
    for n in needles:
        nb = n.encode('latin1')
        cnt = low.count(nb)
        wb = n.encode('utf-16-le')
        wcnt = low.count(wb)
        if cnt or wcnt:
            hits[n] = (cnt, wcnt)
    return hits


def report(path):
    print('=' * 78)
    print(path)
    try:
        pe = PE(path)
    except Exception as ex:
        print('   !! %s' % ex)
        return
    import datetime
    ts = datetime.datetime.utcfromtimestamp(pe.ts).strftime('%Y-%m-%d %H:%M')
    print('  machine=%s  pe32plus=%s  nsec=%d  size=%d  timestamp=%s'
          % (MACHINE.get(pe.machine, hex(pe.machine)), pe.pe32plus, pe.nsec,
             len(pe.d), ts))
    imps = pe.imports()
    print('  static imports (%d):' % len(imps))
    for dll, fns in imps:
        print('     %-28s %3d  %s' % (dll, len(fns), ', '.join(fns[:8])))
    dimps = pe.delay_imports()
    if dimps:
        print('  delay imports (%d):' % len(dimps))
        for dll, fns in dimps:
            print('     %-28s %3d  %s' % (dll, len(fns), ', '.join(fns[:8])))
    exps = pe.exports()
    if exps:
        print('  exports (%d): %s' % (len(exps), ', '.join(exps[:25])))
    h = find_strings(pe, KEY_STRINGS)
    if h:
        print('  string hits (ascii, utf16):')
        for k, v in h.items():
            print('     %-20s %d, %d' % (k, v[0], v[1]))


def main(argv):
    for a in argv[1:]:
        if os.path.isdir(a):
            for f in sorted(os.listdir(a)):
                p = os.path.join(a, f)
                if os.path.isfile(p) and f.lower().endswith(('.exe', '.dll')):
                    report(p)
        else:
            report(a)


if __name__ == '__main__':
    main(sys.argv)
