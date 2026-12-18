import zlib, sys

pak = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
d = open(pak, 'rb').read()
start, end = 0x924800, 0x926C38
MAGIC = bytes([0x0E, 0x33, 0x74, 0x2E])
hits = []
for i in range(start, end):
    for wbits in (15, -15, 31):
        try:
            o = zlib.decompressobj(wbits)
            out = o.decompress(d[i:i + 200000], 8000000)
            if len(out) > 1000:
                hits.append((i, wbits, len(out), out[:4].hex(), out[:60]))
                if len(hits) > 12:
                    raise SystemExit
        except SystemExit:
            raise
        except Exception:
            pass
for h in hits:
    print(h)
print('done', len(hits))
