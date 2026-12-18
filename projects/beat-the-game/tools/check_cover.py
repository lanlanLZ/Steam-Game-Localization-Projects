import sys, re, json, struct, collections, os
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

G = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
TEXT_OFF = 252
TMP_OFF = 196
FSM_TAG = b"\x03\x00\x00\x00FSM"

def rd_str(raw, off):
    if off + 4 > len(raw):
        return None, off
    n = struct.unpack_from("<i", raw, off)[0]
    if n < 0 or n > 8000 or off + 4 + n > len(raw):
        return None, off
    try:
        s = raw[off+4:off+4+n].decode("utf-8")
    except UnicodeDecodeError:
        return None, off
    return s, off+4+n

def script_names(sf):
    """map path_id -> class name for MonoScripts in this file"""
    out = {}
    for o in sf.objects.values():
        if o.type.name == "MonoScript":
            try:
                t = o.read_typetree()
                out[o.path_id] = t.get("m_ClassName", "")
            except Exception:
                pass
    return out

def externals(sf):
    return [e.path for e in sf.externals]

def main():
    res = collections.defaultdict(list)
    for fname in ["level2", "level3", "level4"]:
        path = os.path.join(G, fname)
        env = UnityPy.load(path)
        for sf in env.files.values():
            snames = script_names(sf)
            ext = externals(sf)
            for o in sf.objects.values():
                tn = o.type.name
                raw = bytes(o.get_raw_data()) if hasattr(o, "get_raw_data") else b""
                if not raw:
                    continue
                if tn == "MonoBehaviour":
                    # resolve script class
                    cls = None
                    if len(raw) >= 28:
                        fid, pid = struct.unpack_from("<iq", raw, 16)
                        if fid == 0:
                            cls = snames.get(pid)
                        elif 0 < fid <= len(ext):
                            cls = None  # external script (e.g. Text from UnityEngine.UI)
                    if cls == "TextMeshProUGUI":
                        s, _ = rd_str(raw, TMP_OFF)
                        if s:
                            res[fname].append(("TMP", o.path_id, s))
                    if raw.find(FSM_TAG) >= 0:
                        # PlayMaker 是外部 DLL，m_Script 解析不出类名，这里直接按标记盲扫
                        i = 0
                        while True:
                            j = raw.find(FSM_TAG, i)
                            if j < 0:
                                break
                            s, _ = rd_str(raw, j + 76)
                            if s:
                                res[fname].append(("FSM", o.path_id, s))
                            i = j + 4
                elif tn == "Text":
                    pass
        print(fname, "ok", flush=True)
    # UGUI Text: they are MonoBehaviours with external script (UnityEngine.UI)
    # handle separately by scanning all MonoBehaviours for Text-like tail at 252
    for fname in ["level2", "level3", "level4"]:
        path = os.path.join(G, fname)
        env = UnityPy.load(path)
        for sf in env.files.values():
            for o in sf.objects.values():
                if o.type.name != "MonoBehaviour":
                    continue
                raw = bytes(o.get_raw_data()) if hasattr(o, "get_raw_data") else b""
                if len(raw) <= TEXT_OFF + 4:
                    continue
                fid, pid = struct.unpack_from("<iq", raw, 16)
                if fid == 0:
                    continue  # local script, handled above
                s, _ = rd_str(raw, TEXT_OFF)
                if s is None:
                    continue
                # verify this looks like the tail field (object ends right after padding)
                res[fname].append(("Text", o.path_id, s))

    eng = re.compile(r"[A-Za-z]{3,}")
    out = []
    for fname, items in res.items():
        for kind, pid, s in items:
            t = s.strip()
            if not t:
                continue
            if not eng.search(t):
                continue
            out.append({"file": fname, "kind": kind, "pid": pid, "text": t})
    # dedupe by text
    bytext = {}
    for r in out:
        bytext.setdefault(r["text"], []).append(f'{r["file"]}:{r["kind"]}:{r["pid"]}')
    print("total occurrences:", len(out), "unique texts:", len(bytext))
    dst = r"__PROJECT_ROOT__\00_勘察\coverage_eng.json"
    json.dump([{"text": k, "where": v} for k, v in sorted(bytext.items(), key=lambda x: x[0].lower())], open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("written", dst)

if __name__ == "__main__":
    main()
