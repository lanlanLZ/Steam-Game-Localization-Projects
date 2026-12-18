"""Package a generated Lua dictionary into a .mod (zip: config.json + patch)."""
import json
import os
import sys
import zipfile

SRC = r"__WORKSPACE__\_build\vt1full.lua"
OUT = r"__WORKSPACE__\_build\VCNText.mod"


def main():
    if not os.path.exists(SRC):
        print("missing", SRC)
        return 1
    cfg = {
        "mod_name": "VCNText",
        "version": "1.1.0",
        "author": "dsh",
        "patch": ["patch/vt1full"],
    }
    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("config.json", json.dumps(cfg, indent=1))
        z.write(SRC, "patch/vt1full.lua")
    print("built", OUT, os.path.getsize(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
