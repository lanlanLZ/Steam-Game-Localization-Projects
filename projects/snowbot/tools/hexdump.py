import sys, struct

p = sys.argv[1]
start = int(sys.argv[2], 0)
length = int(sys.argv[3], 0)
d = open(p, 'rb').read()
chunk = d[start:start + length]
for row in range(0, len(chunk), 16):
    bs = chunk[row:row + 16]
    hexs = ' '.join(f'{b:02X}' for b in bs)
    asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in bs)
    print(f'{start + row:08X}  {hexs:<48}  {asc}')
