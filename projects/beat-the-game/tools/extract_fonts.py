# -*- coding: utf-8 -*-
"""从 .assets 里抽出动态字体内嵌的 TTF 原始字节，便于 fontTools 检查/合并。
用法: python extract_fonts.py <assets> <outdir> [pid...]
"""
import os
import sys
import json

sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy


def main():
    assets, outdir = sys.argv[1], sys.argv[2]
    only = {int(x) for x in sys.argv[3:]} if len(sys.argv) > 3 else None
    os.makedirs(outdir, exist_ok=True)
    env = UnityPy.load(assets)
    meta = []
    for o in env.objects:
        if o.type.name != "Font":
            continue
        if only and o.path_id not in only:
            continue
        t = o.read_typetree()
        fd = t.get("m_FontData") or []
        if isinstance(fd, list):
            fd = bytes(fd)
        name = t.get("m_Name", f"pid{o.path_id}")
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        path = os.path.join(outdir, f"{safe}_{o.path_id}.ttf")
        with open(path, "wb") as f:
            f.write(fd)
        meta.append({"pid": o.path_id, "name": name, "size": len(fd), "path": path})
        print(f"{o.path_id} {name} {len(fd)} -> {path}")
    with open(os.path.join(outdir, "fonts_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
