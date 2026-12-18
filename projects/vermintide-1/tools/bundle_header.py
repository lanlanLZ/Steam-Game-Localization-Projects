import struct, sys, os, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(__file__))
from find_font_in_menu import unpack  # reuse
g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
data, magic, total = unpack(os.path.join(g, "ec181385e7000cf1"))
print("len", len(data))
print("head 0x00-0x100:")
for off in range(0, 0x100, 16):
    print(f"  {off:04x}: {data[off:off+16].hex(' ')}")
# first nonzero after 0x40
i = 0x40
while i < len(data) and data[i] == 0: i += 1
print("first nonzero after 0x40:", hex(i), data[i:i+32].hex(' '))
# tail ascii
tail = data[-20000:]
strs = [(m.start()+len(data)-20000, m.group().decode('latin1')) for m in re.finditer(rb'[\x20-\x7e]{6,}', tail)]
print("tail strings:", len(strs))
for off,s in strs[:20]: print(f"   {off:#x} {s[:80]}")
