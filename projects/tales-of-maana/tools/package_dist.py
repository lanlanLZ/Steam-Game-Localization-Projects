# -*- coding: utf-8 -*-
"""Package the patch directory into a release folder + zip + SHA256SUMS.

Usage: python package_dist.py [version_tag]
  version_tag defaults to v1.1 -> dist/TalesOfMaana-Lucy_CN_TextFix_v1.1{,.zip}
"""
import hashlib, io, os, shutil, sys, zipfile

BASE = r"__WORKSPACE__/talesofmaana_cn"
PATCH = os.path.join(BASE, "patch")
DIST = os.path.join(BASE, "dist")
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store", "*~")


def sha256_file(path):
    h = hashlib.sha256()
    with io.open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "v1.1"
    name = "TalesOfMaana-Lucy_CN_TextFix_" + tag
    dst = os.path.join(DIST, name)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copytree(PATCH, dst, ignore=IGNORE)

    files = []
    for root, dirs, fnames in os.walk(dst):
        dirs.sort()
        for fn in sorted(fnames):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, dst).replace("\\", "/")
            if rel == "SHA256SUMS.txt":
                continue
            files.append((rel, sha256_file(full)))

    sums_path = os.path.join(dst, "SHA256SUMS.txt")
    with io.open(sums_path, "w", encoding="utf-8", newline="\n") as f:
        for rel, digest in files:
            f.write("%s  %s\n" % (digest, rel))

    zpath = os.path.join(DIST, name + ".zip")
    if os.path.exists(zpath):
        os.remove(zpath)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, fnames in os.walk(dst):
            dirs.sort()
            for fn in sorted(fnames):
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, dst)
                zf.write(full, os.path.join(name, rel))

    total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(dst) for f in fs)
    print("release dir : %s" % dst)
    print("files       : %d (+SHA256SUMS.txt)" % (len(files) + 1))
    print("uncompressed: %d bytes" % total)
    print("zip         : %s (%d bytes)" % (zpath, os.path.getsize(zpath)))


if __name__ == "__main__":
    main()
