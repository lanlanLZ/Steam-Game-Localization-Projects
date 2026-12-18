import struct, os, sys
base = r"__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC"
files = ["GuidCache.upk","WinDrv.u","UTEditor.u","Startup_LOC_INT.upk","Maps\\ASAMUEntry.asamu","Startup.upk","Engine.u","GFxUI.u"]
for fn in files:
    p = os.path.join(base, fn)
    d = open(p,'rb').read(0x200)
    size = os.path.getsize(p)
    print(f"\n== {fn} size={size}")
    for off in range(0x04, 0x24, 4):
        v = struct.unpack_from('<I', d, off)[0]
        print(f"  u32@0x{off:02x} = {v:12d}  0x{v:08x}")
