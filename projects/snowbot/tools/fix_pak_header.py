import os, shutil, struct

SRC = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
DST_DIR = r"__LOCAL_PATH__"
DST = os.path.join(DST_DIR, "SnowBot-Windows.pak")
os.makedirs(DST_DIR, exist_ok=True)

shutil.copyfile(SRC, DST)
data = bytearray(open(DST, 'rb').read())

FOOTER_SIZE = 204
footer = bytes(data[-FOOTER_SIZE:])
print('footer magic:', footer[:4].hex(), 'version:', struct.unpack_from('<i', footer, 4)[0])

# header = same FPakInfo layout as the footer
data[0:FOOTER_SIZE] = footer
open(DST, 'wb').write(data)

chk = open(DST, 'rb').read(16)
print('new header:', chk.hex())
print('magic ok:', chk[:4] == bytes([0xE1, 0x12, 0x6F, 0x5A]))
print('written', DST, os.path.getsize(DST))
