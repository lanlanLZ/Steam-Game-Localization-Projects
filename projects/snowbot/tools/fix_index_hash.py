import hashlib, struct, os

PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
d = bytearray(open(PAK, 'rb').read())

# footer
f = len(d) - 204
magic, ver = struct.unpack_from('<Ii', d, f)
idx_off, idx_size = struct.unpack_from('<qq', d, f + 8)
print('footer at', f, hex(magic), ver, idx_off, idx_size)
h = hashlib.sha1(bytes(d[idx_off:idx_off + idx_size])).digest()
struct.pack_into('<20s', d, f + 24, h)
open(PAK, 'wb').write(bytes(d))
print('index hash updated', h.hex())
