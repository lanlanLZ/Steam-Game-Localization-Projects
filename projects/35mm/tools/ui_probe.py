import struct, sys, os
sys.path.insert(0, r"__PROJECT_ROOT__/04_工具")
from patch_assets import parse_sf
from PIL import Image

DATA = r"__STEAM_DIR__/steamapps/common/35MM/35MM_Data/"
raw = open(DATA + "sharedassets1.assets", "rb").read()
info = parse_sf(raw); data_off = info["data_off"]
by_pid = {o["path_id"]: o for o in info["objs"]}

def get_obj(pid):
    o = by_pid[pid]
    s = data_off + o["byte_start"]
    return raw[s:s+o["byte_size"]], o

for pid in [349, 372, 377, 348, 679]:
    b, o = get_obj(pid)
    name = struct.unpack_from("<i", b, 0)[0]
    nm = b[4:4+name].decode("utf-8")
    ints = struct.unpack_from("<12i", b, 4+name)
    print("pid", pid, "size", o["byte_size"], "name", nm, "ints", ints)
    print("  hex0:", b[:48].hex())
    # tail check
    print("  tail32:", b[-32:].hex())

# extract last 8192 bytes as alpha and save pngs
os.makedirs(r"__PROJECT_ROOT__/03_素材与数据/ui_final", exist_ok=True)
for pid in [349, 372, 377, 348, 679]:
    b, o = get_obj(pid)
    name = struct.unpack_from("<i", b, 0)[0]
    nm = b[4:4+name].decode("utf-8")
    data = b[-8192:]
    im = Image.new("RGBA", (128, 64))
    px = im.load()
    nz = 0
    for y in range(64):
        for x in range(128):
            a = data[y*128+x]
            if a: nz += 1
            px[x, y] = (255, 255, 255, a)
    im2 = im.resize((128*6, 64*6), Image.NEAREST)
    im2.save(r"__PROJECT_ROOT__/03_素材与数据/ui_final/%s.png" % nm)
    print(nm, "nonzero alpha", nz, "bbox?")
