import struct
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb'); d=open(p,'rb').read(4600000)
def u32(o): return struct.unpack_from('<I',d,o)[0]
def u16(o): return struct.unpack_from('<H',d,o)[0]
# STRG
S=4244400; cnt=u32(S+4) if False else u32(S+4)
print("STRG raw at",S, d[S:S+8].hex())
# chunk header is 8 bytes name+len; data starts S+8
cnt=u32(S+8); print("STRG count",cnt)
offs=[u32(S+12+4*i) for i in range(min(cnt,5))]
print("first offsets",offs)
for o in offs[:3]:
    ln=u32(o); print(o, ln, d[o+4:o+4+ln][:60])
last=u32(S+12+4*(cnt-1)); ln=u32(last); print("last",last,ln)
print("blob end approx", last+4+ln)
# FONT
F=3653632; fcnt=u32(F+8); print("FONT count",fcnt, d[F:F+12].hex())
ptr_off=F+12
ptrs=[u32(ptr_off+4*i) for i in range(fcnt)]
print("font ptrs",ptrs)
for i,pt in enumerate(ptrs):
    print("font",i,"at",pt)
    print("  dump:",d[pt:pt+64].hex())
