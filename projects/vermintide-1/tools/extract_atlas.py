import io, os, struct, zipfile, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r"__USER_HOME__\Downloads\Warhammer.End.Times.Vermintide.ALI213.CHS.V.1.0-ALI213\Warhammer.End.Times.Vermintide.ALI213.CHS.V.1.0-ALI213.exe"
d = open(p,'rb').read()
i = d.find(b'PK\x03\x04', 0x1000)
z = zipfile.ZipFile(io.BytesIO(d[i:]))
out = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas"
os.makedirs(out, exist_ok=True)
for n in ["chs/binaries/ALI213/ali213.d02","chs/binaries/ALI213/ali213.d12","chs/binaries/ALI213/ali213.dll"]:
    data = z.read(n)
    fn = os.path.join(out, os.path.basename(n))
    open(fn,'wb').write(data)
    print("wrote", fn, len(data))

# parse TGA header
t = open(os.path.join(out,"ali213.d02"),'rb').read()
idlen, cmap, imgtype = t[0], t[1], t[2]
cmap_first, cmap_len, cmap_bits = struct.unpack_from('<HHB', t, 3)
x0,y0,w,h,bpp,desc = struct.unpack_from('<HHHHBB', t, 8)
print(f"TGA idlen={idlen} cmap={cmap} type={imgtype} x0={x0} y0={y0} w={w} h={h} bpp={bpp} desc={desc:#x}")
print("pixel data bytes:", w*h*bpp//8, "file data bytes:", len(t)-18-26)
print("footer:", t[-26:])
