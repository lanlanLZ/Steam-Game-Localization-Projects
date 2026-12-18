import struct

d = open(r"__LOCAL_PATH__", "rb").read()
p = 0x2C65
count = struct.unpack_from("<i", d, p)[0]; p += 4
lines = [f'count={count}']
ok = True
for k in range(count):
    n = struct.unpack_from("<i", d, p)[0]; p += 4
    if n <= 0 or p + n + 4 > len(d):
        lines.append(f'{k}: BAD n={n} at {hex(p-4)}'); ok = False; break
    s = d[p:p + n].decode('utf-8', 'replace').rstrip('\x00')
    p += n
    x = struct.unpack_from("<i", d, p)[0]; p += 4
    lines.append(f'{k}: x={x} {s[:40]!r}')
lines.append(f'end p={hex(p)} len={hex(len(d))} ok={ok}')
open(r'__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\table_dbg2.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('ok', p, len(d))
