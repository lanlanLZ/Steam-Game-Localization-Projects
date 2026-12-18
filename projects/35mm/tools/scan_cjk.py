import os
import re
import sys
import json

ROOT = r"__PROJECT_ROOT__/03_素材与数据/Data"

CJK_RUN = re.compile(rb"(?:[\xe4-\xe9][\x80-\xbf]{2}){2,}")
TRAD = "們這個說為麼東車見過雙龍鳳電視話語義"
SIMP = "们这个说为么东车见过双龙凤电视话语义"

CHUNK = 64 * 1024 * 1024


def scan_file(path):
    """Return list of (offset, text) runs of CJK UTF-8 with >= 2 chars."""
    out = []
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        base = 0
        carry = b""
        while True:
            chunk = f.read(CHUNK)
            if not chunk:
                break
            buf = carry + chunk
            start = 0
            for m in CJK_RUN.finditer(buf):
                s = m.start()
                # skip runs that start inside carried bytes (already reported)
                if base > 0 and s < len(carry):
                    continue
                try:
                    txt = buf[s:m.end()].decode("utf-8")
                except UnicodeDecodeError:
                    continue
                if len(txt) >= 2:
                    out.append((base + s - len(carry), txt))
            carry = buf[-4096:]
            base += len(chunk)
    return out


def main():
    results = {}
    total_runs = 0
    total_chars = 0
    for dirpath, _dirnames, filenames in os.walk(ROOT):
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            try:
                runs = scan_file(path)
            except Exception as e:  # noqa: BLE001
                print(f"ERR {path}: {e}")
                continue
            if not runs:
                continue
            chars = sum(len(t) for _o, t in runs)
            trad_hits = sum(t.count(c) for _o, t in runs for c in TRAD)
            simp_hits = sum(t.count(c) for _o, t in runs for c in SIMP)
            rel = os.path.relpath(path, ROOT)
            results[rel] = {
                "runs": len(runs),
                "chars": chars,
                "trad": trad_hits,
                "simp": simp_hits,
            }
            total_runs += len(runs)
            total_chars += chars
            print(f"{rel}: runs={len(runs)} chars={chars} trad={trad_hits} simp={simp_hits}")
            if len(results) == 1:
                print("  sample:", runs[:8])

    print()
    print(f"TOTAL files={len(results)} runs={total_runs} chars={total_chars}")
    with open(r"__PROJECT_ROOT__/04_工具/cjk_scan_summary.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
