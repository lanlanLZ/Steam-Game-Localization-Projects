import struct, zlib, sys, os, tempfile, mmap
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def unpack_to(path, outpath):
    d = open(path,'rb').read()
    magic, total, unk, first = struct.unpack_from('<4I', d, 0)
    pos = 16; size = first
    with open(outpath,'wb') as f:
        written = 0
        while True:
            if pos + size > len(d): break
            o = zlib.decompressobj()
            try: part = o.decompress(d[pos:pos+size]) + o.flush()
            except Exception: break
            need = total - written
            if need <= 0: break
            part = part[:need]
            f.write(part); written += len(part)
            pos += size
            if pos + 4 > len(d): break
            size = struct.unpack_from('<I', d, pos)[0]; pos += 4
            if size == 0 or size > len(d): break
    return written

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
name = sys.argv[1] if len(sys.argv) > 1 else "ebda24d939c5b15c"
tmp = os.path.join(tempfile.gettempdir(), f"bundle_{name}.bin")
n = unpack_to(os.path.join(g,name), tmp)
print("unpacked", n, "->", tmp)
pats = [b'hell_shark', b'gw_body', b'gw_fonts', b'arial', b'.font']
with open(tmp,'rb') as f:
    mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    for p in pats:
        idx = []; i = mm.find(p)
        while i != -1 and len(idx) < 20:
            idx.append(i); i = mm.find(p, i+1)
        print(p, len(idx), idx[:10])
        for i in idx[:2]:
            print("   ctx:", mm[max(0,i-60):i+80])
    mm.close()
