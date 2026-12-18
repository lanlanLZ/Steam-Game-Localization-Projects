import os
base=r"__WORKSPACE__\vermintide2_cn"
for f in ("boot.bin","menu.bin"):
    d=open(os.path.join(base,f),"rb").read()
    print(f, len(d), "Localize:", d.count(b"Localize"), "scripts/mods:", d.count(b"scripts/mods"), "lua:", d.count(b"lua"))
