import struct, sys, os

for path in sys.argv[1:]:
    n = os.path.getsize(path)
    with open(path, 'rb') as f:
        head = f.read(80)
        f.seek(max(0, n - 400))
        tail = f.read()
    print('=' * 70)
    print(path, n)
    print('head:', head[:48].hex())
    idx = tail.rfind(bytes([0xE1, 0x12, 0x6F, 0x5A]))
    if idx < 0:
        print('no footer magic'); continue
    off_in_tail = idx
    fo = n - len(tail) + idx
    ver = struct.unpack_from('<i', tail, idx + 4)[0]
    io = struct.unpack_from('<q', tail, idx + 8)[0]
    isz = struct.unpack_from('<q', tail, idx + 16)[0]
    print(f'footer@ {fo} (n-{n-fo}) ver={ver} idxOff={io} idxSize={isz}')
    print('footer bytes:', tail[idx:idx+48].hex())
    with open(path, 'rb') as f:
        f.seek(io)
        print('index head:', f.read(48).hex())
