import sys
from pathlib import Path
d = Path(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin").read_bytes()
def valid(seg):
    if not seg or len(seg) > 2000: return False
    try: s = seg.decode("utf-8")
    except UnicodeDecodeError: return False
    return not any(ord(c) < 32 and c not in "\t\n\r" for c in s)
def run(seed):
    left = d.rfind(b"\x00", 0, seed) + 1
    right = d.find(b"\x00", seed)
    if right < 0 or not valid(d[left:right]): return None
    start = left
    while start > 0:
        prev = d.rfind(b"\x00", 0, start-1)
        if prev < 0: break
        if not valid(d[prev+1:start-1]): break
        start = prev+1
    end = right+1
    while end < len(d):
        nxt = d.find(b"\x00", end)
        if nxt < 0 or not valid(d[end:nxt]): break
        end = nxt+1
    return start, end, d[start:end].count(b"\x00")
for seed in (0x1e98, 0x58716, 0x2176113):
    s,e,n = run(seed)
    print(hex(seed), hex(s), hex(e), n)
