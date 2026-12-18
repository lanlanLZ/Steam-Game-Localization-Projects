import re

PATH = r"__PROJECT_ROOT__/03_素材与数据/Data/resources.assets"
data = open(PATH, "rb").read()

print("== Local_* names ==")
for m in re.finditer(rb"Local_[A-Za-z]{2,8}", data):
    print(hex(m.start()), data[m.start():m.start() + 24])

print("\n== '<?xml' occurrences ==")
starts = [m.start() for m in re.finditer(rb"<\?xml", data)]
print(len(starts), [hex(s) for s in starts])
for s in starts:
    head = data[s:s + 200].decode("utf-8", "replace").replace("\r\n", "\\r\\n")
    print(f"\n--- @0x{s:x} ---")
    print(head[:200])

print("\n== total size / tail ==")
print("file size:", hex(len(data)))
