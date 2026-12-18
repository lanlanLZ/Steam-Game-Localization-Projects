import os, struct, sys
sys.path.insert(0, r"__WORKSPACE__\pylib")
import zstandard as zstd
def m64(data, seed=0):
    m=0xc6a4a7935bd1e995; r=47
    h=(seed ^ (len(data)*m)) & 0xFFFFFFFFFFFFFFFF
    n=len(data)//8
    for i in range(n):
        k=struct.unpack_from("<Q",data,i*8)[0]
        k=(k*m)&0xFFFFFFFFFFFFFFFF; k^=k>>r; k=(k*m)&0xFFFFFFFFFFFFFFFF
        h^=k; h=(h*m)&0xFFFFFFFFFFFFFFFF
    tail=data[n*8:]
    for i,b in enumerate(tail): h^=b<<(8*i)
    if tail: h=(h*m)&0xFFFFFFFFFFFFFFFF
    h^=h>>r; h=(h*m)&0xFFFFFFFFFFFFFFFF; h^=h>>r
    return h
b=r"__STEAM_DIR__\steamapps\common\Warhammer Vermintide 2\bundle"
th=struct.pack("<Q", m64(b"lua"))
print("type hash lua", th.hex())
dctx=zstd.ZstdDecompressor()
hits=[]
files=[f for f in os.listdir(b) if not f.endswith(".stream") and not f.endswith(".ini") and not f.endswith(".sjson") and not f.endswith(".dictionary")]
print("files",len(files))
for i,f in enumerate(files):
    p=os.path.join(b,f)
    if not os.path.isfile(p) or os.path.getsize(p)>40_000_000: continue
    with open(p,"rb") as fh:
        head=fh.read(16)
        if len(head)<16 or head[:4]!=b"\x07\x00\x00\xf0": continue
        csz=struct.unpack_from("<I",head,12)[0]
        frame=fh.read(csz)
    try:
        chunk=dctx.decompress(frame, max_output_size=65536)
    except Exception:
        continue
    if th in chunk:
        hits.append((f,chunk.count(th)))
print("hits",len(hits))
for f,c in hits[:30]: print(f,c)
