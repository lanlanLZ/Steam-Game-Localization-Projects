"""v3 patcher for 35MM PC (Unity 4.6.5f1, SerializedFile v9).

Fixes: Unity serializes strings as int32 length + UTF-8 bytes + padding to 4 bytes.
v1/v2 forgot the padding for class-102/114 objects -> following fields were shifted
by 1..3 bytes, corrupting MonoBehaviour data (crash in Behaviour::Transfer).

Modes:
  full    : replace EN->official CHT strings + redirect class-132 font PPtrs to
            sharedassets0:769 (patched with CJK subset) + patch fonts 769/770/771
  strings : strings only (no font PPtr redirect, no font data change) -- bisect
  fonts   : fonts 769/770/771 only (no string changes)                    -- bisect
"""
import json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_assets as P

DATA_DIR = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
HITS = r"__PROJECT_ROOT__\04_工具\en_hits2.json"
FONT = r"__PROJECT_ROOT__\04_工具\cjk_subset.ttf"
FONT_TARGET = 769
FONT_TARGET_FILE = "sharedassets0.assets"
FONT_PIDS = {769, 770, 771}


def pad4(n):
    return (4 - n % 4) % 4


def load_hits():
    hits = json.load(open(HITS, encoding="utf-8"))
    by_file = {}
    for h in hits:
        by_file.setdefault(h["file"], []).append(h)
    return by_file


def externals(raw, info):
    p = info["table_off"] + len(info["objs"]) * 20
    n = struct.unpack("<i", raw[p:p + 4])[0]; p += 4
    exts = []
    for _ in range(n):
        e = raw.index(b"\0", p); p = e + 1
        p += 20
        e = raw.index(b"\0", p)
        exts.append(raw[p:e].decode("utf-8", "replace")); p = e + 1
    return exts


def build_132(ob, new_text, pair, fs_scale=1.0):
    """Rebuild a class-132 text object: prefix, len, text, pad4, 20B mid, font PPtr, 22B tail.

    fs_scale > 1.0 also enlarges m_FontSize (stored at ob[-14:-10]) for normal
    dialogue/label text (fontSize <= 14).  The longer "document" text objects
    (fontSize 15) are left untouched so their fixed layout boxes keep fitting.
    """
    ln = struct.unpack("<i", ob[12:16])[0]
    mid = 16 + ln + pad4(ln)
    assert mid + 20 + 8 + 22 == len(ob), (mid, len(ob))
    out = bytearray(ob[:12] + struct.pack("<i", len(new_text)) + new_text + b"\0" * pad4(len(new_text)))
    out += ob[mid:mid + 20]
    out += struct.pack("<ii", pair[0], pair[1])
    out += ob[mid + 28:]
    if fs_scale != 1.0:
        fs = struct.unpack("<i", out[-14:-10])[0]
        if 0 < fs <= 14:
            struct.pack_into("<i", out, len(out) - 14, int(round(fs * fs_scale)))
    return bytes(out)


def patch_file(fname, hits, font_bytes, mode, out_dir, fs_scale=1.0):
    raw = open(os.path.join(DATA_DIR, fname), "rb").read()
    info = P.parse_sf(raw)
    data_off, objs = info["data_off"], info["objs"]
    meta = bytearray(raw[:data_off])
    obj_data = {o["path_id"]: raw[data_off + o["byte_start"]:data_off + o["byte_start"] + o["byte_size"]]
                for o in objs}
    by_path = {o["path_id"]: o for o in objs}
    exts = externals(raw, info)
    f0 = exts.index(FONT_TARGET_FILE) + 1 if FONT_TARGET_FILE in exts else None

    mods = {}
    for h in hits:
        pid, cid = h["obj"][0], h["obj"][1]
        if pid not in by_path:
            print("  !! pathID not found", pid); continue
        o = by_path[pid]
        ob = obj_data[pid]
        new_text = P.build_replacement(h["raw"], h["zh"])
        if cid == 132:
            if f0 is None:
                print("  !! no sharedassets0 in externals", fname); continue
            ln = struct.unpack("<i", ob[12:16])[0]
            fo = 16 + ln + pad4(ln) + 20
            old_pair = struct.unpack("<ii", ob[fo:fo + 8])
            pair = (f0, FONT_TARGET) if mode == "full" else old_pair
            mods[pid] = ("built", build_132(ob, new_text, pair, fs_scale))
        else:
            local = h["off"] - (data_off + o["byte_start"])
            old_len = struct.unpack("<i", ob[local - 4:local])[0]
            if old_len != h["length"]:
                print("  !! length mismatch", h["pc_id"], pid); continue
            start = local - 4
            end = local + h["length"] + pad4(h["length"])   # include original alignment bytes
            blob = struct.pack("<i", len(new_text)) + new_text + b"\0" * pad4(len(new_text))
            mods.setdefault(pid, [])
            mods[pid].append((start, end, blob))

    if font_bytes is not None:
        for o in objs:
            if o["class_id"] != 128 or o["path_id"] not in FONT_PIDS:
                continue
            ob = obj_data[o["path_id"]]
            found = P.find_embedded_ttf(ob)
            if not found:
                continue
            len_off, old_len, ttf_off = found
            mods.setdefault(o["path_id"], [])
            mods[o["path_id"]].append((len_off, ttf_off + old_len,
                                       struct.pack("<i", len(font_bytes)) + font_bytes))
            print("  font pathID", o["path_id"], old_len, "->", len(font_bytes))

    new_data = bytearray()
    new_pos, new_sizes = {}, {}
    for o in sorted(objs, key=lambda x: x["byte_start"]):
        m = mods.get(o["path_id"])
        ob = obj_data[o["path_id"]]
        if m:
            if isinstance(m, tuple) and m[0] == "built":
                ob = m[1]
            else:
                ob = P.apply_string_mods(ob, m)
        pad = (-len(new_data)) % 8
        if pad:
            new_data += b"\0" * pad
        new_pos[o["path_id"]] = len(new_data)
        new_sizes[o["path_id"]] = len(ob)
        new_data += ob

    for o in objs:
        e = info["table_off"] + o["idx"] * 20
        struct.pack_into("<I", meta, e + 4, new_pos[o["path_id"]])
        struct.pack_into("<I", meta, e + 8, new_sizes[o["path_id"]])
    struct.pack_into(">I", meta, 4, data_off + len(new_data))

    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, fname)
    with open(out, "wb") as f:
        f.write(bytes(meta)); f.write(bytes(new_data))
    print(f"  wrote {fname} {len(meta) + len(new_data)} (orig {len(raw)})")
    return out


def verify(fname, out_dir):
    raw = open(os.path.join(out_dir, fname), "rb").read()
    info = P.parse_sf(raw)
    starts = sorted((o["byte_start"], o["byte_size"]) for o in info["objs"])
    prev = 0
    for s, sz in starts:
        assert s >= prev, ("overlap", fname)
        prev = s + sz
    assert info["file_size"] == len(raw), (info["file_size"], len(raw))
    assert info["data_off"] + prev <= len(raw)
    print(f"  verify {fname} ok objs {len(info['objs'])} size {len(raw)}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    fs_scale = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    out_dir = {"full": r"__WORKSPACE__\patch_out\35MM_Data",
               "strings": r"__WORKSPACE__\patch_out_strings\35MM_Data",
               "fonts": r"__WORKSPACE__\patch_out_fonts\35MM_Data"}[mode]
    if fs_scale != 1.0:
        out_dir = out_dir.replace("patch_out", "patch_out_fs%d" % int(round(fs_scale * 100)), 1)
    print("MODE", mode, "fs_scale", fs_scale, "->", out_dir)
    hits = load_hits()
    font_bytes = open(FONT, "rb").read()
    if mode in ("full", "strings"):
        for fname in sorted(hits):
            print("== strings", fname)
            patch_file(fname, hits[fname], None, mode, out_dir, fs_scale)
            verify(fname, out_dir)
    if mode in ("full", "fonts"):
        print("== fonts sharedassets0.assets")
        patch_file("sharedassets0.assets", [], font_bytes, mode, out_dir)
        verify("sharedassets0.assets", out_dir)


if __name__ == "__main__":
    sys.exit(main())
