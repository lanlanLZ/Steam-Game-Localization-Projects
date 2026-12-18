"""Parse the ALI213 dictionary (ali213.d12).

The file is MIXED ENCODING: a GBK banner (the first 0xCC bytes) followed by a
UTF-8 body.  Decoding the whole thing as GBK -- which is what the first attempt
did -- turns every Chinese line into mojibake, so the whole "old patch" text
was unusable.  Start at the first `xfhsm_res_No.` marker and decode UTF-8.

Output: _build/corpus/ali213_dict.csv   en, zh
"""
import csv
import os
import sys

SRC = r"__WORKSPACE__\vermintide_cn\atlas\ali213.d12"
OUT = r"__WORKSPACE__\_build\corpus\ali213_dict.csv"


def main():
    raw = open(SRC, "rb").read()
    start = raw.find(b"xfhsm_res_No.")
    if start < 0:
        print("no marker found")
        return 1
    body = raw[start:].decode("utf-8")
    lines = [l.rstrip("\r") for l in body.split("\n")]

    pairs = []
    i = 0
    while i < len(lines):
        if not lines[i].startswith("xfhsm_res_No."):
            i += 1
            continue
        i += 1
        eng = []
        if i < len(lines) and lines[i].strip() == "xfhsm_res_ENG_Start":
            i += 1
            while i < len(lines) and lines[i].strip() != "xfhsm_res_ENG_End":
                eng.append(lines[i])
                i += 1
            i += 1
        chi = []
        if i < len(lines) and lines[i].strip() == "xfhsm_res_CHI_Start":
            i += 1
            while i < len(lines) and lines[i].strip() != "xfhsm_res_CHI_End":
                chi.append(lines[i])
                i += 1
            i += 1
        en = "\n".join(eng).strip()
        zh = "\n".join(chi).strip()
        if en and zh:
            pairs.append((en, zh))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["en", "zh"])
        w.writerows(pairs)
    print("pairs: %d -> %s" % (len(pairs), OUT))
    print("sample escaped:", pairs[0][1][:20].encode("unicode_escape").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
