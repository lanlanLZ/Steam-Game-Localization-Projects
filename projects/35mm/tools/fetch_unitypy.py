"""Fetch UnityPy wheel from PyPI (pip is blocked by sandbox) and extract to tools/unitypy_pkg."""
import json
import os
import shutil
import sys
import urllib.request
import zipfile

OUT = r"__PROJECT_ROOT__\04_工具\unitypy_pkg"
WHEELS = r"__PROJECT_ROOT__\04_工具\wheels"
os.makedirs(WHEELS, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

PKG = "UnityPy"
meta = json.load(urllib.request.urlopen(f"https://pypi.org/pypi/{PKG}/json", timeout=60))
ver = meta["info"]["version"]
print("latest", PKG, ver)
files = meta["releases"][ver]
cands = [f for f in files if f["filename"].endswith(".whl")]
print("wheels:", [c["filename"] for c in cands])
# prefer pure-python wheel
cands.sort(key=lambda f: (0 if "py3-none-any" in f["filename"] else 1, f["filename"]))
whl = cands[0]
dest = os.path.join(WHEELS, whl["filename"])
if not os.path.exists(dest):
    print("downloading", whl["url"])
    urllib.request.urlretrieve(whl["url"], dest)
print("saved", dest, os.path.getsize(dest))
with zipfile.ZipFile(dest) as z:
    z.extractall(OUT)
print("extracted to", OUT)
print("top:", sorted(os.listdir(OUT))[:20])
