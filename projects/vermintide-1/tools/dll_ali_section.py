import struct, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.dll"
d = open(p,'rb').read()
sec_off, sec_size = 0x28400, 0x27200
s = d[sec_off:sec_off+sec_size]
print("section size", len(s))
print("head:", s[:64].hex(' '))
for width in (2,4):
    vals = [int.from_bytes(s[i:i+width],'little') for i in range(0, 512, width)]
    print(f"u{width*8} first 32:", [hex(v) for v in vals[:32]])
# look for ascending runs of u16 in CJK range
u16 = struct.unpack_from('<%dH' % (len(s)//2), s, 0)
runs = []
cur = []
for v in u16[:20000]:
    if 0x4E00 <= v <= 0x9FFF:
        cur.append(v)
        if len(cur) >= 5:
            runs.append((len(cur), cur[:5], cur[-3:]))
            cur = []
    else:
        cur = []
print("cjk u16 runs(>=5):", len(runs), runs[:5])
# count values in CJK range overall
cjk = sum(1 for v in u16 if 0x4E00 <= v <= 0x9FFF)
print("u16 in CJK:", cjk, "of", len(u16))
# u32
u32 = struct.unpack_from('<%dI' % (len(s)//4), s, 0)
cjk32 = [v for v in u32 if 0x4E00 <= v <= 0x9FFF]
print("u32 in CJK:", len(cjk32), cjk32[:10])
