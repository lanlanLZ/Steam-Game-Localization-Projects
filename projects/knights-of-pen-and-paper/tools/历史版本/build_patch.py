import os, sys, shutil, struct, re
import UnityPy
from PIL import Image
from xml.etree import ElementTree as ET
from UnityPy.files.ObjectReader import ObjectReader
from UnityPy.export.Texture2DConverter import image_to_texture2d

GAME = r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
PRISTINE = r"__WORKSPACE__\backup"
PATCHOLD = r"__USER_HOME__\Downloads\patch\knightspp_Data"
WORK = r"__WORKSPACE__\build"
STAGE = os.path.join(WORK, "stage")
OUT = os.path.join(WORK, "new", "knightspp_Data")
FONT_ONLY = "--font-only" in sys.argv
VARIANT = os.environ.get("KOPP_VARIANT", "full")

TEX_ID = 900001
MAT_ID = 900002

def rd_uifont(raw, mo, pp):
    uv = struct.unpack_from('<4f', raw, mo + pp)
    f = mo + pp + 16
    size, base, w, h = struct.unpack_from('<4i', raw, f + 4)
    nl = struct.unpack_from('<i', raw, f + 20)[0]
    name = raw[f + 24:f + 24 + nl].decode()
    co = (f + 24 + nl + 3) & ~3
    n = struct.unpack_from('<i', raw, co)[0]
    gs = [struct.unpack_from('<8i', raw, co + 4 + 32 * i) for i in range(n)]
    return dict(uv=uv, size=size, base=base, w=w, h=h, name=name, glyphs=gs)

def old_ta_bytes(name):
    d = open(os.path.join(PATCHOLD, "resources.assets"), 'rb').read()
    i = d.find(name.encode())
    ln = struct.unpack_from('<i', d, i - 4)[0]
    o = (i + ln + 3) & ~3
    sl = struct.unpack_from('<i', d, o)[0]
    return d[o + 4:o + 4 + sl].decode('utf8')

def parse_entries(txt):
    root = ET.fromstring(txt)
    return [(e.get('name'), e.text or '') for e in root]

def main():
    os.makedirs(STAGE, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for f in ("resources.assets", "resources.assets.resS"):
        shutil.copy(os.path.join(PRISTINE, f), os.path.join(STAGE, f))

    # ---- 1. font sheet image
    big = Image.open(r"__WORKSPACE__\old_interface_exact.png").convert("RGBA")
    assert big.size == (2048, 4096), big.size
    sheet = big.crop((1024, 0, 2048, 4096))
    if VARIANT == "red":
        sheet = Image.new("RGBA", (1024, 4096), (255, 0, 0, 255))
    sheet.save(r"__WORKSPACE__\font_sheet.png")
    data, fmt = image_to_texture2d(sheet, 4, flip=True)
    assert fmt.value == 4 and len(data) == 1024 * 4096 * 4, (fmt, len(data))

    # ---- 2. append to resS (align 16)
    resS = os.path.join(STAGE, "resources.assets.resS")
    sz = os.path.getsize(resS)
    off = (sz + 15) // 16 * 16
    with open(resS, "ab") as f:
        f.write(b"\0" * (off - sz))
        f.write(data)
    print("font texture appended at", off, "size", len(data))

    # ---- 3. load assets
    env = UnityPy.load(os.path.join(STAGE, "resources.assets"))
    sf = env.file
    o70 = sf.objects[70]

    # ---- 4. new Texture2D
    tree = o70.read_typetree()
    tree['m_Name'] = 'MunroFont'
    tree['m_Width'] = 1024
    tree['m_Height'] = 4096
    tree['m_CompleteImageSize'] = len(data)
    tree['m_MipCount'] = 1
    tree['m_IsReadable'] = False
    tree['m_ImageCount'] = 1
    tree['m_TextureFormat'] = 4
    tree['m_TextureDimension'] = 2
    tree['image data'] = b''
    tree['m_StreamData'] = {'path': 'resources.assets.resS', 'offset': off, 'size': len(data)}
    tex = ObjectReader(assets_file=sf, reader=o70.reader, path_id=TEX_ID, type_id=o70.type_id,
                       serialized_type=o70.serialized_type, class_id=o70.class_id, type=o70.type,
                       byte_start=0, byte_size=0, is_destroyed=None, is_stripped=None, data=None)
    tex.save_typetree(tree)
    sf.objects[TEX_ID] = tex
    print("texture obj written", len(tex.get_raw_data()))

    # ---- 5. material clone
    o2 = sf.objects[2]
    mt = o2.read_typetree()
    mt['m_Name'] = 'MunroFont'
    found = False
    for name, val in mt['m_SavedProperties']['m_TexEnvs']:
        if name == '_MainTex':
            val['m_Texture'] = {'m_FileID': 0, 'm_PathID': TEX_ID}
            found = True
    assert found
    mat = ObjectReader(assets_file=sf, reader=o2.reader, path_id=MAT_ID, type_id=o2.type_id,
                       serialized_type=o2.serialized_type, class_id=o2.class_id, type=o2.type,
                       byte_start=0, byte_size=0, is_destroyed=None, is_stripped=None, data=None)
    mat.save_typetree(mt)
    sf.objects[MAT_ID] = mat
    print("material obj written", len(mat.get_raw_data()))

    if VARIANT == "texreskin":
        mt['m_SavedProperties']['m_TexEnvs'] = [
            (n, (dict(v) if n != '_MainTex' else dict(v, m_Texture={'m_FileID': 0, 'm_PathID': TEX_ID})))
            for n, v in mt['m_SavedProperties']['m_TexEnvs']]
        o2.save_typetree(mt)
        print("texreskin: main material now uses new texture")
        sf.mark_changed()
        env.save(pack="none", out_path=OUT)
        shutil.copy(resS, os.path.join(OUT, "resources.assets.resS"))
        return

    # ---- 5b. new UIAtlas (only for atlasobj variant)
    ATLAS_ID = 900003
    if VARIANT == "atlasobj":
        a0 = sf.objects[1190]
        araw = a0.get_raw_data()
        hdr = araw[:32]
        b = bytearray(hdr)
        b += struct.pack('<iq', 0, MAT_ID)
        b += struct.pack('<i', 1)
        b += struct.pack('<i', 5) + b"Munro" + b"\0" * 3
        b += struct.pack('<4f', 0, 0, 1024, 4096)
        b += struct.pack('<4f', 0, 0, 1024, 4096)
        b += struct.pack('<4f', 0, 0, 0, 0)
        b += struct.pack('<i', 0) + struct.pack('<f', 1.0) + struct.pack('<iq', 0, 0)
        at = ObjectReader(assets_file=sf, reader=a0.reader, path_id=ATLAS_ID, type_id=a0.type_id,
                          serialized_type=a0.serialized_type, class_id=a0.class_id, type=a0.type,
                          byte_start=0, byte_size=0, is_destroyed=None, is_stripped=None, data=None)
        at.set_raw_data(bytes(b))
        sf.objects[ATLAS_ID] = at
        print("uiatlas written", len(b))

    # ---- 6. UIFont 1192
    if VARIANT == "tex":
        print("VARIANT=tex: skip UIFont rewrite")
        sf.mark_changed()
        env.save(pack="none", out_path=OUT)
        shutil.copy(resS, os.path.join(OUT, "resources.assets.resS"))
        return
    uo = sf.objects[1192]
    raw = uo.get_raw_data()
    assert len(raw) == 6208
    if VARIANT == "font190":
        orig = sf.objects[1192].get_raw_data()
        gl = []
        f0 = 60
        nl = struct.unpack_from('<i', orig, f0 + 20)[0]
        co = (f0 + 24 + nl + 3) & ~3
        n0 = struct.unpack_from('<i', orig, co)[0]
        glyphs = [struct.unpack_from('<8i', orig, co + 4 + 32 * i) for i in range(n0)]
        size0 = struct.unpack_from('<i', orig, f0 + 4)[0]
        base0 = struct.unpack_from('<i', orig, f0 + 8)[0]
    else:
        oldfont = open(r"__WORKSPACE__\old_uifont_raw.bin", 'rb').read()
        of = rd_uifont(oldfont, 24, 8)
        glyphs = of['glyphs']
        size0, base0 = of['size'], of['base']
    out = bytearray()
    out += raw[:32]                     # MonoBehaviour header (go, enabled, script, name)
    if VARIANT == "atlas":
        out += struct.pack('<iq', 0, 2)              # mMat (Interface material)
        out += struct.pack('<4f', -0.001953125, -0.21972659, 0.5, 0.5)
    elif VARIANT == "fontmat2":
        out += struct.pack('<iq', 0, 2)        # mMat = original Interface material
        out += struct.pack('<4f', 0, 0, 1, 1)  # mUVRect
    else:
        out += struct.pack('<iq', 0, MAT_ID)   # mMat
        out += struct.pack('<4f', 0, 0, 1, 1)  # mUVRect
    out += struct.pack('<i', 0)            # mFont.mGlyphs = null
    out += struct.pack('<3i', size0, base0, 1024)
    out += struct.pack('<i', 4096)
    out += struct.pack('<i', 5 if VARIANT in ("atlas", "atlasobj") else 0)
    if VARIANT in ("atlas", "atlasobj"):
        out += b"Munro\x00\x00\x00"
    # mSpriteName
    out += struct.pack('<i', len(glyphs))
    for g in glyphs:
        out += struct.pack('<8i', *g)
    out += struct.pack('<2i', 0, 0)        # mSpacingX/Y
    if VARIANT == "atlas":
        out += struct.pack('<iq', 0, 1190)
    elif VARIANT == "atlasobj":
        out += struct.pack('<iq', 0, ATLAS_ID)
    else:
        out += struct.pack('<iq', 0, 0)  # mAtlas
    out += struct.pack('<iq', 0, 0)        # mReplacement
    uo.set_raw_data(bytes(out))
    print("uifont written", len(out), "glyphs", len(glyphs))

    # ---- 7. text
    if not FONT_ONLY:
        old = {}
        for n in ['EN_Campaign_ArenaGladiators', 'EN_Campaign_WhereTheJourneyBegins', 'EN_Characters',
                  'EN_Chat', 'EN_DynamicDescriptions', 'EN_Generic', 'EN_Interface', 'EN_Items',
                  'EN_Places', 'EN_Skills']:
            for k, v in parse_entries(old_ta_bytes(n)):
                old[k] = v
        print("old entries", len(old))
        replaced = 0
        for pid, o in list(sf.objects.items()):
            if o.type.name != 'TextAsset':
                continue
            t = o.read_typetree()
            nm = t['m_Name']
            if not nm.startswith('EN_') or nm.startswith('EN_Sheet'):
                continue
            txt = t['m_Script']
            if nm not in old and nm != 'EN_Campaign_WhereTheJourneyBegins_Halloween' and nm != 'EN_Campaign_WhereTheJourneyBegins':
                pass
            ents = parse_entries(txt)
            changed = 0
            newents = []
            for k, v in ents:
                if k in old:
                    newents.append((k, old[k]))
                    changed += 1
                else:
                    newents.append((k, v))
            if changed == 0:
                print("skip (no keys)", nm)
                continue
            body = '<entries>\r\n' + ''.join(
                '<entry name="%s">%s</entry>\r\n' % (k, escape(v)) for k, v in newents) + '</entries>\r\n'
            t['m_Script'] = body
            o.save_typetree(t)
            replaced += changed
            print("text", nm, len(ents), "->", changed)
        print("total replaced", replaced)

    # ---- 8. save
    sf.mark_changed()
    env.save(pack="none", out_path=OUT)
    print("saved assets", os.path.getsize(os.path.join(OUT, "resources.assets")))
    shutil.copy(resS, os.path.join(OUT, "resources.assets.resS"))
    print("resS", os.path.getsize(os.path.join(OUT, "resources.assets.resS")))

def escape(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))

if __name__ == '__main__':
    main()
