import struct

d = open(r"__LOCAL_PATH__", "rb").read()
st = 11365
lines = []
pos = 0x1D
for i in range(6):
    if pos + 8 > st:
        break
    h = struct.unpack_from("<I", d, pos)[0]
    ln = struct.unpack_from("<i", d, pos + 4)[0]
    lines.append(f'entry {i} @{hex(pos)} hash={h:08X} len={ln}')
    if 0 < ln < 200:
        p = pos + 8
        s = d[p:p + ln * 2].decode('utf-16-le', 'replace').rstrip('\x00')
        lines.append(f'   key={s!r}')
        nxt = p + ln * 2
        # show next 16 bytes as ints
        ints = struct.unpack_from('<4I', d, nxt) if nxt + 16 <= len(d) else ()
        lines.append('   after=' + ' '.join(f'{x:08X}' for x in ints))
        pos = nxt + 16
lines.append(f'pos now {hex(pos)} st {hex(st)}')
open(r'__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\probe.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('ok')
