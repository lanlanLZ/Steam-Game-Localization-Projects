import struct, os, re, sys

def parse_chain(d, o, limit=200000):
    names=[]
    start=o
    while o+12 <= len(d) and len(names)<limit:
        if d[o:o+4] != b"\x00\x00\x00\x00": break
        # second word varies; require bytes 4..8 pattern: 00xx 0y00? loose: d[o+5] small
        ln = struct.unpack_from('<i', d, o+8)[0]
        if not (1 <= ln <= 300): break
        raw = d[o+12:o+12+ln]
        if len(raw) < ln: break
        if raw[-1] != 0: break
        try:
            t = raw[:-1].decode('ascii')
        except Exception:
            break
        names.append(t)
        o += 12+ln
    return names, o

def scan(path, needles):
    d = open(path,'rb').read()
    print(f"\n=== {path} size={len(d)}")
    tag = b"\xc1\x83\x2a\x9e"
    offs=[]; i=d.find(tag)
    while i!=-1:
        offs.append(i); i=d.find(tag,i+1)
    print(" tag count:", len(offs), "first:", offs[:6])
    pref = b"\x00\x00\x00\x00\x10\x00\x07\x00"
    hits=[]; i=d.find(pref)
    while i!=-1:
        hits.append(i); i=d.find(pref,i+1)
    print(" name-prefix hits:", len(hits))
    best=None
    for h in hits[:50]:
        nm,end = parse_chain(d,h)
        if best is None or len(nm)>len(best[0]): best=(nm,end,h)
    if best:
        nm,end,h=best
        print(f" longest chain from 0x{h:x}: {len(nm)} names end=0x{end:x}; first={nm[:3]}")
        low=[n.lower() for n in nm]
        for nd in needles:
            idx=[i for i,n in enumerate(low) if nd.lower() in n]
            print(f"   needle {nd!r}: {len(idx)} hits", [nm[i] for i in idx[:6]])
        return nm
    return []

base = r"__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC"
needles = ["UI_Fonts","ASAMUSubtitleFont","ASAMUFonts","Font"]
for fn in ["Startup.upk","Startup_LOC_INT.upk","Engine.u","ASAMUFrontEndFlash.upk"]:
    scan(os.path.join(base,fn), needles)
