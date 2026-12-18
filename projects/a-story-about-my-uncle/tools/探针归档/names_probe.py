import struct, os, re
p = r"__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC\GuidCache.upk"
d = open(p,'rb').read()
print("size", len(d))
pat = b"\x00\x00\x00\x00\x10\x00\x07\x00"
offs = [m.start() for m in re.finditer(re.escape(pat), d)]
print("prefix hits:", len(offs), offs[:8], "...", offs[-5:] if offs else "")
# try parse sequential table from first hit
def parse_from(o):
    names=[]
    while o+12 <= len(d):
        pre = d[o:o+8]
        ln = struct.unpack_from('<i', d, o+8)[0]
        if not (1 <= ln <= 300): break
        s = d[o+12:o+12+ln]
        if len(s) < ln: break
        try: t = s[:-1].decode('ascii')
        except Exception: break
        names.append((o,t))
        o += 12+ln
    return names, o
for start in offs[:3]:
    nm, endo = parse_from(start)
    print(f"start 0x{start:x}: parsed {len(nm)} names, ends at 0x{endo:x}; first={nm[:2]} last={nm[-2:] if nm else None}")
