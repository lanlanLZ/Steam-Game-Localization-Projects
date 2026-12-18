import json, struct, collections
import patch_assets as P
DATA = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
HITS = json.load(open("en_hits2.json", encoding="utf-8"))
def pad4(n): return (4 - n % 4) % 4
files = {}
cnt = collections.Counter(); samples = collections.defaultdict(list)
for h in HITS:
    f = h["file"]; pid = h["obj"][0]; cls = h["obj"][1]; start, end = h["obj"][3], h["obj"][4]
    if cls != 132: continue
    if f not in files:
        raw = open(DATA+"\\"+f, "rb").read(); info = P.parse_sf(raw); files[f] = (raw, info["data_off"])
    raw, do = files[f]
    ob = raw[start:end]
    fs = struct.unpack("<i", ob[-14:-10])[0]
    style = struct.unpack("<i", ob[-10:-6])[0]
    cnt[(fs, style)] += 1
    if len(samples[fs]) < 5: samples[fs].append(h["text_inv"][:52])
print(cnt.most_common(12))
for fs in sorted(samples): print("fontsize", fs, samples[fs])
