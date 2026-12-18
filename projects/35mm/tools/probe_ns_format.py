import json
import struct

ROOT = r"__PROJECT_ROOT__/03_素材与数据/Data"

with open(r"__PROJECT_ROOT__/04_工具/cjk_strings.json", encoding="utf-8") as f:
    rows = json.load(f)

by_file = {}
for r in rows:
    by_file.setdefault(r["file"], []).append(r)
print("per-file real-Chinese counts:")
for k, v in sorted(by_file.items(), key=lambda kv: -len(kv[1])):
    print(f"  {k}: {len(v)}")

print()
print("samples from resources.assets:")
for r in by_file.get("resources.assets", [])[:6]:
    off = r["offset"]
    print(f"  @0x{off:x} {r['text']!r}")

def show(path, offs, before=48, after=64):
    data = open(path, "rb").read()
    for off in offs:
        lo = max(0, off - before)
        seg = data[lo:off + after]
        print(f"\n=== {path} @0x{off:x} (prev int32s: "
              + ", ".join(str(struct.unpack_from("<i", data, off - 4 * i)[0])
                          for i in range(1, 4)) + ")")
        print("hex :", seg.hex())
        try:
            print("utf8:", seg.decode("utf-8", "replace").replace("\x00", "\\0"))
        except Exception:
            pass

show(ROOT + "/resources.assets", [r["offset"] for r in by_file.get("resources.assets", [])[:3]])
show(ROOT + "/level0", [r["offset"] for r in by_file.get("level0", [])[:3]])
