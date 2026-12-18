import struct, re
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
print("u32@0", struct.unpack_from('<I', d, 0)[0])
for off in range(0x590, 0x620, 16):
    print('%04X  %s  %s' % (off, d[off:off+16].hex(' '), ''.join(chr(x) if 32<=x<127 else '.' for x in d[off:off+16])))
# try gbk decode
i = d.find(b'\xce\xd2\xbd\xf0')  # 我今 in GBK
print("gbk probe at", hex(i))
if i>0:
    try:
        print(d[i-20:i+60].decode('gbk','replace'))
    except Exception as e:
        print(e)
