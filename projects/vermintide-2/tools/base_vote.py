"""Find the base offset by voting over all occurrences of known texts."""
import struct
from collections import Counter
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


def all_pos(hay: bytes, needle: bytes):
    i = hay.find(needle)
    while i >= 0:
        yield i
        i = hay.find(needle, i + 1)


CASES = [
    ("properties_block_cost", "Block Cost Reduction", "格挡消耗减免"),
    ("properties_push_block_arc", "Push/Block Angle", "推搡/格挡范围"),
    ("properties_power_vs_chaos", "Power vs. Chaos", "对混沌战力"),
    ("properties_crit_boost", "Critical Hit Damage", "暴击伤害加成"),
    ("properties_power_vs_skaven", "Power vs. Skaven", "对鼠人战力"),
    ("properties_power_vs_armoured", "Power vs. Armoured", "对披甲战力"),
    ("properties_power_vs_large", "Power vs. Monsters", "对怪物战力"),
]

en_votes, zh_votes = Counter(), Counter()
for key, en, zh in CASES:
    h = m64(key.encode()) >> 32
    pos = D.find(struct.pack("<I", h))
    if pos < 0:
        print(f"skip {key}")
        continue
    field = struct.unpack_from("<I", D, pos + 4)[0]
    for p in all_pos(D, en.encode()):
        en_votes[p - field] += 1
    for p in all_pos(D, zh.encode()):
        zh_votes[p - field] += 1
    print(f"{key}: field={field:#x} en_occ={len(list(all_pos(D, en.encode())))} zh_occ={len(list(all_pos(D, zh.encode())))}")

print("\nEN base votes:", [(hex(k), v) for k, v in en_votes.most_common(5)])
print("ZH base votes:", [(hex(k), v) for k, v in zh_votes.most_common(5)])
