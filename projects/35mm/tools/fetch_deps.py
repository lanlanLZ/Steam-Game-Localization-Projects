import json, os, re, sys, zipfile, urllib.request, shutil

TARGET = r"__PROJECT_ROOT__/04_工具/nsz_pkg"
WHEELS = r"__PROJECT_ROOT__/04_工具/wheels"
os.makedirs(TARGET, exist_ok=True)
os.makedirs(WHEELS, exist_ok=True)

PY_TAG = "cp312"
PLAT = "win_amd64"

def get(url):
    return urllib.request.urlopen(url, timeout=60).read()

def fetch_json(name):
    return json.loads(get("https://pypi.org/pypi/%s/json" % name))

def pick_wheel(urls):
    cands = []
    for u in urls:
        if u["packagetype"] != "bdist_wheel":
            continue
        fn = u["filename"]
        if not fn.endswith(".whl"):
            continue
        score = None
        amd64 = 0
        if "win_amd64" in fn or "win32" in fn:
            amd64 = 10 if "win_amd64" in fn else 0
            if PY_TAG in fn:
                score = 4
            elif "abi3" in fn:
                score = 3
            elif "py3" in fn:
                score = 2
            elif "py2.py3" in fn:
                score = 2
        if score is None and (fn.endswith("-py3-none-any.whl") or fn.endswith("-py2.py3-none-any.whl")):
            score = 1
        if score is None:
            continue
        cands.append((score + amd64, fn, u))
    if not cands:
        return None
    cands.sort(key=lambda x: -x[0])
    return cands[0][2]

REQ_RE = re.compile(r"^\s*([A-Za-z0-9_.\-]+)\s*(?:\[[^\]]*\])?\s*(.*)$")
done = set()
queue = ["nsz"]
extracted = []
while queue:
    name = queue.pop(0)
    key = name.lower()
    if key in done:
        continue
    done.add(key)
    try:
        j = fetch_json(name)
    except Exception as e:
        print("SKIP (meta fail) %s: %s" % (name, e)); continue
    ver = j["info"]["version"]
    w = pick_wheel(j["urls"])
    if not w:
        print("NO WHEEL for", name, ver); continue
    dest = os.path.join(WHEELS, w["filename"])
    if not os.path.exists(dest):
        print("download", w["filename"], w["size"])
        open(dest, "wb").write(get(w["url"]))
    # extract
    with zipfile.ZipFile(dest) as z:
        z.extractall(TARGET)
    extracted.append(w["filename"])
    # parse deps
    for req in (j["info"].get("requires_dist") or []):
        mm = re.match(r"^\s*([A-Za-z0-9_.\-]+)", req)
        if not mm:
            continue
        dep = mm.group(1)
        if "extra ==" in req:
            continue
        if "sys_platform" in req and "win32" not in req:
            continue
        if "platform_system" in req and "Windows" not in req and "win" not in req.lower():
            continue
        queue.append(dep)

print("extracted:", len(extracted))
for e in extracted:
    print("  ", e)
