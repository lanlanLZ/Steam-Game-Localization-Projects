import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
fp = open(p,'rb'); fp.seek(0,2); total = fp.tell()
def rd(o,n):
    fp.seek(o); return fp.read(n)
off = 192
while off + 8 <= total:
    h = rd(off,8)
    n,l = struct.unpack('<4sI', h)
    nm = n.decode('latin1')
    ok = all(32 <= c < 127 for c in n)
    print(f"{off:>11} {nm!r:8} len={l:>11}")
    if not ok or l > total:
        print("  ^^ chain broken"); break
    off += 8 + l
