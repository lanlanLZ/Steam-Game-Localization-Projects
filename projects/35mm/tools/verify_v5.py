"""Verify v5 output: translated strings present, fonts swapped, menu atlas patched."""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_assets as P
import patch_assets2 as P2

BASE = r"__PROJECT_ROOT__/01_原版备份/35MM_Data"
OUT = r"__PROJECT_ROOT__/02_构建产物/35MM_Data"
FONT_LEN = len(open(r"__PROJECT_ROOT__/04_工具/cjk_subset.ttf", "rb").read())


def normalize(h):
    o = h["obj"]
    if o[0] > 1_000_000:
        a, b, pid, cid, tid = o
    else:
        pid, cid, tid, a, b = o
    return dict(pc_id=h["pc_id"], pid=pid, cid=cid, a=a, b=b, off=h["off"],
                zh=h["zh"], raw=h["raw"], file=h["file"])


def main():
    en = json.load(open(r"__PROJECT_ROOT__/04_工具/en_hits2.json", encoding="utf-8"))
    rest = json.load(open(r"__PROJECT_ROOT__/04_工具/rest_hits.json", encoding="utf-8"))
    hits = [normalize(h) for h in en] + [normalize(h) for h in rest if normalize(h)["cid"] != 1]
    by_file = {}
    for h in hits:
        by_file.setdefault(h["file"], []).append(h)
    bad = 0
    for fname, fhits in sorted(by_file.items()):
        raw = open(os.path.join(OUT, fname), "rb").read()
        info = P.parse_sf(raw)
        do = info["data_off"]
        exts = P2.externals(raw, info)
        f0 = exts.index("sharedassets0.assets") + 1
        objs = {o["path_id"]: o for o in info["objs"]}
        for pid, hs in {h["pid"]: None for h in fhits}.items():
            o = objs[pid]
            ob = raw[do + o["byte_start"]:do + o["byte_start"] + o["byte_size"]]
            zh = hs_zh = [h["zh"] for h in fhits if h["pid"] == pid][0]
            if zh.encode("utf-8") not in ob:
                print("MISSING ZH", fname, pid, o["class_id"], repr(zh[:40]))
                bad += 1
                continue
            if o["class_id"] == 132:
                t = zh.encode("utf-8")
                mid = 16 + len(t) + P2.pad4(len(t))
                pair = struct.unpack_from("<ii", ob, mid + 20)
                if pair != (f0, 769):
                    print("BAD FONT132", fname, pid, pair, "want", (f0, 769))
                    bad += 1
            elif o["class_id"] == 102:
                pair = struct.unpack_from("<ii", ob, len(ob) - 12)
                if pair != (f0, 769):
                    print("BAD FONT102", fname, pid, pair, "want", (f0, 769))
                    bad += 1
    # fonts
    raw = open(os.path.join(OUT, "sharedassets0.assets"), "rb").read()
    info = P.parse_sf(raw)
    do = info["data_off"]
    for o in info["objs"]:
        if o["path_id"] in (769, 770, 771):
            ob = raw[do + o["byte_start"]:do + o["byte_start"] + o["byte_size"]]
            i = ob.find(b"\x00\x01\x00\x00")
            ln = struct.unpack_from("<i", ob, i - 4)[0]
            print("font", o["path_id"], "ttf_len", ln, "expected", FONT_LEN, "obj", o["byte_size"])
            if ln != FONT_LEN:
                bad += 1
    # menu atlas: object bytes must differ from original inside data region but same size
    orig = open(r"__STEAM_DIR__/steamapps/common/35MM/35MM_Data/sharedassets1.assets", "rb").read()
    new = open(os.path.join(OUT, "sharedassets1.assets"), "rb").read()
    print("sharedassets1 size", len(new), "orig", len(orig))
    if len(new) != len(orig):
        bad += 1
    info = P.parse_sf(new)
    oi = {o["path_id"]: o for o in info["objs"]}
    o = oi[536]
    do = info["data_off"]
    a = do + o["byte_start"]
    same = new[a:a + 200] == orig[a:a + 200]
    print("atlas obj 536 size", o["byte_size"], "header same:", same, "(expected True for header)")
    # texture data tail differs
    diff = sum(1 for x, y in zip(new[a + o["byte_size"] - 2097152:a + o["byte_size"]:997], orig[a + o["byte_size"] - 2097152:a + o["byte_size"]:997]) if x != y)
    print("tail sampled bytes differing:", diff, "/", 2097152 // 997 + 1)
    print("BAD", bad)


if __name__ == "__main__":
    main()
