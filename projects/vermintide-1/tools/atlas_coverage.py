import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
A = np.array(Image.open(p).convert("RGBA"))[...,3]
dens = np.zeros((126,190))
for r in range(126):
    for c in range(190):
        dens[r,c] = (A[r*36+1:(r+1)*36, c*36+1:(c+1)*36] > 8).mean()

def block_stats(lo, hi, label):
    reg = dens[lo-0x81:hi-0x81+1]
    filled = (reg > 0.005)
    print(f"{label:28s} rows {lo:02X}-{hi:02X}: cells={reg.size:6d} filled={filled.sum():6d} ({filled.mean()*100:5.1f}%)")

block_stats(0x81, 0xA0, "GBK 扩展/生僻字区")
block_stats(0xA1, 0xA9, "符号区 (标点/希腊/假名)")
block_stats(0xB0, 0xD7, "GB2312 一级汉字")
block_stats(0xD8, 0xF7, "GB2312 二级汉字")
block_stats(0xF8, 0xFE, "GBK 扩展/用户区")
print("total filled", int((dens>0.005).sum()), "of", dens.size)
# glyph bbox size sample
ys,xs = np.nonzero(A[36*72+1:36*73, 36*166+1:36*167] > 8)
print("sample glyph bbox w,h:", xs.max()-xs.min()+1, ys.max()-ys.min()+1, "cell 35x35")
