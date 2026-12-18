import struct
def murmur64a(data: bytes, seed=0):
    m = 0xc6a4a7935bd1e995
    r = 47
    h = (seed ^ (len(data) * m)) & 0xFFFFFFFFFFFFFFFF
    n = len(data) // 8
    for i in range(n):
        k = struct.unpack_from('<Q', data, i*8)[0]
        k = (k * m) & 0xFFFFFFFFFFFFFFFF
        k ^= k >> r
        k = (k * m) & 0xFFFFFFFFFFFFFFFF
        h ^= k
        h = (h * m) & 0xFFFFFFFFFFFFFFFF
    tail = data[n*8:]
    if tail:
        for i, b in enumerate(tail):
            h ^= b << (8*i)
        h = (h * m) & 0xFFFFFFFFFFFFFFFF
    h ^= h >> r
    h = (h * m) & 0xFFFFFFFFFFFFFFFF
    h ^= h >> r
    return h
cands = ["localization","localization/game","resource_packages/strings","strings","en","zh","english","schinese",
         "localization/game/en","localization/game/zh","localization/en","localization/zh",
         "localization/strings","game","subtitles"]
for c in cands:
    print("%-28s %016X" % (c, murmur64a(c.encode())))
