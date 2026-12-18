"""Report the current state of every artefact, for the summary document."""
import collections
import csv
import io
import os
import re
import zipfile

BUILD = r"__WORKSPACE__\_build"
OUT = os.path.join(BUILD, "state_snapshot.txt")


def main():
    lines = []

    for path, label in [
            (os.path.join(BUILD, "corpus", "vt1_zh.csv"), "UI"),
            (os.path.join(BUILD, "corpus", "vt1_dlg.csv"), "DLG"),
            (os.path.join(BUILD, "corpus", "vt1_extra.csv"), "EXTRA")]:
        rows = list(csv.DictReader(io.open(path, encoding="utf-8")))
        if rows and "status" in rows[0]:
            c = collections.Counter(r["status"] for r in rows)
            lines.append("%-6s rows=%d  %s" % (label, len(rows), dict(c)))
        else:
            lines.append("%-6s rows=%d" % (label, len(rows)))

    mod = os.path.join(BUILD, "VCNText.mod")
    lua = zipfile.ZipFile(mod).read("patch/vt1full.lua").decode("utf-8")
    lines.append("")
    lines.append("dictionary entries : %d" % len(re.findall(r'^\["', lua, re.M)))
    lines.append("VCNText.mod        : %d bytes" % os.path.getsize(mod))

    for path, label in [
            (os.path.join(BUILD, "cn_atlas", "glyphs.bin"), "glyphs.bin"),
            (os.path.join(BUILD, "d3d11.dll"), "d3d11.dll")]:
        lines.append("%-19s: %d bytes" % (label, os.path.getsize(path)))

    io.open(OUT, "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
