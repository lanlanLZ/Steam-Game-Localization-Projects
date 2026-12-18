import json, struct, os

PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
files = json.load(open(r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\files.json", encoding="utf-8"))
d = open(PAK, 'rb').read()
ENC_OFF = 9623279

targets = [
    "Engine/Content/Slate/Fonts/DroidSansFallback.ttf",
    "Engine/Content/EngineFonts/Faces/DroidSansFallback.ufont",
    "SnowBot/Content/Game/Menu/Fonts/Inter-Regular.ufont",
    "SnowBot/Content/Game/Menu/Fonts/Inter-Light.ufont",
    "SnowBot/Content/Game/Menu/Fonts/Angst-Normal.ufont",
    "SnowBot/Content/Localization/Game/en/Game.locres",
]

for name in targets:
    eo = files.get(name)
    if eo is None:
        print("MISSING", name)
        continue
    rec = struct.unpack_from("<IIII", d, ENC_OFF + eo)
    flags, off, a, b = rec
    compressed = (flags & 0x40) != 0
    size, unc = (b, a) if compressed else (a, a)
    head = d[off:off + 8].hex() if off < len(d) else ''
    print(f"{name}\n  enc={eo} flags={flags:08X} comp={compressed} off={hex(off)} size={size} unc={unc} head={head}")
