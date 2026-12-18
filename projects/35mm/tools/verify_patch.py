"""Offline verification of patched 35MM assets."""
import json, os, struct, sys, io

sys.path.insert(0, r"__PROJECT_ROOT__\04_工具")
import patch_assets as P
from fontTools.ttLib import TTFont

OUT = r"__WORKSPACE__\patch_out\35MM_Data"
DATA = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
HITS = r"__PROJECT_ROOT__\04_工具\en_hits2.json"

hits = json.load(open(HITS, encoding="utf-8"))
by_file = {}
for h in hits:
    by_file.setdefault(h["file"], []).append(h)


def pad4(n):
    return (4 - n % 4) % 4


def externals(raw, info):
    p = info["table_off"] + len(info["objs"]) * 20
    n = struct.unpack("<i", raw[p:p + 4])[0]; p += 4
    exts = []
    for _ in range(n):
        e = raw.index(b"\0", p); p = e + 1
        p += 20
        e = raw.index(b"\0", p)
        exts.append(raw[p:e].decode()); p = e + 1
    return exts


ok = True
for f, hlist in sorted(by_file.items()):
    new = open(os.path.join(OUT, f), "rb").read()
    old = open(os.path.join(DATA, f), "rb").read()
    ni, oi = P.parse_sf(new), P.parse_sf(old)
    exts = externals(new, ni)
    f0 = exts.index("sharedassets0.assets") + 1
    nobj = {o["path_id"]: new[ni["data_off"] + o["byte_start"]:ni["data_off"] + o["byte_start"] + o["byte_size"]] for o in ni["objs"]}
    oobj = {o["path_id"]: old[oi["data_off"] + o["byte_start"]:oi["data_off"] + o["byte_start"] + o["byte_size"]] for o in oi["objs"]}
    missing = [h["pc_id"] for h in hlist if h["zh"] and h["zh"].encode() not in new]
    bad = []
    for h in hlist:
        pid, cid = h["obj"][0], h["obj"][1]
        if cid != 132:
            continue
        ob, ob0 = nobj[pid], oobj[pid]
        ln = struct.unpack("<i", ob[12:16])[0]
        expect = P.build_replacement(h["raw"], h["zh"])
        got = ob[16:16 + ln]
        new_mid = ob[16 + ln + pad4(ln):16 + ln + pad4(ln) + 20]
        oldln = struct.unpack("<i", ob0[12:16])[0]
        old_mid = ob0[16 + oldln + pad4(oldln):16 + oldln + pad4(oldln) + 20]
        fo = 16 + ln + pad4(ln) + 20
        pair = struct.unpack("<ii", ob[fo:fo + 8])
        tail_ok = ob[fo + 8:] == ob0[16 + oldln + pad4(oldln) + 28:]
        if got != expect:
            bad.append((h["pc_id"], "text"))
        elif new_mid != old_mid:
            bad.append((h["pc_id"], "mid"))
        elif pair != (f0, 769):
            bad.append((h["pc_id"], "font", pair))
        elif not tail_ok or len(ob) != fo + 30:
            bad.append((h["pc_id"], "tail"))
    print(f"{f}: hits {len(hlist)} missing_zh {len(missing)} bad {len(bad)} {bad[:3]}")
    ok = ok and not missing and not bad

# fonts
fnew = open(os.path.join(OUT, "sharedassets0.assets"), "rb").read()
fobj = open(os.path.join(DATA, "sharedassets0.assets"), "rb").read()
ni, oi = P.parse_sf(fnew), P.parse_sf(fobj)
chars = set()
for h in hits:
    if h["zh"]:
        chars |= set(h["zh"])
print("需要字符数", len(chars))
for pid in (769, 770, 771):
    o = next(x for x in ni["objs"] if x["path_id"] == pid)
    o0 = next(x for x in oi["objs"] if x["path_id"] == pid)
    ob = fnew[ni["data_off"] + o["byte_start"]:ni["data_off"] + o["byte_start"] + o["byte_size"]]
    ob0 = fobj[oi["data_off"] + o0["byte_start"]:oi["data_off"] + o0["byte_start"] + o0["byte_size"]]
    len_off, ln, ttf_off = P.find_embedded_ttf(ob)
    ttf = ob[ttf_off:ttf_off + ln]
    font = TTFont(io.BytesIO(ttf))
    cmap = font.getBestCmap()
    miss = [c for c in chars if ord(c) not in cmap]
    tail_new = ob[ttf_off + ln:]
    ln0, ln0v, ttf_off0 = P.find_embedded_ttf(ob0)
    tail_old = ob0[ttf_off0 + ln0v:]
    print(f"font {pid}: {ln}B glyphs {len(cmap)} family {font['name'].getDebugName(1)!r} "
          f"missing {len(miss)} tail_equal {tail_new == tail_old} size {len(ob)}")
    ok = ok and not miss and ln == 815348 and tail_new == tail_old

print("VERIFY", "PASS" if ok else "FAIL")
