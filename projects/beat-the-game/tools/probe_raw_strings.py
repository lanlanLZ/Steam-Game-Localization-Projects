# -*- coding: utf-8 -*-
"""从 MonoBehaviour 原始字节里抽可读字符串(UTF-8/ASCII 与 UTF-16LE 两种编码)。
Unity 5.5 构建不带脚本 TypeTree，只能用启发式；这对"文本量盘点"足够。
用法: python probe_raw_strings.py <file> [minlen]
"""
import os
import re
import sys
import json

sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")

import UnityPy

DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"

ASCII_RUN = re.compile(rb"[\x20-\x7e]{4,}")
UTF16_RUN = re.compile(rb"(?:[\x20-\x7e]\x00){4,}")

# 明显是引擎/插件的噪声
NOISE = re.compile(
    r"(Assets/|Library/|Packages/|\.cs$|\.dll$|\.png$|\.prefab$|\.mat$|\.asset$|"
    r"^m_|^[a-z]+[A-Z][a-zA-Z]*$|PlayMaker|iTween|Amplify|uSequencer|Fsm|"
    r"^(http|www)|Curve|Gradient|Renderer|Shader|Texture|Material|Mesh|Animator|"
    r"^(?:\d+[.,]?)+$|^[A-Za-z_]{1,3}\d+$)"
)


def looks_like_sentence(s):
    if len(s) < 6:
        return False
    if NOISE.search(s):
        return False
    letters = sum(c.isalpha() for c in s)
    if letters < len(s) * 0.55:
        return False
    return (" " in s.strip()) or (len(s) > 14)


def scan(path, minlen=6):
    env = UnityPy.load(path)
    hits = {}
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        try:
            raw = obj.get_raw_data()
        except Exception:
            continue
        for m in ASCII_RUN.finditer(raw):
            s = m.group().decode("ascii", "ignore")
            if len(s) >= minlen and looks_like_sentence(s):
                hits.setdefault(s, 0)
                hits[s] += 1
        for m in UTF16_RUN.finditer(raw):
            s = m.group().decode("utf-16-le", "ignore")
            if len(s) >= minlen and looks_like_sentence(s):
                hits.setdefault(s, 0)
                hits[s] += 1
    return hits


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "level4"
    path = os.path.join(DATA, target)
    hits = scan(path)
    print(f"# {target}: {len(hits)} 条候选", file=sys.stderr)
    for s in sorted(hits, key=lambda x: (-len(x), x)):
        print(s)


if __name__ == "__main__":
    main()
