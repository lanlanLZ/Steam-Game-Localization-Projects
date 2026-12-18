import json, os, sys, urllib.request, zipfile, io, re

pkgs = sys.argv[1:]
WHEELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wheels")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dotnet_pkg")
os.makedirs(WHEELS, exist_ok=True); os.makedirs(OUT, exist_ok=True)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "fetch/1.0"})
    return urllib.request.urlopen(req, timeout=60).read()

def pick(release):
    # prefer py3-none-any or pure python wheels
    cands = []
    for f in release:
        fn = f["filename"]
        if not fn.endswith(".whl"): continue
        score = 0
        if "py3-none-any" in fn: score = 30
        elif "py2.py3-none-any" in fn: score = 30
        elif "none-any" in fn: score = 25
        else: score = 5
        cands.append((score, fn, f["url"]))
    cands.sort(key=lambda x: -x[0])
    return cands[0] if cands else None

for pkg in pkgs:
    meta = json.loads(get(f"https://pypi.org/pypi/{pkg}/json"))
    ver = meta["info"]["version"]
    rel = meta["releases"][ver]
    pickd = pick(rel)
    if not pickd:
        print(pkg, ver, "no wheel"); continue
    _, fn, url = pickd
    path = os.path.join(WHEELS, fn)
    if not os.path.exists(path):
        open(path, "wb").write(get(url))
    with zipfile.ZipFile(path) as z:
        z.extractall(OUT)
    print(pkg, ver, "->", fn)
