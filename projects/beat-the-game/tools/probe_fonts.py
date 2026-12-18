# -*- coding: utf-8 -*-
"""盘点 Font 资产：动态字体(m_FontData 内含整段 TTF) vs 位图字体，
以及 resources.assets 里的 MonoBehaviour（疑似 TMP_FontAsset）名称。
用法: python probe_fonts.py
"""
import os
import sys
import struct
import json

sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
OUT = r"__PROJECT_ROOT__\00_勘察"


def main():
    env = UnityPy.load(os.path.join(DATA, "resources.assets"))
    fonts = []
    mbs = []
    for o in env.objects:
        if o.type.name == "Font":
            d = o.read_typetree() if False else None
            try:
                t = o.read_typetree()
                name = t.get("m_Name", "")
                fd = t.get("m_FontData") or b""
                if isinstance(fd, list):
                    fd = bytes(fd)
                fonts.append({"pid": o.path_id, "name": name,
                              "fontdata_len": len(fd),
                              "ttf_magic": fd[:4].hex() if fd else "",
                              "asciiOffset": t.get("m_AsciiStartOffset"),
                              "charRects": len(t.get("m_CharacterRects") or [])})
            except Exception as e:
                fonts.append({"pid": o.path_id, "err": str(e)})
        elif o.type.name == "MonoBehaviour":
            raw = o.get_raw_data()
            mbs.append({"pid": o.path_id, "size": len(raw)})
    print(json.dumps(fonts, ensure_ascii=False, indent=1))
    print("MonoBehaviours in resources.assets:", json.dumps(mbs, indent=1))
    with open(os.path.join(OUT, "fonts.json"), "w", encoding="utf-8") as f:
        json.dump({"fonts": fonts, "mbs": mbs}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
