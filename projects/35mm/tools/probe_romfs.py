import sys
import struct
from pathlib import Path

sys.argv = ["nsz"]

sys.path.insert(0, r"__PROJECT_ROOT__/04_工具/nsz_pkg")
from nsz.nut import Keys
from nsz.Fs.Nsp import Nsp

KEYS = r"__PROJECT_ROOT__/04_工具/keys.txt"
print("keys loaded:", Keys.load_default(KEYS))

path = Path(r"__USER_HOME__/Downloads/35MM/1.0.3单独补丁/35MM [0100E640142A2800]v196608.nsp")
nsp = Nsp()
nsp.open(str(path), "rb")
print("nsp entries:", [getattr(f, "_path", None) or getattr(f, "name", None) for f in nsp])

app = nsp.application()
print("app:", type(app).__name__)
print("sectionFilesystems:", [type(s).__name__ for s in app.sectionFilesystems])

for i, fs in enumerate(app.sectionFilesystems):
    print("--- section", i, type(fs).__name__, "fsType:", fs.fsType, "cryptoType:", fs.cryptoType)
    if type(fs).__name__ == "Rom":
        fs.seek(0)
        data = fs.read(0x100000)
        print("first 64 bytes hex:", data[:64].hex())
        idx = data.find(b"ROMFS")
        print("ROMFS magic at:", idx)
        if idx >= 0:
            hdr = data[idx:idx + 0x100]
            print("romfs header u32s:", [hex(x) for x in struct.unpack("<8I", hdr[:32])])
nsp.close()
