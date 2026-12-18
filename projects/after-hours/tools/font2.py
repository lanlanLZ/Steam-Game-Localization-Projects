import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
def rdstr(fp, off):
    fp.seek(off); l=struct.unpack('<I',fp.read(4))[0]; return fp.read(l).decode('utf-8','replace')
base=3653632
f.seek(base); ln=struct.unpack('<I',f.read(8)[4:])[0]
cnt=struct.unpack('<I',f.read(4))[0]
ptrs=struct.unpack(f'<{cnt}I', f.read(4*cnt))
print("chunk len",ln,"fonts",cnt,"ptrs",[hex(x) for x in ptrs])
for fp_ in ptrs:
    f.seek(fp_)
    name_ptr, disp_ptr, size, bold, italic = struct.unpack('<IIIII', f.read(20))
    b = f.read(8)
    # print raw
    print(f"\nfont at {hex(fp_)}: name='{rdstr(f,name_ptr)}' disp='{rdstr(f,disp_ptr)}' size={size} bold={bold} italic={italic} rawhdr={b.hex()}")
    # try: rangeStart u16, charset u8, aa u8, rangeEnd u16
    rs, cs, aa, re_ = struct.unpack('<HBBH', b[:6])
    tex, sx, sy, nglyph = struct.unpack('<IffI', f.read(16))
    print(f"  rangeStart={rs} charset={cs} antialias={aa} rangeEnd={re_} texture=0x{tex:x} scale=({sx},{sy}) glyphs={nglyph}")
    gptr = f.tell()
    gptrs = struct.unpack(f'<{nglyph}I', f.read(4*nglyph)) if nglyph else ()
    chars=[]
    for gp in gptrs:
        f.seek(gp); ch, x, y, w, h, shift, off = struct.unpack('<IHHHHhh', f.read(16))
        chars.append(ch)
    print(f"  glyph chars: min=U+{min(chars):04X} max=U+{max(chars):04X} count={len(chars)} sample={[hex(c) for c in chars[:6]]}")
    f.seek(gptr + 4*nglyph)
