"""Rewrite Unity 4.6.5f1 SerializedFile (version 9) assets for 35MM:
   - replace length-prefixed UTF-8 strings inside objects (EN -> official Traditional Chinese)
   - replace embedded TTF font data (m_FontData) with a CJK subset font
Rebuilds the object data area (8-byte aligned, original byte_start order) and updates
the object table + header file size. Metadata size stays unchanged.
"""
import json, os, struct, sys, hashlib

DATA_DIR = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
OUT_DIR = r"__WORKSPACE__\patch_out\35MM_Data"
HITS = r"__PROJECT_ROOT__\04_工具\en_hits2.json"
FONT = r"__PROJECT_ROOT__\04_工具\cjk_subset.ttf"

FONT_FILES = ["sharedassets0.assets"]
# which level files get string replacement (from en_hits2.json)
def load_hits():
    with open(HITS, encoding="utf-8") as f:
        hits = json.load(f)
    by_file = {}
    for h in hits:
        by_file.setdefault(h["file"], []).append(h)
    return by_file


def u32be(b, o):
    return struct.unpack(">I", b[o:o+4])[0]


def parse_sf(raw):
    meta_size, file_size, version, data_off = struct.unpack(">IIII", raw[:16])
    assert version == 9, version
    p = 20
    assert raw[16] == 0  # little endian
    def cstr(off):
        end = raw.index(b"\0", off)
        return raw[off:end].decode("utf-8", "replace"), end + 1
    uv, p = cstr(p)
    target = struct.unpack("<i", raw[p:p+4])[0]; p += 4
    type_count = struct.unpack("<i", raw[p:p+4])[0]; p += 4
    types = []
    for _ in range(type_count):
        types.append(struct.unpack("<i", raw[p:p+4])[0]); p += 4
    big_id = struct.unpack("<i", raw[p:p+4])[0]; p += 4
    object_count = struct.unpack("<i", raw[p:p+4])[0]; p += 4
    table_off = p
    objs = []
    for i in range(object_count):
        e = table_off + i * 20
        path_id, byte_start, byte_size, type_id = struct.unpack("<iIII", raw[e:e+16])
        class_id, is_destroyed = struct.unpack("<HH", raw[e+16:e+20])
        objs.append(dict(idx=i, path_id=path_id, byte_start=byte_start, byte_size=byte_size,
                         type_id=type_id, class_id=class_id))
    return dict(meta_size=meta_size, file_size=file_size, data_off=data_off, table_off=table_off,
                objs=objs, unity_version=uv)


def apply_string_mods(obj_bytes, mods):
    """mods: list of (local_start, local_end, new_bytes) absolute within obj; apply desc."""
    data = obj_bytes
    for start, end, new in sorted(mods, key=lambda m: m[0], reverse=True):
        data = data[:start] + new + data[end:]
    return data


def find_embedded_ttf(obj_bytes):
    """Return (length_field_off, ttf_len, ttf_off) of best embedded font, or None."""
    best = None
    for sig in (b"\x00\x01\x00\x00", b"OTTO"):
        pos = obj_bytes.find(sig)
        while pos >= 4:
            ln = struct.unpack("<i", obj_bytes[pos-4:pos])[0]
            if 1000 < ln <= len(obj_bytes) - pos:
                if best is None or ln > best[1]:
                    best = (pos - 4, ln, pos)
            pos = obj_bytes.find(sig, pos + 1)
    return best


def patch_file(fname, hits, font_bytes=None):
    src = os.path.join(DATA_DIR, fname)
    with open(src, "rb") as f:
        raw = f.read()
    info = parse_sf(raw)
    data_off = info["data_off"]
    objs = info["objs"]
    meta = bytearray(raw[:data_off])  # header(20) + metadata + padding
    meta_size = info["meta_size"]

    # map object data
    obj_data = {}
    for o in objs:
        start = data_off + o["byte_start"]
        obj_data[o["path_id"]] = raw[start:start + o["byte_size"]]

    # ---- string replacements
    mods = {}
    by_path = {o["path_id"]: o for o in objs}
    abs_by_path = {}
    for h in hits:
        pid, cid, tid, s, e = h["obj"]
        if pid not in by_path:
            print("  !! pathID", pid, "not found in table")
            continue
        o = by_path[pid]
        obj_abs = data_off + o["byte_start"]
        local = h["off"] - obj_abs  # points at string start (length field is at local-4)
        if local < 4 or local + h["length"] > o["byte_size"]:
            print("  !! hit out of object bounds", h["pc_id"], pid)
            continue
        if struct.unpack("<i", obj_data[pid][local-4:local])[0] != h["length"]:
            print("  !! length field mismatch", h["pc_id"], pid, local)
            continue
        new_text = build_replacement(h["raw"], h["zh"])
        new_bytes = struct.pack("<i", len(new_text)) + new_text
        mods.setdefault(pid, []).append((local - 4, local + h["length"], new_bytes))

    # ---- font replacement
    if font_bytes is not None:
        for pid, ob in by_path.items():
            if ob["class_id"] != 128:
                continue
            found = find_embedded_ttf(obj_data[pid])
            if not found:
                print("  !! no embedded ttf in font pathID", pid)
                continue
            len_off, old_len, ttf_off = found
            new_bytes = struct.pack("<i", len(font_bytes)) + font_bytes
            mods.setdefault(pid, []).append((len_off, ttf_off + old_len, new_bytes))
            print("  font pathID", pid, "ttf_len", old_len, "->", len(font_bytes))

    # ---- rebuild data area
    new_data = bytearray()
    new_pos = {}
    for o in sorted(objs, key=lambda x: x["byte_start"]):
        ob = obj_data[o["path_id"]]
        if o["path_id"] in mods:
            ob = apply_string_mods(ob, mods[o["path_id"]])
        pad = (-len(new_data)) % 8
        if pad:
            new_data += b"\0" * pad
        new_pos[o["path_id"]] = len(new_data)
        new_size = len(ob)
        new_data += ob

    # ---- patch metadata object table
    table_off = info["table_off"]
    for o in objs:
        e = table_off + o["idx"] * 20
        struct.pack_into("<I", meta, e + 4, new_pos[o["path_id"]])
        struct.pack_into("<I", meta, e + 8, len(obj_data[o["path_id"]]) if o["path_id"] not in mods
                         else len(apply_string_mods(obj_data[o["path_id"]], mods[o["path_id"]])))
        # (recomputed below cleanly)
    # recompute sizes cleanly (same order as rebuild)
    new_sizes = {}
    for o in sorted(objs, key=lambda x: x["byte_start"]):
        ob = obj_data[o["path_id"]]
        if o["path_id"] in mods:
            ob = apply_string_mods(ob, mods[o["path_id"]])
        new_sizes[o["path_id"]] = len(ob)
    for o in objs:
        e = table_off + o["idx"] * 20
        struct.pack_into("<I", meta, e + 4, new_pos[o["path_id"]])
        struct.pack_into("<I", meta, e + 8, new_sizes[o["path_id"]])

    new_size_total = data_off + len(new_data)
    struct.pack_into(">I", meta, 4, new_size_total)
    assert len(meta) == data_off

    out_path = os.path.join(OUT_DIR, fname)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(bytes(meta))
        f.write(bytes(new_data))
    print("  wrote", out_path, len(meta) + len(new_data), "bytes (orig %d)" % len(raw))
    return out_path


def build_replacement(raw_text, zh):
    """Preserve leading/trailing whitespace of the original string."""
    lead = ""
    for ch in raw_text:
        if ch in " \t":
            lead += ch
        else:
            break
    trail = ""
    for ch in reversed(raw_text):
        if ch in " \t\r\n":
            trail = ch + trail
        else:
            break
    new = zh
    if trail:
        if trail.endswith("\r\n") and not new.endswith("\r\n"):
            new += "\r\n"
        elif trail.endswith("\n") and not new.endswith("\n"):
            new += "\n"
        elif trail.endswith(" ") and not new.endswith(" "):
            new += " "
        # tab-only trailing: ignore (rare)
    if lead and not new.startswith(lead):
        new = lead + new
    return new.encode("utf-8")


def verify(fname):
    path = os.path.join(OUT_DIR, fname)
    with open(path, "rb") as f:
        raw = f.read()
    info = parse_sf(raw)
    total = sum(o["byte_size"] for o in info["objs"]) if False else 0
    # check data area consistency: no overlaps, sorted starts
    starts = sorted((o["byte_start"], o["byte_size"], o["path_id"]) for o in info["objs"])
    prev_end = 0
    for s, sz, pid in starts:
        assert s >= prev_end, ("overlap", fname, pid, s, prev_end)
        prev_end = s + sz
    assert info["data_off"] + prev_end <= len(raw), "data exceeds file"
    assert info["file_size"] == len(raw), (info["file_size"], len(raw))
    print("  verify", fname, "ok: objs", len(info["objs"]), "fileSize", len(raw))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    hits_by_file = load_hits()
    print("hits by file:", {k: len(v) for k, v in sorted(hits_by_file.items())})
    font_bytes = open(FONT, "rb").read()
    print("font subset bytes:", len(font_bytes))

    for fname in sorted(hits_by_file):
        print("== strings:", fname)
        patch_file(fname, hits_by_file[fname], None)
        verify(fname)
    for fname in FONT_FILES:
        print("== fonts:", fname)
        patch_file(fname, [], font_bytes)
        verify(fname)


if __name__ == "__main__":
    sys.exit(main())
