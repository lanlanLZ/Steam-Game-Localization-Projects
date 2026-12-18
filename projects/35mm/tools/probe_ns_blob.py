import re

PATH = r"__PROJECT_ROOT__/03_素材与数据/Data/resources.assets"
data = open(PATH, "rb").read()
print("file size:", len(data))

pos = data.find(b"ser_Data")
print("first 'ser_Data' at:", hex(pos))
print("context before:", data[pos - 400:pos].hex())
print("context before utf8:", data[pos - 400:pos].decode("utf-8", "replace"))

print("\n---- 6000 bytes from pos-400 ----")
seg = data[pos - 400:pos + 6000]
print(seg.decode("utf-8", "replace").replace("\r\n", "\\r\\n\n"))

for marker in [b"English", b"Russian", b"Japanese", b"Korean", b"Chinese",
               b"_Lang", b"<_", b"$$$$", b"Tr", b"En", b"Ru"]:
    idxs = [m.start() for m in re.finditer(re.escape(marker), data)]
    print(marker, "count:", len(idxs), "first:", [hex(i) for i in idxs[:5]])
