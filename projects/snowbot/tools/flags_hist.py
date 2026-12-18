import json, struct
from collections import Counter

PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
files = json.load(open(r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\files.json", encoding="utf-8"))
d = open(PAK, 'rb').read()
ENC = 9623279

sets = {}
for name, eo in files.items():
    flags, off, a, b = struct.unpack_from("<IIII", d, ENC + eo)
    comp = (flags & 0x40) != 0
    sets.setdefault((comp, flags), 0)
    sets[(comp, flags)] += 1

for k, v in sorted(sets.items(), key=lambda x: -x[1])[:15]:
    print(k, v)
