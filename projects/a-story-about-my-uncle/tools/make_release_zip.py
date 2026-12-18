"""Rebuild manifest.json + zip for an existing release directory.

用法：python make_release_zip.py "<解包目录>"

要点（都是踩过的坑）：
  * manifest.json 必须写成纯 ASCII（ensure_ascii=True）。PowerShell 5.1 的
    `Get-Content -Raw` 默认按 ANSI 解码无 BOM 的 UTF-8，中文字段会变成乱码，
    引号被吃掉 ⇒ ConvertFrom-Json 抛错 ⇒ 双击 INSTALL.bat 一闪而过。
  * zip 内路径统一用 /，并按名字排序，保证重复打包结果稳定。
  * 打完后立刻 testzip + 逐文件 md5 复核。
"""
import hashlib
import json
import os
import sys
import zipfile

DEFAULT_TEMPLATE = {
    "name": "",
    "version": "",
    "game": "A Story About My Uncle (Steam appid 278360)",
    "target": "ASAMU/CookedPC",
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build(rel_dir):
    rel_dir = os.path.abspath(rel_dir)
    assert os.path.isdir(rel_dir), rel_dir
    files_dir = os.path.join(rel_dir, "files")
    assert os.path.isdir(files_dir), files_dir

    man_path = os.path.join(rel_dir, "manifest.json")
    if os.path.exists(man_path):
        with open(man_path, encoding="utf-8-sig") as f:
            man = json.load(f)
    else:
        man = dict(DEFAULT_TEMPLATE)
    for k, v in DEFAULT_TEMPLATE.items():
        man.setdefault(k, v)

    rows = []
    for root, _dirs, names in os.walk(files_dir):
        for nm in sorted(names):
            full = os.path.join(root, nm)
            rel = os.path.relpath(full, files_dir).replace("\\", "/")
            rows.append({"path": rel, "size": os.path.getsize(full), "md5": md5(full)})
    rows.sort(key=lambda r: r["path"])
    man["files"] = rows
    man["total_size"] = sum(r["size"] for r in rows)

    with open(man_path, "w", encoding="ascii", newline="\n") as f:
        json.dump(man, f, ensure_ascii=True, indent=2)
        f.write("\n")
    print("manifest.json: %d files, %d B total, size %d B"
          % (len(rows), man["total_size"], os.path.getsize(man_path)))

    zip_path = rel_dir.rstrip("\\/") + ".zip"
    if os.path.exists(zip_path):
        os.remove(zip_path)

    entries = []
    for root, _dirs, names in os.walk(rel_dir):
        for nm in names:
            full = os.path.join(root, nm)
            rel = os.path.relpath(full, rel_dir).replace("\\", "/")
            if rel == os.path.basename(zip_path):
                continue
            entries.append((rel, full))
    entries.sort()

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for rel, full in entries:
            info = zipfile.ZipInfo(rel, date_time=(2026, 11, 16, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.flag_bits |= 0x800  # UTF-8 文件名
            info.external_attr = 0o644 << 16
            with open(full, "rb") as src, z.open(info, "w") as dst:
                for chunk in iter(lambda: src.read(1 << 20), b""):
                    dst.write(chunk)

    with zipfile.ZipFile(zip_path) as z:
        bad = z.testzip()
        assert bad is None, "zip corrupt at " + str(bad)
        got = len(z.namelist())
    print("zip: %s  %d B  %d entries  testzip ok"
          % (os.path.basename(zip_path), os.path.getsize(zip_path), got))

    # 复核：zip 里的 files/ 内容与磁盘一致
    with zipfile.ZipFile(zip_path) as z:
        bad = 0
        for r in rows:
            data = z.read("files/" + r["path"])
            if hashlib.md5(data).hexdigest() != r["md5"] or len(data) != r["size"]:
                bad += 1
                print("  MISMATCH", r["path"])
        print("verify payload: %d/%d ok" % (len(rows) - bad, len(rows)))
        assert bad == 0
    return zip_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    build(sys.argv[1])
