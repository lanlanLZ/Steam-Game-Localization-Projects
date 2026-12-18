import struct

p_in = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
d = open(p_in, 'rb').read()
ST = 0x2C65

def rd_str(p):
    n = struct.unpack_from('<i', d, p)[0]; p += 4
    if n > 0:
        s = d[p:p+n].decode('utf-8', 'replace').rstrip('\x00'); p += n
    elif n < 0:
        s = d[p:p+(-n)*2].decode('utf-16-le', 'replace').rstrip('\x00'); p += (-n)*2
    else:
        s = ''
    return s, p

p = ST
count = struct.unpack_from('<i', d, p)[0]; p += 4
table = []
for _ in range(count):
    s, p = rd_str(p)
    x = struct.unpack_from('<i', d, p)[0]; p += 4
    table.append(s)
print('count', count, 'end', hex(p), 'len', hex(len(d)))
for i in (0, 17, 44, 58, 67, 78, 90, 116):
    print(i, table[i][:60])
