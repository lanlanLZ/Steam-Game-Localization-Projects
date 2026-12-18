import struct

d = open(r"__LOCAL_PATH__", "rb").read()
ST = 11365
p = ST
lines = []
count = struct.unpack_from("<i", d, p)[0]; p += 4
lines.append(f'count={count}')
for k in range(40):
    if p + 4 > len(d):
        lines.append('eof'); break
    n = struct.unpack_from("<i", d, p)[0]
    lines.append(f'{k}: p={hex(p)} n={n}')
    p += 4
    if n == 0:
        continue
    if n > 0:
        s = d[p:p + n].decode('utf-8', 'replace').rstrip('\x00')
        lines.append('   ' + repr(s[:60]))
        p += n
    else:
        s = d[p:p + (-n) * 2].decode('utf-16-le', 'replace').rstrip('\x00')
        lines.append('   U ' + repr(s[:60]))
        p += (-n) * 2
lines.append(f'p now {hex(p)} len {len(d)}')
open(r'__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\table_dbg.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('ok')
