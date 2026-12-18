import sys
import struct
import re
from pathlib import Path

argv_path = sys.argv[1] if len(sys.argv) > 1 else r"__USER_HOME__/Downloads/35MM/nsp/35MM [0100E640142A2000][v0][US].nsp"
sys.argv = ["nsz"]

sys.path.insert(0, r"__PROJECT_ROOT__/04_工具/nsz_pkg")
from nsz.nut import Keys
from nsz.Fs.Nsp import Nsp

KEYS = r"__PROJECT_ROOT__/04_工具/keys.txt"
Keys.load_default(KEYS)

path = Path(argv_path)
nsp = Nsp()
nsp.open(str(path), "rb")
print("nsp name:", path.name)
print("nsp entries:", [getattr(f, "_path", None) or getattr(f, "name", None) for f in nsp])

app = nsp.application()
print("app:", type(app).__name__, "contentType:", app.header.contentType)
print("sectionFilesystems:", [type(s).__name__ for s in app.sectionFilesystems])

for i, fs in enumerate(app.sectionFilesystems):
    print("--- section", i, type(fs).__name__, "fsType:", fs.fsType, "cryptoType:", fs.cryptoType)
    if type(fs).__name__ == "Rom":
        fs.seek(0)
        data = fs.read(0x200000)
        print("first 64 bytes hex:", data[:64].hex())
        print("first 64 bytes repr:", repr(data[:64]))
        idx = data.find(b"ROMFS")
        print("ROMFS magic at:", idx)
        if idx >= 0:
            print("romfs header u32s:", [hex(x) for x in struct.unpack("<8I", data[idx:idx + 32])])
        else:
            ss = re.findall(rb"[\x20-\x7e]{6,}", data[:200000])
            print("sample strings:", ss[:20])
nsp.close()
