import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
im = Image.open(p).convert("RGBA")
a = np.array(im)[...,3]
H,W = a.shape
COLS, ROWS, CELL = W//36, H//36, 36
print("grid", COLS, "x", ROWS, "cells", COLS*ROWS)
dens = np.zeros((ROWS, COLS))
for r in range(ROWS):
    for c in range(COLS):
        cell = a[r*36+1:(r+1)*36, c*36+1:(c+1)*36]
        dens[r,c] = (cell>8).mean()
print("empty cells:", int((dens<0.005).sum()), "ratio", round(float((dens<0.005).mean()),3))
# rows with many empties
row_empty = (dens<0.005).mean(axis=1)
print("row empty-ratio per row (every 6):")
print(" ".join(f"{r}:{row_empty[r]:.2f}" for r in range(0,ROWS,6)))
# coarse map
chars = " .:-=+*#%@"
print("\ncoarse map (each char = 2x2 cells):")
for r in range(0, ROWS, 2):
    line=""
    for c in range(0, COLS, 2):
        v = dens[r:r+2, c:c+2].mean()
        line += chars[min(9, int(v*14))]
    print(line)
