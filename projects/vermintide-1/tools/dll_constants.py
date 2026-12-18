import struct, sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.dll"
d = open(p,'rb').read()
for val, label in [(6840,"width"),(4536,"height"),(36,"cell"),(190,"cols"),(126,"rows"),(23940,"cells")]:
    pat = struct.pack('<I', val)
    idx = [m.start() for m in re.finditer(re.escape(pat), d)]
    print(f"{label} {val}: {len(idx)} hits {[hex(i) for i in idx[:6]]}")
print("--- ascii strings matching d3d/texture/font ---")
seen=set()
for s in re.findall(rb'[\x20-\x7e]{4,}', d):
    t=s.decode('latin1')
    if t in seen: continue
    seen.add(t)
    if re.search(r'(Texture|Shader|Font|glyph|Glyph|Draw|Sprite|Quad|Sprite|Map\(|UpdateSubresource|Present|SwapChain|CreateDevice|gw_|hell|material|Material)', t):
        print("  ", t[:100])
