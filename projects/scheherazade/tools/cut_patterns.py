# -*- coding: utf-8 -*-
"""从已安装的 zz_cn_patterns.rpy 生成发布版：去掉调试日志块（含 __WORKSPACE__ 路径）。

用法（Python 3）：
    python cut_patterns.py <src.rpy> <out.rpy>
"""
import io
import sys

src, out = sys.argv[1], sys.argv[2]
text = io.open(src, "r", encoding="utf-8").read()
lines = text.split("\n")

start = None
end = None
for i, line in enumerate(lines):
    if line.lstrip().startswith(u"#") and u"调试" in line and u"Text.__init__" in line:
        start = i
    if start is not None and "_cn_tm._cn_textlog_patched = True" in line:
        end = i
        break

if start is None or end is None:
    raise SystemExit("debug block not found: start=%r end=%r" % (start, end))

# 连同调试块前面的空行一起删掉，保持缩进层级衔接
keep = lines[:start] + lines[end + 1:]
res = "\n".join(keep)
for bad in ("DeepSeekWork", "DSH_CN_LOG", "live_text", "text_types"):
    if bad in res:
        raise SystemExit("residual dev reference: " + bad)
# 压缩连续空行
while "\n\n\n\n" in res:
    res = res.replace("\n\n\n\n", "\n\n\n")
io.open(out, "w", encoding="utf-8", newline="\n").write(res)
print("written", out, "lines", len(res.split("\n")))
