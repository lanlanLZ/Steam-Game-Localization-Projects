"""UE3 UDK v868 package reader: summary, LZO-compressed chunks, names, imports, exports."""
import struct, zlib, os, sys

sys.path.insert(0, "__TOOLS_DIR__/01_Python/lzokay_pkg")
try:
    import lzokay
except Exception:
    lzokay = None

TAG = 0x9E2A83C1


class Pkg:
    """Parse a UE3 v868 cooked package (with optional UE3 seekfree chunk compression)."""

    def __init__(self, path, verbose=False):
        self.path = path
        self.data = open(path, 'rb').read()
        self.size = len(self.data)
        self.verbose = verbose
        cands = self._summary_candidates()
        ok = False
        for cand in cands:
            if self._try_candidate(cand):
                ok = True
                break
        if not ok:
            raise ValueError('could not parse package: ' + path)

    # ---------- primitive readers ----------
    @staticmethod
    def i32(b, o):
        return struct.unpack_from('<i', b, o)[0]

    @staticmethod
    def u32(b, o):
        return struct.unpack_from('<I', b, o)[0]

    def read_fstring(self, b, o):
        n = self.i32(b, o)
        o += 4
        if n == 0:
            return '', o
        if n < 0:
            n = -n
            return b[o:o + n * 2].split(b'\0\0')[0].decode('utf-16-le', 'replace'), o + n * 2
        return b[o:o + n].split(b'\0')[0].decode('latin-1', 'replace'), o + n

    # ---------- summary ----------
    def _summary_candidates(self):
        d = self.data
        self.tag = self.u32(d, 0)
        self.version = self.u32(d, 4)
        self.file_version = self.version & 0xFFFF
        self.licensee = self.version >> 16
        o = 8
        self.headers_size = self.i32(d, o); o += 4
        self.package_group, o = self.read_fstring(d, o)
        self.package_flags = self.u32(d, o); o += 4
        self.name_count = self.i32(d, o); o += 4
        self.name_offset = self.i32(d, o); o += 4
        self.export_count = self.i32(d, o); o += 4
        self.export_offset = self.i32(d, o); o += 4
        self.import_count = self.i32(d, o); o += 4
        self.import_offset = self.i32(d, o); o += 4
        self.depends_offset = self.i32(d, o); o += 4
        self.f38, self.f3C, self.f40 = struct.unpack_from('<iii', d, o); o += 12
        self.unk38 = self.i32(d, o); o += 4
        self.guid = d[o:o + 16]; o += 16
        self.gen_count = self.i32(d, o); o += 4
        self.generations = [struct.unpack_from('<ii', d, o + 8 * i) for i in range(self.gen_count)]
        o += 8 * self.gen_count
        cands = []
        for shift in (0, 4, 8, 12, 16):
            p = o + shift
            try:
                ev, cv, cf = struct.unpack_from('<iii', d, p)
                cc = self.i32(d, p + 12)
                if cf not in (0, 1, 2) or cc < 0 or cc > 128:
                    continue
                ch = []
                q = p + 16
                for _ in range(cc):
                    ch.append(struct.unpack_from('<iiii', d, q)); q += 16
                if cc and not self._chunks_coherent(ch):
                    continue
                cands.append(dict(shift=shift, engine_version=ev, cooker_version=cv,
                                  compression_flags=cf, chunks=ch, end=q + 4))
            except Exception:
                continue
        # compressed candidates first
        cands.sort(key=lambda c: (0 if c['chunks'] else 1))
        return cands

    def _chunks_coherent(self, ch):
        if ch[0][0] < 64 or ch[0][0] > self.size:
            return False
        for i, (uo, us, co, cs) in enumerate(ch):
            if us <= 0 or cs <= 0 or co <= 0 or co + cs > self.size:
                return False
            if i:
                puo, pus, pco, pcs = ch[i - 1]
                if uo != puo + pus or co < pco + pcs:
                    return False
        return ch[-1][2] + ch[-1][3] == self.size

    def _try_candidate(self, c):
        self.tail_shift = c['shift']
        self.engine_version = c['engine_version']
        self.cooker_version = c['cooker_version']
        self.compression_flags = c['compression_flags']
        self.chunks = c['chunks']
        self.summary_end = c['end']
        self.base = self.chunks[0][0] if self.chunks else 0
        try:
            self.logical = self._decompress_all() if self.chunks else self.data
        except Exception:
            if self.verbose:
                import traceback; traceback.print_exc()
            return False
        try:
            self._parse_names()
            self._parse_imports()
            self._parse_exports()
        except Exception:
            if self.verbose:
                import traceback; traceback.print_exc()
            return False
        # chain validation
        if self.name_table_end + self.base != self.import_offset:
            return False
        if self.import_table_end + self.base > self.export_offset + 8:
            return False
        return True

    # ---------- decompression ----------
    def _decompress_all(self):
        out = bytearray()
        for (uo, us, co, cs) in self.chunks:
            if cs == us:
                out += self.data[co:co + us]
                continue
            tag, bs, sc, su = struct.unpack_from('<IIII', self.data, co)
            if tag != TAG:
                raise ValueError('bad chunk tag %08x at %x' % (tag, co))
            n = (su + bs - 1) // bs
            pairs = [struct.unpack_from('<II', self.data, co + 16 + 8 * i) for i in range(n)]
            p = co + 16 + 8 * n
            for (bc, bu) in pairs:
                raw = self.data[p:p + bc]; p += bc
                if bc == bu:
                    out += raw
                elif self.compression_flags == 2:
                    out += lzokay.decompress(raw, bu)
                elif self.compression_flags == 1:
                    out += zlib.decompress(raw)
                else:
                    raise ValueError('unsupported compression %d' % self.compression_flags)
        return bytes(out)

    def lo(self, off):
        return off - self.base

    # ---------- tables ----------
    def _parse_names(self):
        b, o = self.logical, self.lo(self.name_offset)
        names = []
        for _ in range(self.name_count):
            ln = self.i32(b, o); o += 4
            names.append(b[o:o + ln].split(b'\0')[0].decode('latin-1', 'replace')); o += ln + 8
        self.names = names
        self.name_table_end = o

    def _parse_imports(self):
        b, o = self.logical, self.lo(self.import_offset)
        imps = []
        for _ in range(self.import_count):
            # FObjectImport: ClassPackage(FName), ClassName(FName), PackageIndex(int32), ObjectName(FName)
            cp, cpn, cn, cnn, outer, on, onn = struct.unpack_from('<iiiiiii', b, o)
            imps.append((on, cn, outer, cpn, onn, cp))
            o += 28
        self.imports = imps
        self.import_table_end = o

    def _parse_exports(self):
        b, o = self.logical, self.lo(self.export_offset)
        exps = []
        for i in range(self.export_count):
            cls, sup, outer, name, num = struct.unpack_from('<iiiii', b, o)
            archetype, = struct.unpack_from('<i', b, o + 20)
            obj_lo, obj_hi = struct.unpack_from('<II', b, o + 24)
            ser_sz, ser_off = struct.unpack_from('<ii', b, o + 32)
            eflags, = struct.unpack_from('<I', b, o + 40)
            net_n, = struct.unpack_from('<i', b, o + 44)
            # FObjectExport::Serialize3 (UE3 v868):
            #   ExportFlags, NetObjectCount(array: n + n*int32), Guid(16), U3unk6C(4)
            row_len = 68 + 4 * net_n
            exps.append(dict(idx=i, cls=cls, sup=sup, outer=outer, name=name, num=num,
                             archetype=archetype, obj_flags=(obj_hi << 32) | obj_lo,
                             ser_size=ser_sz, ser_off=ser_off, flags=eflags,
                             net_n=net_n, table_off=o, raw=b[o:o + row_len]))
            o += row_len
        self.exports = exps
        self.export_table_end = o

    # ---------- naming helpers ----------
    def export_name(self, e):
        return self.names[e['name']] if 0 <= e['name'] < len(self.names) else '?%d' % e['name']

    def import_name(self, imp):
        return self.names[imp[0]] if 0 <= imp[0] < len(self.names) else '?%d' % imp[0]

    def class_name(self, e):
        ci = e['cls']
        if ci < 0:
            ii = -ci - 1
            if 0 <= ii < len(self.imports):
                return self.names[self.imports[ii][0]]
        return 'cls%d' % ci

    def outer_path(self, e):
        parts = []
        cur = e
        while cur is not None:
            parts.append(self.export_name(cur))
            oi = cur['outer']
            if oi < 0:
                ii = -oi - 1
                if 0 <= ii < len(self.imports):
                    parts.append('PKG:' + self.import_name(self.imports[ii]))
                break
            if oi == 0:
                break
            cur = self.exports[oi - 1]
        return '.'.join(reversed(parts))

    def summary_line(self):
        return ('%-26s size=%9d hdr=%9d name=%5d@%d exp=%5d@%d imp=%4d@%d comp=%d chunks=%d '
                'shift=%d logical=%d' % (
                    os.path.basename(self.path), self.size, self.headers_size,
                    self.name_count, self.name_offset, self.export_count, self.export_offset,
                    self.import_count, self.import_offset, self.compression_flags,
                    len(self.chunks), self.tail_shift, len(self.logical)))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        k = Pkg(p)
        print(k.summary_line())
