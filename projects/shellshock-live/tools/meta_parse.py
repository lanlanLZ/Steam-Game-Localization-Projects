#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ShellShock Live / Unity IL2CPP global-metadata.dat 勘察探针（v31，纯标准库，只读）。

用途：不依赖 Il2CppDumper，直接读 typeDefinitions / fields / methods / stringLiteral，
      确认“中文译文挂在哪个 metadata 字符串堆、哪些类型在读它”。本脚本不修改游戏文件，
      也不导出译文/原始文本；游戏更新后 metadata 版本可能变化，需自行核对 magic 与版本号。

用法：
    python tools/meta_parse.py "X:/path/to/ShellShockLive_Data/il2cpp_data/Metadata/global-metadata.dat"
    python tools/meta_parse.py global-metadata.dat "^Localiz"
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

FIELDS = [
    "stringLiteral", "stringLiteralData", "string", "events", "properties", "methods",
    "parameterDefaultValues", "fieldDefaultValues", "fieldAndParameterDefaultValueData",
    "fieldMarshaledSizes", "parameters", "fields", "genericParameters",
    "genericParameterConstraints", "genericContainers", "nestedTypes", "interfaces",
    "vtableMethods", "interfaceOffsets", "typeDefinitions", "images", "assemblies",
    "fieldRefs", "referencedAssemblies", "attributeData", "attributeDataRange",
    "unresolvedVirtualCallParameterTypes", "unresolvedVirtualCallParameterRanges",
    "windowsRuntimeTypeNames", "windowsRuntimeStrings", "exportedTypeDefinitions",
]
TYPEDEF_SIZE = 88   # v31：17*u32 + 8*u16 + bitfield(u32) = 88
METHOD_SIZE = 32
FIELD_SIZE = 12


class Meta:
    def __init__(self, path: str | Path):
        self.path = str(path)
        self.d = Path(path).read_bytes()
        magic, ver = struct.unpack_from("<Ii", self.d, 0)
        if magic != 0xFAB11BAF:
            raise SystemExit(f"不是 Unity IL2CPP metadata（magic={hex(magic)}）")
        self.version = ver
        self.sec: dict[str, tuple[int, int]] = {}
        off = 8
        for f in FIELDS:
            o, c = struct.unpack_from("<Ii", self.d, off)
            off += 8
            self.sec[f] = (o, c)
        self.soff = self.sec["string"][0]

    def name(self, idx: int) -> str:
        if idx < 0:
            return ""
        s = self.soff + idx
        e = self.d.find(b"\x00", s)
        return self.d[s:e].decode("utf-8", "replace")

    def n_types(self) -> int:
        return self.sec["typeDefinitions"][1] // TYPEDEF_SIZE

    def typedef(self, i: int) -> dict:
        o = self.sec["typeDefinitions"][0] + i * TYPEDEF_SIZE
        v = struct.unpack_from("<17I4H", self.d, o)
        v += struct.unpack_from("<4H", self.d, o + 68)
        rest = struct.unpack_from("<I", self.d, o + 84)
        return {
            "name": self.name(v[0]), "ns": self.name(v[1]),
            "nameIndex": v[0], "byvalType": v[2], "declaringType": v[4],
            "parent": v[5], "flags": v[8],
            "fieldStart": v[9], "methodStart": v[10], "eventStart": v[11],
            "propertyStart": v[12], "nestedStart": v[13], "interfacesStart": v[14],
            "vtableStart": v[15], "ifaceOffStart": v[16],
            "bitfield": rest,
        }

    def methods(self, start: int, count: int) -> list[dict]:
        out = []
        for k in range(count):
            o = self.sec["methods"][0] + (start + k) * METHOD_SIZE
            ni, dt, rt, ps, gc, tk, fl, ifl, slot, pc = struct.unpack_from("<6I4H", self.d, o)
            out.append({"name": self.name(ni), "paramCount": pc, "flags": fl, "slot": slot,
                        "token": tk, "declare": dt})
        return out

    def fields(self, start: int, count: int) -> list[dict]:
        out = []
        for k in range(count):
            o = self.sec["fields"][0] + (start + k) * FIELD_SIZE
            ni, ti, tk = struct.unpack_from("<IiI", self.d, o)
            out.append({"name": self.name(ni), "typeIndex": ti, "token": tk})
        return out

    def literals(self):
        lo, lc = self.sec["stringLiteral"]
        do, dc = self.sec["stringLiteralData"]
        blob = self.d[do:do + dc]
        for i in range(lc // 8):
            ln, di = struct.unpack_from("<II", self.d, lo + i * 8)
            yield i, ln, di, blob[di:di + ln].decode("utf-8", "replace")


def search_types(m: Meta, pat: str):
    rx = re.compile(pat, re.I)
    for i in range(m.n_types()):
        t = m.typedef(i)
        if rx.search(t["name"]) or rx.search(t["ns"]):
            yield i, t


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 1
    path = argv[1]
    m = Meta(path)
    print("version", m.version, "types", m.n_types(),
          "methods", m.sec["methods"][1] // METHOD_SIZE,
          "fields", m.sec["fields"][1] // FIELD_SIZE)
    lit_count = m.sec["stringLiteral"][1] // 8
    cjk = 0
    for _, _, _, text in m.literals():
        if re.search(r"[\u4e00-\u9fff]", text):
            cjk += 1
    print("string literals", lit_count, "含 CJK 字面量", cjk)
    pat = argv[2] if len(argv) > 2 else r"^(Localiz|Translat|Lang)"
    td0 = m.sec["typeDefinitions"][0]
    for i, t in search_types(m, pat):
        print(f"\n=== [{i}] {t['ns'] + '.' if t['ns'] else ''}{t['name']}")
        nf = struct.unpack_from("<H", m.d, td0 + i * TYPEDEF_SIZE + 68 - 2)[0]
        nm = struct.unpack_from("<H", m.d, td0 + i * TYPEDEF_SIZE + 64)[0]
        for x in m.fields(t["fieldStart"], nf)[:40]:
            print("   field", x["name"], "typeIdx", x["typeIndex"])
        for x in m.methods(t["methodStart"], nm)[:60]:
            print("   method", x["name"], "params", x["paramCount"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
