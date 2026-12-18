"""Patch a GameMaker runner exe so it never forces a restart through Steam.

The runner resolves SteamAPI_RestartAppIfNecessary dynamically (LoadLibrary +
GetProcAddress), stores the pointer in a global, and later tail-calls it.  We
find that global and rewrite the single `call dword ptr [global]` into
`xor eax,eax` + NOPs, so the check always reports "no restart needed".

Usage: python tools/unsteam.py <exe-in> <exe-out>
"""
import struct
import sys

NAME = b"SteamAPI_RestartAppIfNecessary\0"


def load(path):
    data = bytearray(open(path, "rb").read())
    e = struct.unpack_from("<I", data, 0x3C)[0]
    coff = e + 4
    nsec = struct.unpack_from("<H", data, coff + 2)[0]
    optsz = struct.unpack_from("<H", data, coff + 16)[0]
    opt = coff + 20
    plus = struct.unpack_from("<H", data, opt)[0] == 0x20B
    base = struct.unpack_from("<Q" if plus else "<I", data, opt + (24 if plus else 28))[0]
    secoff = opt + optsz
    secs = []
    for i in range(nsec):
        b = secoff + i * 40
        vsize, va, rawsize, rawoff = struct.unpack_from("<IIII", data, b + 8)
        secs.append((va, vsize, rawoff, rawsize))
    return data, base, secs


def off2va(secs, base, off):
    for va, vsize, rawoff, rawsize in secs:
        if rawoff <= off < rawoff + rawsize:
            return base + va + (off - rawoff)
    return None


def find_all(data, pat):
    out, p = [], 0
    while True:
        p = data.find(pat, p)
        if p < 0:
            return out
        out.append(p)
        p += 1


def main():
    src, dst = sys.argv[1], sys.argv[2]
    data, base, secs = load(src)

    s = data.find(NAME)
    if s < 0:
        raise SystemExit("name string not found")
    name_va = off2va(secs, base, s)
    print("name va = 0x%x" % name_va)

    # find code that pushes the name, then stores the resolved pointer to a global
    slots = set()
    for ref in find_all(data, struct.pack("<I", name_va)):
        window = data[ref:ref + 64]
        for m in range(len(window) - 5):
            op = window[m:m + 2]
            if op in (b"\x89\x2d", b"\x89\x05", b"\xa3\x00"):
                if op == b"\xa3\x00":
                    if window[m + 1:m + 2] != b"\x00":
                        continue
                    slot = struct.unpack_from("<I", window, m + 1)[0] if False else None
                slot = struct.unpack_from("<I", window, m + 2)[0]
                slots.add(slot)
                print("  candidate slot 0x%x (from ref 0x%x)" % (slot, ref))
    if not slots:
        raise SystemExit("no pointer slot found")

    patched = 0
    for slot in sorted(slots):
        for call_off in find_all(data, b"\xff\x15" + struct.pack("<I", slot)):
            print("  patching call at file 0x%x (slot 0x%x)" % (call_off, slot))
            data[call_off:call_off + 6] = b"\x31\xc0\x90\x90\x90\x90"
            patched += 1
    if not patched:
        raise SystemExit("no call site found for slots %s" % sorted(slots))
    open(dst, "wb").write(data)
    print("patched %d call site(s) -> %s" % (patched, dst))


if __name__ == "__main__":
    main()
