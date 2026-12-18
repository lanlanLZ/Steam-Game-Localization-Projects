import struct, sys, os

def analyze(path):
    d = open(path, 'rb').read()
    n = len(d)
    print('=' * 70)
    print(path, n)
    print('header:', d[:48].hex())
    magic = struct.unpack_from('<I', d, 0)[0]
    print('header magic:', hex(magic))
    if magic == 0x5A6F12E1:
        ver = struct.unpack_from('<i', d, 4)[0]
        print('header version:', ver)
        print('  next 8 bytes as i64:', struct.unpack_from('<q', d, 8)[0])
        print('  next 8 bytes as i64:', struct.unpack_from('<q', d, 16)[0])
        print('  20 bytes:', d[24:44].hex())
        print('  bytes 44..64:', d[44:64].hex())
    # footer search
    tail_start = max(0, n - 400)
    tail = d[tail_start:]
    idx = tail.rfind(bytes([0xE1, 0x12, 0x6F, 0x5A]))
    if idx >= 0:
        off = tail_start + idx
        ver = struct.unpack_from('<i', d, off + 4)[0]
        io = struct.unpack_from('<q', d, off + 8)[0]
        isz = struct.unpack_from('<q', d, off + 16)[0]
        print(f'footer @ {off} (n-{n-off}) version={ver} indexOffset={io} indexSize={isz}')
        print('  footer bytes:', d[off:off + 64].hex())
        print('  index head:', d[io:io + 40].hex())
    else:
        print('no footer magic found')

for p in sys.argv[1:]:
    analyze(p)
