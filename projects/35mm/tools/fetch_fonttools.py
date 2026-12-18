"""Download fonttools wheel from PyPI (no pip) and unpack into tools/fonttools_pkg."""
import json, os, sys, urllib.request, zipfile, io

TOOLS = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(TOOLS, "fonttools_pkg")
WHL_DIR = os.path.join(TOOLS, "wheels")

def get_json(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)

def main():
    meta = get_json("https://pypi.org/pypi/fonttools/json")
    ver = meta["info"]["version"]
    print("fonttools latest:", ver)
    files = meta["releases"][ver]
    wheel = None
    for f in files:
        fn = f["filename"]
        if fn.endswith(".whl") and "py3-none-any" in fn and "fonttools" in fn:
            wheel = f
            break
    if wheel is None:
        print("no universal wheel; available:")
        for f in files:
            print(" ", f["filename"])
        return 1
    os.makedirs(WHL_DIR, exist_ok=True)
    os.makedirs(DEST, exist_ok=True)
    fn = os.path.join(WHL_DIR, wheel["filename"])
    if not os.path.exists(fn):
        print("downloading", wheel["filename"])
        with urllib.request.urlopen(wheel["url"], timeout=300) as r, open(fn, "wb") as o:
            o.write(r.read())
    print("unzipping ->", DEST)
    with zipfile.ZipFile(fn) as z:
        z.extractall(DEST)
    print("done. test import:")
    sys.path.insert(0, DEST)
    import fontTools
    print("  fontTools", fontTools.version)
    from fontTools import subset
    print("  subset ok")
    return 0

if __name__ == "__main__":
    sys.exit(main())
