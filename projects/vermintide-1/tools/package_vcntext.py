"""Package the full dictionary into a VCNText.mod (a zip, like every other mod).

Layout matches the community mods:
    config.json
    patch/vt1full.lua
"""
import json
import os
import sys
import zipfile

LUA = r"__WORKSPACE__\_build\vt1full.lua"
OUT = r"__WORKSPACE__\_build\VCNText.mod"

CONFIG = {
    "mod_name": "VCNText",
    "version": "1.0.0",
    "author": "dsh",
    "patch": ["patch/vt1full"],
}


def main():
    if not os.path.exists(LUA):
        print("missing", LUA)
        return 1
    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("config.json", json.dumps(CONFIG, indent="\t", ensure_ascii=False))
        z.write(LUA, "patch/vt1full.lua")
    size = os.path.getsize(OUT)
    with zipfile.ZipFile(OUT) as z:
        names = z.namelist()
        info = {i.filename: i.file_size for i in z.infolist()}
    print("wrote", OUT, size, "bytes")
    print("contents:", names)
    print("uncompressed:", info)
    return 0


if __name__ == "__main__":
    sys.exit(main())
