# -*- coding: utf-8 -*-
"""盘点 Beat The Game (Unity 5.5.3f1) 的资产对象类型与文本载体。
用法: python probe_objects.py <game_data_dir> [--text]
"""
import os
import sys
import json
from collections import Counter

sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")

import UnityPy


def main():
    data_dir = sys.argv[1] if len(sys.argv) > 1 else r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
    show_text = "--text" in sys.argv
    files = [f for f in os.listdir(data_dir) if f.endswith((".assets", ".unity3d", ".bundle"))]
    files.sort()
    report = {}
    for fn in files:
        path = os.path.join(data_dir, fn)
        try:
            env = UnityPy.load(path)
        except Exception as e:
            report[fn] = {"error": repr(e)}
            continue
        counter = Counter()
        text_assets = []
        for obj in env.objects:
            counter[obj.type.name] += 1
            if obj.type.name == "TextAsset":
                try:
                    d = obj.read()
                    name = getattr(d, "m_Name", "") or getattr(d, "name", "")
                    script = getattr(d, "m_Script", None) or getattr(d, "text", "")
                    if isinstance(script, bytes):
                        try:
                            script = script.decode("utf-8")
                        except Exception:
                            script = repr(script[:200])
                    text_assets.append({"name": name, "len": len(script), "head": script[:200]})
                except Exception as e:
                    text_assets.append({"error": repr(e)})
        report[fn] = {"types": counter.most_common(30), "textAssets": text_assets if show_text else len(text_assets)}
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
