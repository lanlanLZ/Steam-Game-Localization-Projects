import sys
from pathlib import Path

sys.argv = ["nsz"]

sys.path.insert(0, r"__PROJECT_ROOT__/04_工具/nsz_pkg")
from nsz.nut import Keys
from nsz.Fs.Nsp import Nsp
from nsz.nut import aes128

Keys.load_default(r"__PROJECT_ROOT__/04_工具/keys.txt")
path = Path(r"__USER_HOME__/Downloads/35MM/nsp/35MM [0100E640142A2000][v0][US].nsp")
nsp = Nsp()
nsp.open(str(path), "rb")
app = nsp.application()
hdr = app.header
print("magic:", hdr.magic, "sdkVersion:", hdr.sdkVersion, "keyIndex:", hdr.keyIndex)
print("header cryptoType:", hdr.cryptoType, "cryptoType2:", hdr.cryptoType2)
print("titleKeyDec:", hdr.titleKeyDec.hex())
print("keyBlock keys:", [k.hex() for k in hdr.keys])

raw = nsp.f
nca_off = app.offset
sec = hdr.sectionTables[1]
raw.seek(nca_off + sec.offset)
ct = raw.read(0x4000)

key = hdr.titleKeyDec
print("--- XTS tests")
for keyname, k32 in [("titleKey*2", key + key)]:
    for ss in (0x200, 0x1000):
        for secnum in (0, (sec.offset // ss)):
            try:
                xts = aes128.AESXTS(k32, sector=secnum)
                pt = xts.decrypt(ct[: (len(ct) // ss) * ss])
            except Exception as e:
                print(keyname, hex(ss), secnum, "ERR", e)
                continue
            idx = pt.find(b"ROMFS")
            head = pt[:16]
            printable = sum(1 for b in pt[:4096] if 32 <= b < 127 or b in (9, 10, 13))
            print(keyname, "sector_size", hex(ss), "sector", secnum, "ROMFS@", idx, "print%", printable * 100 // 4096, "head", head.hex(), repr(head))
nsp.close()
