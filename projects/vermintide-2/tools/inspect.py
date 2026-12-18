import re, struct
p = r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin"
d = open(p,'rb').read()
print("size", len(d))
print("head", d[:16].hex())
for off in range(0,0x120,16):
    print('%04X  %s  %s' % (off, d[off:off+16].hex(' '), ''.join(chr(x) if 32<=x<127 else '.' for x in d[off:off+16])))
zh = re.findall(rb'(?:[\xe4-\xe9][\x80-\xbf]{2}){2,}', d)
print("zh runs:", len(zh))
for s in zh[:10]:
    print("  ", s[:60].decode('utf-8','replace'))
# ascii words sample
words = re.findall(rb'[A-Za-z][A-Za-z ,.\'%-]{12,}', d)
print("ascii runs:", len(words))
for s in words[:5]:
    print("  ", s[:90])
