# -*- coding: utf-8 -*-
import zipfile, os

base = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
src = base + r"\交付\SnowBot汉化补丁_v1.0"
out = base + r"\交付\SnowBot汉化补丁_v1.0.zip"
root = "SnowBot汉化补丁_v1.0"

files = ["SnowBot_zh_P.pak", "安装汉化.bat", "卸载汉化.bat", "使用说明.txt"]

if os.path.exists(out):
    os.remove(out)

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in files:
        p = os.path.join(src, f)
        z.write(p, root + "/" + f)

print('zip size MB', round(os.path.getsize(out) / 1048576, 1))
with zipfile.ZipFile(out) as z:
    for i in z.infolist():
        print(f'{i.filename}  {i.file_size/1048576:.1f}MB -> {i.compress_size/1048576:.1f}MB')
