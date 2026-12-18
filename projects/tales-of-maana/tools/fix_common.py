# -*- coding: utf-8 -*-
"""把游戏自带 tl/zh/common.rpy（Ren'Py 引擎 UI，311 条中文字符串）里的半角标点规范化为中文全角，
生成随补丁分发的 patch/game/tl/zh/common.rpy。

只改中文侧（`new "..."` 与对话正文行）；old（法文）、注释、`# game/...` 定位行保持字节不变。
用法: python tools/fix_common.py [--apply]
  默认 dry-run 只打印统计；--apply 才写 patch/game/tl/zh/common.rpy 并输出 data/common_fix_report.txt
"""
import io
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = r"__STEAM_DIR__/steamapps/common/TalesOfMaana-Lucy/game/tl/zh/common.rpy"
DST = os.path.join(BASE, "patch", "game", "tl", "zh", "common.rpy")
REPORT = os.path.join(BASE, "data", "common_fix_report.txt")

CJK = re.compile(u"[\u3400-\u4dbf\u4e00-\u9fff]")
QUOTED = u'"(?:[^"\\\\]|\\\\.)*"'
RE_NEW = re.compile(u'^(\\s*)new\\s+(' + QUOTED + u')\\s*$')
RE_BODY = re.compile(u'^(\\s+)(' + QUOTED + u')\\s*$')

HALF2FULL = {u",": u"，", u".": u"。", u";": u"；", u":": u"：",
             u"!": u"！", u"?": u"？", u"(": u"（", u")": u"）"}


def unquote(tok):
    body = tok[1:-1]
    out = []
    i = 0
    while i < len(body):
        c = body[i]
        if c == u"\\" and i + 1 < len(body):
            n = body[i + 1]
            out.append({u"n": u"\n", u"r": u"\r", u"t": u"\t",
                        u"\\": u"\\", u'"': u'"'}.get(n, n))
            i += 2
        else:
            out.append(c)
            i += 1
    return u"".join(out)


def quote(s):
    s = s.replace(u"\\", u"\\\\").replace(u'"', u'\\"')
    return u'"' + s.replace(u"\n", u"\\n").replace(u"\r", u"\\r").replace(u"\t", u"\\t") + u'"'


def normalize(text):
    """返回 (新文本, 变更说明列表)。只处理中文语境里的半角标点/省略号/空格。"""
    changes = []
    t = text
    if u"..." in t:
        t = t.replace(u"...", u"……")
        changes.append(u"...→……")
    # 省略号 run 统一为两个字符
    def _ell(m):
        if m.group(0) == u"……":
            return u"……"
        return u"……"
    t2 = re.sub(u"…{1,}", _ell, t)
    if t2 != t:
        changes.append(u"省略号 run→……")
        t = t2
    # 逐个字符：半角标点若紧邻 CJK 则转全角
    chars = list(t)
    out = []
    n = len(chars)
    for idx, c in enumerate(chars):
        if c in HALF2FULL:
            prevc = chars[idx - 1] if idx > 0 else u""
            nextc = chars[idx + 1] if idx + 1 < n else u""
            if CJK.search(prevc) or CJK.search(nextc):
                out.append(HALF2FULL[c])
                changes.append(u"%s→%s" % (c, HALF2FULL[c]))
                continue
        out.append(c)
    t = u"".join(out)
    # 两个汉字之间的空格删除
    t2 = re.sub(u"(?<=[\u4e00-\u9fff]) +(?=[\u4e00-\u9fff])", u"", t)
    if t2 != t:
        changes.append(u"汉字空格→删除")
        t = t2
    # 全角标点两侧不保留半角/全角空格
    t2 = re.sub(u"[ \u3000]+(?=[，。；：！？、）\u201d\u2019\u300f\u300b\u3011\u3015])", u"", t)
    t2 = re.sub(u"(?<=[，。；：！？、（\u201c\u2018\u300e\u300a\u3010\u3014])[ \u3000]+", u"", t2)
    if t2 != t:
        changes.append(u"全角标点旁空格→删除")
        t = t2
    return t, changes


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    apply_flag = "--apply" in sys.argv
    if not os.path.exists(SRC):
        print("找不到源文件: " + SRC)
        return 2
    raw = io.open(SRC, encoding="utf-8-sig").read()
    lines = raw.splitlines(True)
    report = []
    changed_lines = 0
    changed_strings = 0
    out_lines = []
    for lineno, line in enumerate(lines, 1):
        m = RE_NEW.match(line.rstrip(u"\r\n"))
        kind = u"new"
        if not m:
            m = RE_BODY.match(line.rstrip(u"\r\n"))
            kind = u"body"
        if not m or u"old " in line:
            out_lines.append(line)
            continue
        prefix, tok = m.group(1), m.group(2)
        text = unquote(tok)
        new_text, changes = normalize(text)
        if new_text != text:
            changed_lines += 1
            changed_strings += 1
            eol = u"\r\n" if line.endswith(u"\r\n") else u"\n"
            out_lines.append(prefix + (u"new " if kind == u"new" else u"") + quote(new_text) + eol)
            report.append(u"%4d [%s] %s\n    - %s\n    + %s" %
                          (lineno, kind, u", ".join(sorted(set(changes))), text, new_text))
        else:
            out_lines.append(line)
    print("扫描行数 %d，待修改字符串 %d" % (len(lines), changed_strings))
    if not apply_flag:
        print("（dry-run，未写文件；加 --apply 写入）")
        for r in report[:20]:
            print(r)
        return 0
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with io.open(DST, "w", encoding="utf-8-sig", newline=u"") as f:
        f.write(u"".join(out_lines))
    with io.open(REPORT, "w", encoding="utf-8", newline=u"\n") as f:
        f.write(u"\n\n".join(report) + u"\n")
    print("已写 %s（%d 字节），报告 %s" % (DST, os.path.getsize(DST), REPORT))
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
