import struct
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
th = struct.pack('<Q', 0x0D972BAB10B40FD3)
pos = []
i = d.find(th)
while i >= 0:
    pos.append(i); i = d.find(th, i+1)
print("records:", len(pos), "first", hex(pos[0]), "last", hex(pos[-1]))
recs = []
for p in pos:
    start = p - 4
    size, = struct.unpack_from('<I', d, start)
    name, = struct.unpack_from('<Q', d, p+8)
    recs.append((start, size, name))
print("table start", hex(recs[0][0]), "table end", hex(recs[-1][0]+24))
data_start = recs[-1][0] + 24
print("data start", hex(data_start), "file", hex(len(d)))
print("size sum", sum(r[1] for r in recs), "data avail", len(d)-data_start)
off = data_start
for k,(s,size,name) in enumerate(recs[:8]):
    chunk = d[off:off+size]
    print(k, "size", size, "name", "%016X"%name, "head", chunk[:40])
    off += size
