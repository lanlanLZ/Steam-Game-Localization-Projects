"""v5 patch builder: original assets (backup) + translated strings (old + new) + CJK font + menu atlas."""
import json
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_assets as P
import patch_assets2 as P2

BASE = r"__PROJECT_ROOT__/01_原版备份/35MM_Data"
OUT = r"__WORKSPACE__/patch_out_test2/35MM_Data"
FONT = r"__PROJECT_ROOT__/04_工具/cjk_subset.ttf"
ATLAS_SRC = r"__WORKSPACE__/patch_out_fs160/35MM_Data/sharedassets1.assets"
FS_SCALE = 26.0/14.0
FONT_FILE = "sharedassets0.assets"
FONT_PIDS = {769, 770, 771}
FONT_TARGET = 769


def pad4(n):
    return (4 - n % 4) % 4


def build_132(ob, new_text, pair, fs_scale=1.0):
    ln = struct.unpack_from("<i", ob, 12)[0]
    mid = 16 + ln + pad4(ln)
    assert mid + 50 == len(ob), (mid, len(ob))
    t = new_text.encode("utf-8")
    out = bytearray(ob[:12] + struct.pack("<i", len(t)) + t + b"\x00" * pad4(len(t)) + ob[mid:mid + 20] + struct.pack("<ii", *pair) + ob[mid + 28:])
    if fs_scale != 1.0:
        fs = struct.unpack_from("<i", out, len(out) - 14)[0]
        if 0 < fs <= 14:
            struct.pack_into("<i", out, len(out) - 14, int(round(fs * fs_scale)))
    return bytes(out)


def build_102(ob, new_text, pair):
    ln = struct.unpack_from("<i", ob, 8)[0]
    p = 12 + ln + pad4(ln)
    t = new_text.encode("utf-8")
    return (ob[:8] + struct.pack("<i", len(t)) + t + b"\x00" * pad4(len(t))
            + ob[p:-12] + struct.pack("<ii", *pair) + ob[-4:])


def find_ttf_region(ob):
    best = None
    for sig in (b"\x00\x01\x00\x00", b"OTTO"):
        i = ob.find(sig)
        while i >= 4:
            ln = struct.unpack_from("<i", ob, i - 4)[0]
            if 1000 <= ln <= len(ob) - i:
                if best is None or ln > best[1]:
                    best = (i, ln, i - 4)
            i = ob.find(sig, i + 1)
    return best


def rebuild(fname, mods, font_bytes=None):
    raw = open(os.path.join(BASE, fname), "rb").read()
    info = P.parse_sf(raw)
    do = info["data_off"]
    objs = {o["path_id"]: o for o in info["objs"]}
    new_objs = dict(mods)
    if font_bytes and fname == FONT_FILE:
        for pid in FONT_PIDS:
            if pid not in objs:
                continue
            o = objs[pid]
            ob = raw[do + o["byte_start"]:do + o["byte_start"] + o["byte_size"]]
            reg = find_ttf_region(ob)
            assert reg, pid
            off, ln, lenpos = reg
            new_objs[pid] = ob[:lenpos] + struct.pack("<i", len(font_bytes)) + font_bytes + ob[off + ln:]
    order = sorted(objs, key=lambda p: objs[p]["byte_start"])
    data = bytearray()
    starts, sizes = {}, {}
    for pid in order:
        ob = new_objs.get(pid)
        if ob is None:
            o = objs[pid]
            ob = raw[do + o["byte_start"]:do + o["byte_start"] + o["byte_size"]]
        while len(data) % 8:
            data.append(0)
        starts[pid] = len(data)
        sizes[pid] = len(ob)
        data += ob
    meta = bytearray(raw[:do])
    table_off = info["table_off"]
    for idx, o in enumerate(info["objs"]):
        pid = o["path_id"]
        struct.pack_into("<I", meta, table_off + idx * 20 + 4, starts[pid])
        struct.pack_into("<I", meta, table_off + idx * 20 + 8, sizes[pid])
    struct.pack_into(">I", meta, 4, do + len(data))
    out = bytes(meta) + bytes(data)
    os.makedirs(OUT, exist_ok=True)
    out_path = os.path.join(OUT, fname)
    open(out_path, "wb").write(out)
    chk = P.parse_sf(out)
    spans = sorted((chk["data_off"] + o["byte_start"], o["byte_size"]) for o in chk["objs"])
    prev = 0
    for s, n in spans:
        assert s >= prev, (fname, "overlap", s, prev)
        prev = s + n
    return out_path, len(out)


def normalize(h):
    o = h["obj"]
    if o[0] > 1_000_000:            # rest_hits: (a, b, path_id, class_id, type_id)
        a, b, pid, cid, tid = o
    else:                            # en_hits2: (path_id, class_id, type_id, a, b)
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
    font_bytes = open(FONT, "rb").read()
    done = {}
    all_files = sorted(set(by_file) | {FONT_FILE})
    for fname in all_files:
        fhits = by_file.get(fname, [])
        raw = open(os.path.join(BASE, fname), "rb").read()
        info = P.parse_sf(raw)
        do = info["data_off"]
        objs = {o["path_id"]: o for o in info["objs"]}
        exts = P2.externals(raw, info)
        f0 = exts.index("sharedassets0.assets") + 1 if "sharedassets0.assets" in exts else None
        groups = {}
        for h in fhits:
            groups.setdefault(h["pid"], []).append(h)
        mods = {}
        for pid, hs in groups.items():
            o = objs[pid]
            a = do + o["byte_start"]
            ob = raw[a:a + o["byte_size"]]
            cid = o["class_id"]
            if cid == 132:
                mods[pid] = build_132(ob, hs[0]["zh"], (f0, FONT_TARGET), FS_SCALE)
            elif cid == 102:
                mods[pid] = build_102(ob, hs[0]["zh"], (f0, FONT_TARGET))
            else:
                cur = ob
                for h in sorted(hs, key=lambda x: x["off"], reverse=True):
                    loc = h["off"] - a
                    ln = struct.unpack_from("<i", cur, loc - 4)[0]
                    t = h["zh"].encode("utf-8")
                    blob = struct.pack("<i", len(t)) + t + b"\x00" * pad4(len(t))
                    old = 4 + ln + pad4(ln)
                    cur = cur[:loc - 4] + blob + cur[loc - 4 + old:]
                mods[pid] = cur
        out_path, size = rebuild(fname, mods, font_bytes if fname == FONT_FILE else None)
        done[fname] = size
        print("patched", fname, "->", size, "objs", len(mods))
    # patch embedded fonts in sharedassets1 (EpsilonCTT / JakobTT) with CJK subset
    raws1 = open(os.path.join(BASE, "sharedassets1.assets"), "rb").read()
    infos1 = P.parse_sf(raws1)
    dos1 = infos1["data_off"]
    objs1 = {o["path_id"]: o for o in infos1["objs"]}
    font_mods = {}
    for pid in (1408, 1409):
        o = objs1[pid]
        ob = raws1[dos1 + o["byte_start"]:dos1 + o["byte_start"] + o["byte_size"]]
        reg = find_ttf_region(ob)
        if not reg:
            print("skip font", pid); continue
        off, ln, lenpos = reg
        font_mods[pid] = ob[:lenpos] + struct.pack("<i", len(font_bytes)) + font_bytes + ob[off + ln:]
        print("font", pid, ln, "->", len(font_bytes))
    if font_mods:
        tmp_out = OUT
        globals()["OUT"] = os.path.join(os.path.dirname(OUT), "_s1")
        rebuild("sharedassets1.assets", font_mods)
        globals()["OUT"] = tmp_out
        patched_s1 = os.path.join(os.path.dirname(OUT), "_s1", "sharedassets1.assets")
        # then overwrite its menu atlas region from ATLAS_SRC
        s1 = bytearray(open(patched_s1, "rb").read())
        atlas = open(ATLAS_SRC, "rb").read()
        ia = P.parse_sf(atlas); dao = ia["data_off"]
        oa = {o["path_id"]: o for o in ia["objs"]}
        o536 = oa[536]
        ab = atlas[dao + o536["byte_start"]: dao + o536["byte_start"] + o536["byte_size"]]
        ib = P.parse_sf(bytes(s1)); dbo = ib["data_off"]
        ob536 = {o["path_id"]: o for o in ib["objs"]}[536]
        pos = dbo + ob536["byte_start"] + ob536["byte_size"] - 2097152
        s1[pos:pos + 2097152] = ab[-2097152:]
        open(os.path.join(OUT, "sharedassets1.assets"), "wb").write(bytes(s1))
        print("sharedassets1: fonts + atlas done", len(s1))
    else:
        shutil.copyfile(ATLAS_SRC, os.path.join(OUT, "sharedassets1.assets"))
    done["sharedassets1.assets"] = os.path.getsize(os.path.join(OUT, "sharedassets1.assets"))
    print("atlas copied", done["sharedassets1.assets"])
    json.dump(done, open(r"__PROJECT_ROOT__/04_工具/v5_files.json", "w"), indent=1)


if __name__ == "__main__":
    main()
