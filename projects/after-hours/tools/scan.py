import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
data = open(p,'rb').read(4*1024*1024)
names = [b"GEN8",b"STRG",b"FONT",b"AUDO",b"TPAG",b"SONG",b"SPRT",b"OBJT",b"ROOM",b"CODE",b"VARI",b"FUNC",b"TXTR",b"AGRP",b"LANG",b"EXTN",b"GLOB",b"GMAP",b"BGND",b"PATH",b"SCPT",b"TMLN",b"SHDR",b"FONT"]
for n in names:
    i = data.find(n)
    print(n, "first at", i, data[max(0,i+4):i+12].hex() if i>=0 else "")
