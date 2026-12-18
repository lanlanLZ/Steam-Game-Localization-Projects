import os
import re
import struct
import json

PATH = r"__PROJECT_ROOT__/03_素材与数据/Data/resources.assets"
OUT = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis"
os.makedirs(OUT, exist_ok=True)
data = open(PATH, "rb").read()

langs = []
for m in re.finditer(rb"Local_([A-Za-z]{2,8})\x00", data):
    name = "Local_" + m.group(1).decode()
    # after name: pad to 12 then u32 size then xml
    xml_pos = data.find(b"<?xml", m.end())
    length = struct.unpack_from("<I", data, xml_pos - 4)[0]
    blob = data[xml_pos:xml_pos + length]
    langs.append((name, xml_pos, length))
    fn = os.path.join(OUT, name + ".txt")
    with open(fn, "wb") as f:
        f.write(blob)
    print(f"{name}: pos=0x{xml_pos:x} len={length} -> {fn}")

print()
# structure of English + Chinese blobs
for name in ("Local_Eng", "Local_Chi"):
    pos = next(p for n, p, _l in langs if n == name)
    ln = next(l for n, _p, l in langs if n == name)
    blob = data[pos:pos + ln].decode("utf-8")
    tags = re.findall(r"<_([A-Za-z0-9_]+)\s*>", blob)
    print(f"== {name}: {len(blob)} chars, {len(tags)} tag instances, unique tags:")
    from collections import Counter
    c = Counter(tags)
    for t, n in c.most_common():
        print(f"   <_{t}> x{n}")
    print("first 1500 chars:")
    print(blob[:1500].replace("\r\n", "\\r\\n\n"))
    print()
