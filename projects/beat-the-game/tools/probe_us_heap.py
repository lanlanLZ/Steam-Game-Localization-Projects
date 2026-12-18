# -*- coding: utf-8 -*-
"""解析 .NET 程序集的 #US 用户字符串堆，导出所有 C# 字符串字面量。
用法: python probe_us_heap.py <dll> [out.txt]
"""
import sys
import struct


def parse(path):
    d = open(path, "rb").read()
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    nsec = struct.unpack_from("<H", d, pe + 6)[0]
    opt_sz = struct.unpack_from("<H", d, pe + 20)[0]
    opt = pe + 24
    magic = struct.unpack_from("<H", d, opt)[0]
    dd = opt + (96 if magic == 0x10B else 112)
    clr_rva, clr_sz = struct.unpack_from("<II", d, dd + 14 * 8)
    secs = []
    for i in range(nsec):
        o = pe + 24 + opt_sz + i * 40
        vsz, vaddr = struct.unpack_from("<II", d, o + 8)
        praw = struct.unpack_from("<I", d, o + 20)[0]
        secs.append((vaddr, vsz, praw))

    def off(rva):
        for vaddr, vsz, praw in secs:
            if vaddr <= rva < vaddr + max(vsz, 1):
                return praw + (rva - vaddr)
        return None

    clr = off(clr_rva)
    md_rva = struct.unpack_from("<I", d, clr + 8)[0]
    md = off(md_rva)
    ver_len = struct.unpack_from("<I", d, md + 12)[0]
    p = md + 16 + ver_len
    p += 2  # flags
    nstreams = struct.unpack_from("<H", d, p)[0]
    p += 2
    streams = {}
    for _ in range(nstreams):
        so = struct.unpack_from("<I", d, p)[0]
        ss = struct.unpack_from("<I", d, p + 4)[0]
        p += 8
        end = d.index(b"\x00", p)
        name = d[p:end].decode("ascii", "replace")
        p = end + 1
        p += (-(p - md)) % 4
        streams[name] = (md + so, ss)
    if "#US" not in streams:
        return []
    base, size = streams["#US"]
    out = []
    i = 1
    while i < size:
        b = d[base + i]
        if b & 0x80 == 0:
            ln = b
            i += 1
        elif b & 0xC0 == 0x80:
            ln = ((b & 0x3F) << 8) | d[base + i + 1]
            i += 2
        else:
            ln = ((b & 0x1F) << 24) | (d[base + i + 1] << 16) | (d[base + i + 2] << 8) | d[base + i + 3]
            i += 4
        if ln == 0:
            continue
        raw = d[base + i:base + i + ln - 1]
        try:
            if ln > 1:
                out.append(raw.decode("utf-16-le", "replace"))
        except Exception:
            pass
        i += ln
        if i % 1:
            pass
    return out


if __name__ == "__main__":
    path = sys.argv[1]
    ss = parse(path)
    print(f"# {len(ss)} literals from {path}")
    dst = sys.argv[2] if len(sys.argv) > 2 else None
    if dst:
        with open(dst, "w", encoding="utf-8") as f:
            for s in ss:
                f.write(s.replace("\n", "\\n") + "\n")
        print("# written", dst)
    else:
        for s in ss[:80]:
            print(repr(s))
