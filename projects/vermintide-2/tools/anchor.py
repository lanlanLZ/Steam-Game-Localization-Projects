"""Anchor test: for several known keys, compare the index's second field with the
position of the known English/Chinese text, to see whether the field is an offset
and what its base is."""
import struct
from pathlib import Path

D = Path(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin").read_bytes()


def m64(data: bytes, seed: int = 0) -> int:
    m = 0xC6A4A7935BD1E995
    r = 47
    h = (seed ^ (len(data) * m)) & 0xFFFFFFFFFFFFFFFF
    n = len(data) // 8
    for i in range(n):
        k = struct.unpack_from("<Q", data, i * 8)[0]
        k = (k * m) & 0xFFFFFFFFFFFFFFFF
        k ^= k >> r
        k = (k * m) & 0xFFFFFFFFFFFFFFFF
        h ^= k
        h = (h * m) & 0xFFFFFFFFFFFFFFFF
    tail = data[n * 8:]
    for i, b in enumerate(tail):
        h ^= b << (8 * i)
    if tail:
        h = (h * m) & 0xFFFFFFFFFFFFFFFF
    h ^= h >> r
    h = (h * m) & 0xFFFFFFFFFFFFFFFF
    h ^= h >> r
    return h


def h32(key: str) -> int:
    return m64(key.encode()) >> 32


CASES = [
    ("properties_block_cost", "Block Cost Reduction", "格挡消耗减免"),
    ("properties_push_block_arc", "Push/Block Angle", "推搡/格挡范围"),
    ("properties_power_vs_chaos", "Power vs. Chaos", "对混沌战力"),
    ("properties_crit_boost", "Critical Hit Damage", "暴击伤害加成"),
    ("properties_power_vs_skaven", "Power vs. Skaven", "对鼠人战力"),
]

for key, en, zh in CASES:
    h = h32(key)
    pos = D.find(struct.pack("<I", h))
    if pos < 0:
        print(f"{key}: hash not found")
        continue
    field = struct.unpack_from("<I", D, pos + 4)[0]
    pe = D.find(en.encode())
    pz = D.find(zh.encode())
    print(f"{key}")
    print(f"  entry={pos:#x} field={field:#x} ({field})")
    print(f"  en_text={pe:#x} base_en={pe-field:#x}" if pe >= 0 else "  en_text not found")
    print(f"  zh_text={pz:#x} base_zh={pz-field:#x}" if pz >= 0 else "  zh_text not found")
