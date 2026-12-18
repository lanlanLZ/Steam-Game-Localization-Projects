# -*- coding: utf-8 -*-
"""扫描 Beat The Game 场景(level*)里的所有可见文本载体。
Unity 5.5.3f1 只有 UnityScript/C#，UI 可能是 UGUI Text / TextMesh / TextMeshPro。
输出:
  - GameObject/组件统计
  - UGUI Text.m_Text
  - TextMesh.text / TextMeshPro m_text
  - 自定义 MonoBehaviour 里形如文本的字段(启发式)
用法: python probe_scene_text.py [--json out.json]
"""
import os
import sys
import json
import re
from collections import Counter, defaultdict

sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")

import UnityPy

DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
SCENES = ["level0", "level1", "level2", "level3", "level4"]


def script_name(obj, env):
    # 尝试从 m_Script 反查 MonoScript 名字
    try:
        tree = obj.read_typetree()
    except Exception:
        return "?"
    ref = tree.get("m_Script")
    if isinstance(ref, dict):
        path_id = ref.get("m_PathID")
        fname = ref.get("m_FileID", 0)
        return f"PID{path_id}@F{fname}"
    return "?"


def main():
    out = {}
    for sc in SCENES:
        path = os.path.join(DATA, sc)
        env = UnityPy.load(path)
        stats = Counter()
        texts = []
        # 先收集 MonoBehaviour -> type 名映射
        type_cache = {}
        for obj in env.objects:
            t = obj.type.name
            stats[t] += 1
            if t == "MonoBehaviour":
                try:
                    tree = obj.read_typetree()
                except Exception:
                    continue
                # UGUI Text: m_Text
                if "m_Text" in tree:
                    texts.append({"scene": sc, "kind": "UGUI.Text",
                                  "go": tree.get("m_GameObject", {}).get("m_PathID"),
                                  "text": str(tree.get("m_Text"))[:300]})
                # TextMeshPro: m_text
                elif "m_text" in tree:
                    texts.append({"scene": sc, "kind": "TMP",
                                  "go": tree.get("m_GameObject", {}).get("m_PathID"),
                                  "text": str(tree.get("m_text"))[:300]})
                # 找出看起来像字符串数组/长字符串的字段
                else:
                    hits = []
                    for k, v in tree.items():
                        if isinstance(v, str) and len(v) > 12 and re.search(r"[A-Za-z]{4}", v) \
                                and not v.startswith("Assets/") and "\n" not in v[:1]:
                            hits.append((k, v[:160]))
                    if hits:
                        texts.append({"scene": sc, "kind": "MonoBehaviour?",
                                      "script": script_name(obj, env),
                                      "fields": hits})
        out[sc] = {"stats": dict(stats), "texts": texts}
    print(json.dumps(out, ensure_ascii=False, indent=1)[:20000])


if __name__ == "__main__":
    main()
