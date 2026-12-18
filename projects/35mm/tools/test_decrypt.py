import sys
import struct
from pathlib import Path

sys.argv = ["nsz"]

sys.path.insert(0, r"__PROJECT_ROOT__/04_工具/nsz_pkg")
from nsz.nut import Keys
from nsz.Fs.Nsp import Nsp
from Crypto.Cipher import AES

KEYS = r"__PROJECT_ROOT__/04_工具/keys.txt"
Keys.load_default(KEYS)

path = Path(r"__USER_HOME__/Downloads/35MM/nsp/35MM [0100E640142A2000][v0][US].nsp")
nsp = Nsp()
nsp.open(str(path), "rb")
app = nsp.application()

hdr = app.header
print("header cryptoType:", hdr.cryptoType, "master key:", hdr.masterKey)
print("titleKeyDec:", hdr.titleKeyDec.hex() if hdr.titleKeyDec else None)
print("titleId:", hdr.titleId, "rightsId:", hdr.rightsId)

for i, st in enumerate(hdr.sectionTables):
    print("section", i, "offset:", hex(st.offset), "endOffset:", hex(st.endOffset), "size:", hex(st.endOffset - st.offset) if st.endOffset else "?")

# get raw fs header for section 1 (Rom)
hdr.seek(0x400 + 0x200 * 1)
fsh = hdr.read(0x200)
print("fs header first 0x40:", fsh[:0x40].hex())
print("fs header [0x140:0x160]:", fsh[0x140:0x160].hex())

# raw ciphertext of rom section start
st = hdr.sectionTables[1]
nsp.seek(0)
# NCA base offset inside NSP
nca_offsets = {}
# find nca offset via probe: use nsp entries
base = None
for f in nsp:
    name = getattr(f, "_path", None) or ""
    if str(name).endswith(".nca"):
        print("nca entry:", name, "offset:", hex(f.offset), "size:", hex(f.size))
print("app offset:", hex(getattr(app, "offset", -1)))

nca_off = getattr(app, "offset", 0)
raw = nsp.f  # underlying file
raw.seek(nca_off + st.offset)
ct = raw.read(0x10000)
print("ciphertext first 32:", ct[:32].hex())

key = hdr.titleKeyDec
hdr8 = fsh[0x140:0x148]


def ctr_decrypt(key, counter16, data):
    # AES-CTR, 128-bit big-endian counter
    c = AES.new(key, AES.MODE_CTR, nonce=b"", initial_value=int.from_bytes(counter16, "big"))
    return c.decrypt(data)


cands = {
    "hdr8+zeros": hdr8 + b"\x00" * 8,
    "zeros+hdr8": b"\x00" * 8 + hdr8,
    "hdr8rev+zeros": hdr8[::-1] + b"\x00" * 8,
    "zeros+hdr8rev": b"\x00" * 8 + hdr8[::-1],
    "zeros16": b"\x00" * 16,
}
for name, c16 in cands.items():
    out = ctr_decrypt(key, c16, ct)
    idx = out.find(b"ROMFS")
    printable = sum(1 for b in out[:4096] if 32 <= b < 127 or b in (9, 10, 13))
    print(name, "ROMFS@", idx, "printable%:", printable * 100 // 4096, "head:", out[:24].hex(), repr(out[:24]))
nsp.close()
