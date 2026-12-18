"""Dump the rows flagged by qa_full so the issues can be triaged by hand."""
import csv
import re
import sys

CSV_UI = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"
CSV_DLG = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"

IDS = ("173", "35", "36", "38", "203", "204", "205", "421", "469", "801",
       "933", "934", "1471", "1472", "1672", "1831", "1832", "1840",
       "261", "705", "2972", "13424")


def main():
    out = []
    for path in (CSV_UI, CSV_DLG):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r["status"] == "ready" and r["id"] in IDS:
                out.append("%s\t%s\t%s" % (r["id"], r["en"], r["zh"]))
    open(r"__WORKSPACE__\_build\qa_flagged.txt", "w", encoding="utf-8").write("\n".join(out))
    print("dumped", len(out))


if __name__ == "__main__":
    main()
