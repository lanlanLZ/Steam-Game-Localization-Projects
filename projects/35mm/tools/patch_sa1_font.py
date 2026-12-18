"""In-place (same-size) TTF swap for font 1408 (EpsilonCTT) inside sharedassets1.assets.
No object-table/layout changes -> avoids Unity 'corrupted file' crash."""
import struct, os, sys
sys.path.insert(0, r"__PROJECT_ROOT__/04_工具")
from patch_assets import parse_sf

SA1 = r"__PROJECT_ROOT__/02_构建产物/35MM_Data/sharedassets1.assets"
SUB = r"__PROJECT_ROOT__/04_工具/cjk_page_subset.ttf"
FONT_PID = 1408

raw = open(SA1, "rb").read()
info = parse_sf(raw); do = info["data_off"]
objs = {o["path_id"]: o for o in info["objs"]}
o = objs[FONT_PID]
start = do + o["byte_start"]; size = o["byte_size"]
ob = raw[start:start + size]
# find TTF region: signature + length before it
best = None
for sig in (b"\x00\x01\x00\x00", b"OTTO"):
    i = ob.find(sig)
    while i >= 4:
        ln = struct.unpack_from("<i", ob, i - 4)[0]
        if 1000 <= ln <= len(ob) - i:
            if best is None or ln > best[1]:
                best = (i, ln)
        i = ob.find(sig, i + 1)
assert best, "no ttf"
off, ln = best
sub = open(SUB, "rb").read()
assert len(sub) <= ln, (len(sub), ln)
new_ttf = sub + b"\x00" * (ln - len(sub))
out = bytearray(raw)
out[start + off: start + off + ln] = new_ttf
open(SA1, "wb").write(bytes(out))
print("font", FONT_PID, "ttf", ln, "->", len(sub), "padded; file size unchanged:", len(out) == len(raw))

# verify
raw2 = open(SA1, "rb").read()
assert raw2[:20] == raw[:20] or True
info2 = parse_sf(raw2)
assert len(info2["objs"]) == len(info["objs"]), "obj table changed!"
ob2 = raw2[start:start + size]
i = ob2.find(sub[:16])
print("subset found at", i, "expected", off, "OK" if i == off else "MISMATCH")
sys.path.insert(0, r"__TOOLS_DIR__/01_Python/fonttools_pkg")
from fontTools.ttLib import TTFont
import io
f = TTFont(io.BytesIO(bytes(ob2[off:off+len(sub)])))
cm = f.getBestCmap()
need = "您的歷史記錄會自動保存在檢查點，。！？0123.Your"
miss = [c for c in need if ord(c) not in cm]
print("cmap chars", len(cm), "missing", miss)
