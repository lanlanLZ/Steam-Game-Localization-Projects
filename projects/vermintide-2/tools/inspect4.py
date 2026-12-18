import struct
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
for off in (0x1e60, 0x1e80, 0x1e90):
    print(hex(off), d[off:off+48].hex(' '))
    print("   ", repr(d[off:off+48]))
zh = d.find("西耶那".encode())
print("zh at", hex(zh))
for off in (zh-48, zh-16):
    print(hex(off), d[off:off+64].hex(' '))
    print("   ", d[off:off+64].decode('utf-8','replace'))
