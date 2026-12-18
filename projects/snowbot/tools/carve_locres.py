import zlib, sys, os, struct

path = sys.argv[1]
outdir = sys.argv[2]
os.makedirs(outdir, exist_ok=True)
data = open(path, 'rb').read()
print('pak size', len(data))

MAGIC = bytes([0x0E, 0x33, 0x74, 0x2E])
found = 0
# zlib streams begin 0x78 followed by 0x01/0x9C/0xDA (and 0x5E for level)
for i in range(len(data) - 6):
    b0 = data[i]
    if b0 != 0x78:
        continue
    b1 = data[i + 1]
    if b1 not in (0x01, 0x9C, 0xDA, 0x5E):
        continue
    if ((b0 << 8) | b1) % 31 != 0:
        continue
    try:
        d = zlib.decompressobj(15)
        out = d.decompress(data[i:i + 8 * 1024 * 1024], 64 * 1024 * 1024)
        if not d.eof:
            # try with more input
            out += d.decompress(data[i:], 64 * 1024 * 1024)
        if not d.eof:
            continue
        if out.startswith(MAGIC):
            ver = out[16] if len(out) > 16 else -1
            # header: 16 magic bytes? then version
            name = f'locres_{i:08X}_v{ver}.locres'
            open(os.path.join(outdir, name), 'wb').write(out)
            print('LOCRES at', i, 'size', len(out), '->', name)
            found += 1
    except Exception:
        pass
print('found', found)
