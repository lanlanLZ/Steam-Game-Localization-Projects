import struct, zlib, os
base = r"__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC"

def chunk_at(d, off):
    tag, block, comp, uncomp = struct.unpack_from('<IIII', d, off)
    assert tag == 0x9E2A83C1, hex(tag)
    nb = (uncomp + block - 1)//block
    pairs = [struct.unpack_from('<II', d, off+16+i*8) for i in range(nb)]
    data_off = off+16+nb*8
    return block, comp, uncomp, pairs, data_off

for fn, offs in [("ASAMUFrontEndFlash.upk",[379693]), ("Startup.upk",[5065,711333]), ("ASAMUEntry.asamu",[0]), ("Startup_LOC_INT.upk",[953])]:
    p=os.path.join(base,fn); d=open(p,'rb').read()
    print(f"\n== {fn}")
    for off in offs:
        if off+16>len(d): print("  out of range"); continue
        tag=struct.unpack_from('<I',d,off)[0]
        if tag!=0x9E2A83C1: print(f"  @{off}: tag {tag:08x}"); continue
        try:
            block, comp, uncomp, pairs, do = chunk_at(d, off)
        except Exception as e:
            print("  parse fail", e); continue
        print(f"  block={block} comp={comp} uncomp={uncomp} nblocks={len(pairs)} dataoff={do} filelen={len(d)} pairs={pairs[:3]}")
        head=d[do:do+16]
        print("  data head:", head.hex())
        ok=0; fail=0
        o=do
        outs=[]
        for (c,u) in pairs:
            blob=d[o:o+c]; o+=c
            if not blob: break
            for w in (15,-15,31):
                try:
                    x=zlib.decompress(blob, w); outs.append(len(x)); ok+=1; break
                except Exception: pass
            else:
                fail+=1
        print(f"  zlib: ok={ok} fail={fail} sizes={outs[:4]}")
