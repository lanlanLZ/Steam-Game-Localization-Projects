import json, struct, collections
import patch_assets as P
DATA = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
HITS = json.load(open("en_hits2.json", encoding="utf-8"))
def pad4(n): return (4 - n % 4) % 4
files = {}
cnt = collections.Counter()
samples = collections.defaultdict(list)
for h in HITS:
    f = h["file"]; pid = h["obj"][0]; cls = h["obj"][1]; start, end = h["obj"][3], h["obj"][4]
    if f not in files:
        raw = open(DATA+"\\"+f, "rb").read(); info = P.parse_sf(raw)
        files[f] = (raw, info["data_off"])
    raw, do = files[f]
    ob = raw[start:end]
    ln = struct.unpack("<i", ob[12:16])[0]
    fo = 16 + ln + pad4(ln)
    if fo + 50 != len(ob):
        cnt["NON-GUITEXT"] += 1; continue
    fontsize = struct.unpack("<i", ob[fo+20+8:fo+20+12])[0]
    style = struct.unpack("<i", ob[fo+20+12:fo+20+16])[0]
    cnt[(cls, fontsize)] += 1
    if len(samples[fontsize]) < 4:
        samples[fontsize].append((h["pc_id"], cls, h["text_inv"][:60]))
print(cnt.most_common(20))
for fs in sorted(samples):
    print("fontsize", fs, samples[fs][:4])
