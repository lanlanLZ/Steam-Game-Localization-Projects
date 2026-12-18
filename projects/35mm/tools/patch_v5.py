"""v5 patch builder: original assets (backup) + translated strings (old + new) + CJK font + menu atlas."""
import json
import os
import re
import shutil
import struct
import sys

from PIL import ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_assets as P
import patch_assets2 as P2

BASE = r"__PROJECT_ROOT__/01_原版备份/35MM_Data"
OUT = r"__PROJECT_ROOT__/02_构建产物/35MM_Data"
FONT = r"__PROJECT_ROOT__/04_工具/cjk_subset.ttf"
FS_SCALE = 1.6
ARIAL_ORIG = r"__PROJECT_ROOT__/03_素材与数据/ns_fonts/resources_275a2e0.ttf"
_AR15 = ImageFont.truetype(ARIAL_ORIG, 15)
_ZH26 = ImageFont.truetype(FONT, 26)
_ZH_FONTS = {26: _ZH26}
BREAK_AFTER = "，。！？；：、…—）」』》】 \t"


def _split_lines(s):
    s = s.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\r", "\n")
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    return [ln for ln in s.split("\n")]


def _wrap_line(line, max_px):
    out, cur = [], ""
    for ch in line:
        if _ZH26.getlength(cur + ch) > max_px and cur:
            cut = max((i for i in range(len(cur) - 1, max(0, len(cur) - 10), -1) if cur[i] in BREAK_AFTER), default=-1)
            if cut >= 0:
                out.append(cur[:cut + 1]); cur = cur[cut + 1:]
            else:
                out.append(cur); cur = ""
        cur += ch
    if cur:
        out.append(cur)
    return out


def _zh_font(size):
    if size not in _ZH_FONTS:
        _ZH_FONTS[size] = ImageFont.truetype(FONT, size)
    return _ZH_FONTS[size]


def _wrap_line_sized(line, max_px, zh_size):
    font = _zh_font(zh_size)
    out, cur = [], ""
    for ch in line:
        if font.getlength(cur + ch) > max_px and cur:
            out.append(cur); cur = ""
        cur += ch
    if cur:
        out.append(cur)
    return out


def wrap_doc(orig_en, zh, zh_size=26):
    """Wrap translated document text so each line keeps the width of the original English layout."""
    lines = _split_lines(orig_en)
    width = max((_AR15.getlength(ln) for ln in lines if ln), default=0)
    width = max(width * 1.02, 200)
    out = []
    for ln in _split_lines(zh):
        out.extend(_wrap_line_sized(ln, width, zh_size))
    fixed = []
    for ln in out:
        ln = ln.strip()
        ln = re.sub(r"\s+([，。！？；：、）」』》】])", r"\1", ln)
        if ln:
            fixed.append(ln)
    return "\n".join(fixed)



# level0 door-code GUITexts: make the random 4-digit code stand out (bright red + bold)
TWEAKS = {}


def apply_tweak(fname, pid, ob):
    specs = TWEAKS.get(fname, {}).get(pid)
    if not specs:
        return ob
    b = bytearray(ob)
    for spec in specs:
        kind = spec[0]
        if kind == "color":
            _, loc, val = spec
            struct.pack_into("<I", b, len(b) + loc[0], val & 0xFFFFFFFF)
        elif kind == "style":
            _, loc, val = spec
            struct.pack_into("<i", b, len(b) + loc[0], val)
        elif kind == "gui_off_y":
            _, dy, setabs = spec
            ln = struct.unpack_from("<i", b, 12)[0]
            f0 = 16 + ln + ((4 - ln % 4) % 4)
            cur = struct.unpack_from("<f", b, f0 + 8)[0]
            newv = float(setabs) if setabs is not None else cur + float(dy)
            struct.pack_into("<f", b, f0 + 8, newv)
    return bytes(b)


CODE_LETTER_MARK = "Dima, I've got"
CODE_GUI_Y = 102.3   # GUI y of the runtime 4-digit door-code GUIText (level0 pid 28591/27994)


def _reserve_code_line(lines, center_y):
    """Insert two blank lines so the runtime-written door code lands in a clear band."""
    n = len(lines)
    best_b, best_score = n, -1.0
    for b in range(n + 1):
        score = 0.0
        for lh in (26.0, 28.0, 30.0, 32.0):
            top = center_y - (n + 2) * lh / 2.0
            lo = top + b * lh
            hi = lo + 2 * lh
            score += 1.0 if lo <= CODE_GUI_Y <= hi else 0.0
        if score > best_score:
            best_score, best_b = score, b
    b = best_b
    return lines[:b] + ["\u3000", "\u3000"] + lines[b:]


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


def build_114(ob, hit_off, new_text, pair):
    """EasyFontTextMesh-like component: replace text at hit offset, redirect font PPtr right after it."""
    loc = hit_off
    ln = struct.unpack_from("<i", ob, loc - 4)[0]
    old_end = loc - 4 + 4 + ln + pad4(ln)
    t = new_text.encode("utf-8")
    blob = struct.pack("<i", len(t)) + t + b"\x00" * pad4(len(t))
    tail = ob[old_end:]
    out = bytearray(ob[:loc - 4] + blob + tail)
    new_end = loc - 4 + 4 + len(t) + pad4(len(t))
    if new_end + 8 <= len(out):
        fid, pid2 = struct.unpack_from("<ii", out, new_end)
        known = {769, 770, 771, 1408, 1409, 1410, 247, 10102}
        if pid2 in known and 0 < fid < 40:
            struct.pack_into("<ii", out, new_end, *pair)
    return bytes(out)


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



def build_go_map(raw, info):
    """map component path_id -> GameObject name for class-1 objects in this file."""
    do = info["data_off"]
    m = {}
    for o in info["objs"]:
        if o["class_id"] != 1:
            continue
        a = do + o["byte_start"]
        ob = raw[a:a + o["byte_size"]]
        try:
            n = struct.unpack_from("<i", ob, 0)[0]
        except struct.error:
            continue
        off = 4 + n * 12
        if off + 8 > len(ob):
            continue
        ln = struct.unpack_from("<i", ob, off + 4)[0]
        if ln <= 0 or ln > 200:
            continue
        name = ob[off + 8:off + 8 + ln].decode("utf-8", "ignore")
        for k in range(n):
            try:
                cid, fid, pid = struct.unpack_from("<iii", ob, 4 + k * 12)
            except struct.error:
                break
            m[pid] = name
    return m


def fs_policy(fname, raw, info, mods, go_map):
    """Without the runtime font-size override, set serialized GUIText sizes:
       non mail-page text -> 26px (subtitle-like), mail pages keep original (vanilla layout)."""
    do = info["data_off"]
    for o in info["objs"]:
        if o["class_id"] != 132:
            continue
        pid = o["path_id"]
        ob = mods.get(pid)
        if ob is None:
            a = do + o["byte_start"]
            ob = raw[a:a + o["byte_size"]]
        if len(ob) < 70:
            continue
        try:
            ln = struct.unpack_from("<i", ob, 12)[0]
        except struct.error:
            continue
        if ln < 0 or ln > 20000:
            continue
        f0 = 16 + ln + pad4(ln)
        if f0 + 50 != len(ob):
            continue
        fs = struct.unpack_from("<i", ob, len(ob) - 14)[0]
        if not (0 < fs <= 30):
            continue
        name = go_map.get(pid, "")
        target = fs if name.startswith("Mail_") else 26
        if target == fs:
            continue
        buf = bytearray(ob)
        struct.pack_into("<i", buf, len(buf) - 14, target)
        mods[pid] = bytes(buf)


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
            ob = apply_tweak(fname, pid, ob)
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
    # pc_ids to leave in original English (door-code letter: its code line is filled at runtime
    # by the game and overlapping Chinese hid the digits -> keep vanilla layout)
    SKIP_PC_IDS = set()
    before = len(hits)
    hits = [h for h in hits if h["pc_id"] not in SKIP_PC_IDS]
    print("skipped", before - len(hits), "hits for pc_ids", sorted(SKIP_PC_IDS))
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
        go_map = build_go_map(raw, info)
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
                zh = hs[0]["zh"]
                fs, style = struct.unpack_from("<ii", ob, len(ob) - 14)
                if fs == 15 and style == 2:
                    orig = ob[16:16 + struct.unpack_from("<i", ob, 12)[0]].decode("utf-8", "ignore")
                    is_mail = go_map.get(pid, "").startswith("Mail_")
                    zh = wrap_doc(orig, zh, 15 if is_mail else 26)
                mods[pid] = build_132(ob, zh, (f0, FONT_TARGET), 1.0)
            elif cid == 102:
                pair_orig = struct.unpack_from("<ii", ob, len(ob) - 12)
                if pair_orig[1] == 1408:
                    mods[pid] = build_102(ob, hs[0]["zh"], pair_orig)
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
        fs_policy(fname, raw, info, mods, go_map)
        out_path, size = rebuild(fname, mods, font_bytes if fname == FONT_FILE else None)
        done[fname] = size
        print("patched", fname, "->", size, "objs", len(mods))
    json.dump(done, open(r"__PROJECT_ROOT__/04_工具/v5_files.json", "w"), indent=1)


if __name__ == "__main__":
    main()
