import csv
import json
import re
import difflib

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

PC_TSV = r"__PROJECT_ROOT__/03_素材与数据/35mm_analysis/en_text_inventory.tsv"
NS_JSON = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/ns_blocks2.json"
OUT_DIR = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis"
XLSX = OUT_DIR + r"/35MM_官方双语对照_v2.xlsx"

sections_order = ["Mail", "Mail_2List", "Partner", "Petrovich",
                  "Mind_Petrovich", "Universal", "OtherText"]


def norm(s):
    s = s.replace("\r", " ").replace("\n", " ")
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("—", "-").replace("–", "-").replace("…", "...")
    s = re.sub(r"\s+", " ", s).strip()
    s = s.lower()
    return s


def words(s):
    return set(w for w in re.findall(r"[a-z0-9']+", norm(s)) if len(w) >= 4)


# ---------- load ----------
pc = list(csv.DictReader(open(PC_TSV, encoding="utf-8"), delimiter="\t"))
ns = json.load(open(NS_JSON, encoding="utf-8"))
for p in ns:
    p["en"] = p["en"].strip()
    p["zh"] = p["zh"].strip()

# tag real text rows vs junk
JUNK_HINT = re.compile(r"^(Particles|Mobile|UI|Legacy|Shader|Standard|Skybox|Sprites|"
                       r"Nature|FX|Water|Toon|Unlit|Hidden|Diffuse|VertexLit)\b")
CREDIT_HINT = re.compile(r"(Prokofiev|musopen|Sergei|Noskov|Sonata|No\.\s*\d|"
                         r"www\.|http|\.com|\.org|Copyright|\(c\)|®|™)", re.I)


def is_junk(row):
    t = row["text"].strip()
    if row["category"] == "label" and " " not in t and len(t) <= 6:
        return True
    if JUNK_HINT.match(t):
        return True
    if "/" in t and " " not in t:
        return True
    if CREDIT_HINT.search(t):
        return True
    if row["id"] and t in ("", "-"):
        return True
    return False


pc_real = [r for r in pc if not is_junk(r)]
pc_docs = [r for r in pc_real if r["category"] == "document"]
pc_rest = [r for r in pc_real if r["category"] != "document"]

ns_mail = [p for p in ns if p["section"] in ("Mail", "Mail_2List")]
ns_rest = [p for p in ns if p["section"] not in ("Mail", "Mail_2List")]

# ---------- match dialogue ----------
for p in ns_rest:
    p["pc"] = None
for r in pc_rest:
    r["ns"] = None
    r["ratio"] = 0.0

ns_norm = [(p, norm(p["en"])) for p in ns_rest]
pc_norm = [(r, norm(r["text"])) for r in pc_rest]

cands = []
for p, sn in ns_norm:
    for r, rn in pc_norm:
        if not sn or not rn:
            continue
        sm = difflib.SequenceMatcher(None, sn, rn)
        char_r = sm.ratio()
        tw = words(r['text'])
        pw = words(p['en'])
        cov = 0.0
        if tw and pw:
            cov = len(tw & pw) / min(len(tw), len(pw))
        if char_r >= 0.9 or (char_r >= 0.6 and cov >= 0.6):
            cands.append((char_r, p, r))
cands.sort(key=lambda x: -x[0])
used_p, used_r = set(), set()
for ratio, p, r in cands:
    if id(p) in used_p or id(r) in used_r:
        continue
    used_p.add(id(p))
    used_r.add(id(r))
    p["pc"] = (r, ratio)
    r["ns"] = (p, ratio)
    r["ratio"] = ratio

# ---------- match documents ----------
for r in pc_docs:
    r["ns"] = None
    r["ratio"] = 0.0
    best = None
    rw = words(r["text"])
    for p in ns_mail:
        if p.get("_used_doc"):
            continue
        pw = words(p["en"])
        if not rw or not pw:
            continue
        inter = len(rw & pw)
        jac = inter / max(1, len(rw | pw))
        cov = inter / max(1, len(rw))
        score = max(jac, cov * 0.8)
        if best is None or score > best[0]:
            best = (score, p)
    if best and best[0] >= 0.18:
        p = best[1]
        p["_used_doc"] = True
        r["ns"] = (p, best[0])
        r["ratio"] = best[0]

# ---------- reports ----------
def fmt_num(x):
    return f"{x:.2f}"


stats = {
    "pc_total": len(pc),
    "pc_real": len(pc_real),
    "pc_junk": len(pc) - len(pc_real),
    "ns_total": len(ns),
    "pc_matched_dialogue": sum(1 for r in pc_rest if r["ns"]),
    "pc_matched_doc": sum(1 for r in pc_docs if r["ns"]),
    "ns_unmapped_dialogue": sum(1 for p in ns_rest if not p["pc"]),
}

wb = Workbook()

# --- sheet 1: NS bilingual ---
ws = wb.active
ws.title = "NS官方双语(307)"
head = ["section", "区块号", "中文字数", "英文字数", "英文原文", "官方繁体中文"]
ws.append(head)
for p in ns:
    ws.append([p["section"], p["block"], len(p["zh"]), len(p["en"]), p["en"], p["zh"]])

# --- sheet 2: PC mapping ---
ws2 = wb.create_sheet("PC英文→NS繁中映射")
head2 = ["PC_ID", "类别", "首次出现文件", "出现次数", "PC英文原文", "状态",
         "相似度", "NS_SECTION", "NS区块", "NS英文", "官方繁体中文"]
ws2.append(head2)
for r in pc:
    p = r.get("ns")
    if p:
        status = "文档匹配" if r["category"] == "document" else (
            "强匹配" if r["ratio"] >= 0.9 else
            "中等" if r["ratio"] >= 0.75 else "弱匹配")
        ws2.append([r["id"], r["category"], r["first_file"], r["occurrences"],
                    r["text"], status, fmt_num(r["ratio"]),
                    p[0]["section"], p[0]["block"], p[0]["en"], p[0]["zh"]])
    else:
        ws2.append([r["id"], r["category"], r["first_file"], r["occurrences"],
                    r["text"], "未映射", "", "", "", "", ""])

# --- sheet 3: stats ---
ws3 = wb.create_sheet("说明与统计")
rows = [
    ["35MM 官方中文（NS 版）与 PC 版英文对照整理", ""],
    ["数据来源", "NS 版 resources.assets 内嵌 Local_Eng / Local_Chi TextAsset（官方繁体中文）"],
    ["NS 双语条目", f"{len(ns)} 条（含空占位已剔除）"],
    ["PC 英文条目", f"{len(pc)} 条（其中可判定为游戏文本 {len(pc_real)} 条，其余为素材名/制作名单等噪声 {len(pc)-len(pc_real)} 条）"],
    ["对白类匹配", f"{stats['pc_matched_dialogue']} / {len(pc_rest)}"],
    ["文档类匹配", f"{stats['pc_matched_doc']} / {len(pc_docs)}"],
    ["NS 未被 PC 用到的对白", f"{stats['ns_unmapped_dialogue']} 条（2022 主机版新增/改写的文本）"],
    ["说明1", "NS 版英文是 2022 年 Sometimes You 主机移植时重新校订/排版的文本，与 PC 2016 英文并不逐字相同，故匹配有相似度差异。"],
    ["说明2", "官方繁中本身是机翻风格（如 It's locked. → 它是鎖著。），可读但不算润色；如需可后续人工润色。"],
    ["说明3", "本表仅整理文本，不包含游戏文件；官方译文版权归发行商，仅供个人学习/自用。"],
]
for row in rows:
    ws3.append(row)
ws3.column_dimensions["A"].width = 26
ws3.column_dimensions["B"].width = 110
for c in ws3["B"]:
    c.alignment = Alignment(wrap_text=True, vertical="top")

# styles
hfill = PatternFill("solid", fgColor="DDEBF7")
for sh, widths in ((ws, [12, 8, 10, 10, 70, 60]),
                   (ws2, [7, 10, 16, 8, 55, 9, 7, 14, 8, 50, 50])):
    for i, w in enumerate(widths, start=1):
        sh.column_dimensions[get_column_letter(i)].width = w
    for cell in sh[1]:
        cell.font = Font(bold=True)
        cell.fill = hfill
    sh.freeze_panes = "A2"
    sh.auto_filter.ref = sh.dimensions
for sh in (ws, ws2):
    for row in sh.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

# --- sheet 4: PC unmatched (to fill later) ---
ws4 = wb.create_sheet("PC未映射-待补")
ws4.append(["PC_ID", "类别", "首次出现文件", "出现次数", "英文原文", "备注"])
for r in pc_real:
    if not r["ns"]:
        ws4.append([r["id"], r["category"], r["first_file"], r["occurrences"], r["text"], "PC 有、NS 无对应（2022 版改写/删除或提取噪声）"])

# --- sheet 5: NS unused ---
ws5 = wb.create_sheet("NS未被PC用到")
ws5.append(["section", "区块号", "英文", "官方繁中", "备注"])
for p in ns:
    if not p.get("pc") and not p.get("_used_doc"):
        ws5.append([p["section"], p["block"], p["en"], p["zh"], "2022 主机版新增/改写的文本"])

for sh, widths in ((ws4, [7, 10, 16, 8, 55, 40]), (ws5, [14, 8, 60, 55, 40])):
    for i, w in enumerate(widths, start=1):
        sh.column_dimensions[get_column_letter(i)].width = w
    for cell in sh[1]:
        cell.font = Font(bold=True)
        cell.fill = hfill
    sh.freeze_panes = "A2"
    sh.auto_filter.ref = sh.dimensions
    for row in sh.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

wb.save(XLSX)

# tsv exports
with open(OUT_DIR + "/ns_bilingual_v2.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["section", "block", "en_len", "zh_len", "en", "zh"])
    for p in ns:
        w.writerow([p["section"], p["block"], len(p["en"]), len(p["zh"]),
                    p["en"].replace("\n", "\\n"), p["zh"].replace("\n", "\\n")])

with open(OUT_DIR + "/pc_to_ns_map_v2.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["pc_id", "category", "first_file", "occurrences", "pc_text",
                "status", "ratio", "ns_section", "ns_block", "ns_en", "ns_zh"])
    for r in pc:
        p = r.get("ns")
        if p:
            w.writerow([r["id"], r["category"], r["first_file"], r["occurrences"],
                        r["text"].replace("\n", "\\n"),
                        "doc" if r["category"] == "document" else "dialogue",
                        fmt_num(r["ratio"]), p[0]["section"], p[0]["block"],
                        p[0]["en"].replace("\n", "\\n"),
                        p[0]["zh"].replace("\n", "\\n")])
        else:
            w.writerow([r["id"], r["category"], r["first_file"], r["occurrences"],
                        r["text"].replace("\n", "\\n"), "none", "", "", "", "", ""])

print("saved:", XLSX)
print(json.dumps(stats, ensure_ascii=False, indent=1))

# confidence histogram for dialogue
hist = {"exact/0.95+": 0, "0.9-0.95": 0, "0.75-0.9": 0, "0.55-0.75": 0}
for r in pc_rest:
    if not r["ns"]:
        continue
    x = r["ratio"]
    if x >= 0.95:
        hist["exact/0.95+"] += 1
    elif x >= 0.9:
        hist["0.9-0.95"] += 1
    elif x >= 0.75:
        hist["0.75-0.9"] += 1
    else:
        hist["0.55-0.75"] += 1
print("dialogue match histogram:", hist)
print("pc_rest unmatched:", sum(1 for r in pc_rest if not r["ns"]))
# show unmatched samples
for r in [r for r in pc_rest if not r["ns"]][:12]:
    print("  UNMATCHED:", r["id"], r["category"], repr(r["text"])[:100])
