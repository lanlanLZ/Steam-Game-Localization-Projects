"""Parse a Windows minidump: exception record, thread EIPs, module list."""
import struct, sys

path = sys.argv[1]
d = open(path, 'rb').read()
sig, ver, nstreams, rva_dir, _ = struct.unpack_from('<IIIII', d, 0)
print('signature %08x version %x streams %d' % (sig, ver, nstreams))

streams = {}
for i in range(nstreams):
    t, size, rva = struct.unpack_from('<III', d, rva_dir + i * 12)
    streams.setdefault(t, []).append((size, rva))
print('stream types', sorted(streams))

MODULES = {}
if 4 in streams:
    size, rva = streams[4][0]
    n = struct.unpack_from('<I', d, rva)[0]
    for i in range(n):
        off = rva + 4 + i * 108
        base, ssize, _csum, _ts, namerva = struct.unpack_from('<QIIII', d, off)
        # MINIDUMP_STRING at namerva: u32 length bytes, then utf-16
        ln = struct.unpack_from('<I', d, namerva)[0]
        name = d[namerva + 4: namerva + 4 + ln].decode('utf-16-le', 'ignore')
        MODULES[base] = (ssize, name)
    print('modules', len(MODULES))

def mod_of(addr):
    best = None
    for base, (size, name) in MODULES.items():
        if base <= addr < base + size:
            best = (name, addr - base)
    return best

THREADS = {}
if 3 in streams:
    size, rva = streams[3][0]
    n = struct.unpack_from('<I', d, rva)[0]
    for i in range(n):
        off = rva + 4 + i * 48
        tid, suspend, prio_class, prio, teb, stack_start, stack_size, stack_rva = struct.unpack_from('<IIIIQQII', d, off)
        ctx_size, ctx_rva = struct.unpack_from('<II', d, off + 40)
        THREADS[tid] = dict(teb=teb, stack=(stack_start, stack_size, stack_rva), ctx=(ctx_size, ctx_rva))
    print('threads', len(THREADS))

EXC = None
if 6 in streams:
    size, rva = streams[6][0]
    tid, _align = struct.unpack_from('<II', d, rva)
    code, flags, rec_addr, nparam, _r = struct.unpack_from('<IIQII', d, rva + 8)
    params = struct.unpack_from('<15Q', d, rva + 8 + 32)
    EXC = (tid, code, rec_addr, params[:nparam])
    print('EXCEPTION tid=%d code=0x%08x addr=0x%08x params=%s' % (tid, code, rec_addr, [hex(p) for p in params[:nparam]]))
    print('  exception address module:', mod_of(rec_addr))

def eip_of(tid):
    size, rva = THREADS[tid]['ctx']
    # WOW64_CONTEXT: ContextFlags at 0, Eip at offset 184, Esp 196
    flags = struct.unpack_from('<I', d, rva)[0]
    eip, esp = struct.unpack_from('<II', d, rva + 184)
    return flags, eip, esp

for tid in THREADS:
    if EXC and tid != EXC[0]:
        continue
    flags, eip, esp = eip_of(tid)
    m = mod_of(eip)
    print('thread %d flags=0x%x eip=0x%08x (%s) esp=0x%08x' % (tid, flags, eip, ('%s+0x%x' % m) if m else '?', esp))
    # walk stack
    start, ssize, srva = THREADS[tid]['stack']
    print('  stack', hex(start), ssize)
    if srva:
        words = []
        off = srva
        for k in range(min(ssize // 4, 4096)):
            v = struct.unpack_from('<I', d, off + k * 4)[0]
            words.append(v)
        idx = max(0, (esp - start) // 4)
        chain = []
        for k in range(idx, min(idx + 200, len(words))):
            m2 = mod_of(words[k])
            if m2:
                chain.append((hex(start + k * 4), words[k], m2))
        for c in chain[:24]:
            print('   %s 0x%08x %s+0x%x' % (c[0], c[1], c[2][0].split('\\')[-1], c[2][1]))
