import os, struct, sys
sys.path.insert(0, r"__WORKSPACE__\pylib")
import zstandard as zstd
b=r"__STEAM_DIR__\steamapps\common\Warhammer Vermintide 2\bundle"
dctx=zstd.ZstdDecompressor()
files=[f for f in os.listdir(b) if not f.endswith((".stream",".ini",".sjson",".dictionary"))]
hits=[]
for f in files:
    p=os.path.join(b,f)
    try:
        if not os.path.isfile(p) or os.path.getsize(p)>40_000_000: continue
        with open(p,"rb") as fh:
            head=fh.read(16)
            if len(head)<16 or head[:4]!=b"\x07\x00\x00\xf0": continue
            csz=struct.unpack_from("<I",head,12)[0]
            frame=fh.read(csz)
        chunk=dctx.decompress(frame, max_output_size=65536)
    except Exception:
        continue
    n1=chunk.count(b"Localize"); n2=chunk.count(b"\x1bLua")
    if n1 or n2: hits.append((f,n1,n2,len(chunk)))
print("hits",len(hits))
for h in hits[:20]: print(h)
