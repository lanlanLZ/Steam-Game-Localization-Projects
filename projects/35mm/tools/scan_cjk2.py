import os
import re
import json

ROOT = r"__PROJECT_ROOT__/03_素材与数据/Data"
CHUNK = 64 * 1024 * 1024

# CJK unify run, we only want runs >= 3 chars to cut binary noise
CJK_RUN = re.compile(rb"(?:[\xe4-\xe9][\x80-\xbf]{2}){3,}")
# chars good for telling real Chinese text from noise
COMMON = set("的一是不了人我在有他这中大来上国个到说们为子和你地出道也时年得就那要下以生会自着去之过家学对可她里后小么心多天而能好都然没日于起还发成事只作当想看文无开手十用主行方又如前所本见经头面公同三已老从动两长知民样现分将外但身些与高意进把法此实回二理美点月明其种声全工己话儿者向情部正名定女问力机给等几很业最间新什打便位因重被走电四第门相次东政海口使教西再平真听世气信北少关并内加化由却代军产入先山五太水万市眼体别处总才场师书比住员九笑性通目华报立马命张活难神数件安表原车白应路期叫死常提感金何更反合放做系计或司利受光王果亲界及今京务制解各任至清物台象记边共风战干接它许八特觉望直服毛林题建南度统色字请交爱让认算论百吃义科怎元社术结六功指思非流每青管夫连远资队跟带花快条院变联言权往展该领传近留红治决周保达办运武半候七必城父强步完革深区即求品士转量空甚众技轻程告江语英基派满式李息写呢识极令黄德收脸钱党倒未持取设始版双历越史商千片容研像找友孩站广改议形委早房音火际则首单据导影失拿网香似斯专石若兵弟谁校读志飞观争究包组造落视济喜离虽坐集编宝谈府拉黑且随格尽剑讲布杀微怕母调局根曾准团段终乐切级克精哪官示冷刚]")
# Traditional-only chars (simplified counterpart differs) - strong signal
TRAD_ONLY = set("們這個說為麼東車見過雙龍鳳電視話語義發現實開關與無處來後頭學國會點時間問題點經濟還條團隊風險錢買賣讀寫聽聲音樂殺戰")

results = {}
longs = []


def scan_file(path):
    runs = []
    with open(path, "rb") as f:
        base = 0
        carry = b""
        while True:
            chunk = f.read(CHUNK)
            if not chunk:
                break
            buf = carry + chunk
            ncarry = len(carry)
            for m in CJK_RUN.finditer(buf):
                s = m.start()
                if base > 0 and s < ncarry:
                    continue
                try:
                    txt = buf[s:m.end()].decode("utf-8")
                except UnicodeDecodeError:
                    continue
                runs.append((base + s - ncarry, txt))
            carry = buf[-4096:]
            base += len(chunk)
    return runs


for dirpath, _dn, filenames in os.walk(ROOT):
    for name in sorted(filenames):
        path = os.path.join(dirpath, name)
        rel = os.path.relpath(path, ROOT)
        try:
            runs = scan_file(path)
        except Exception as e:  # noqa: BLE001
            print("ERR", rel, e)
            continue
        if not runs:
            continue
        good = []
        for off, txt in runs:
            n_common = sum(1 for c in txt if c in COMMON)
            n_trad = sum(1 for c in txt if c in TRAD_ONLY)
            if n_common >= 2 or n_trad >= 1:
                good.append((off, txt, n_common, n_trad))
                longs.append({"file": rel, "offset": off, "text": txt,
                              "common": n_common, "trad": n_trad})
        if good:
            results[rel] = len(good)
            print(f"{rel}: good={len(good)} / runs={len(runs)}")
            for off, txt, nc, nt in good[:3]:
                print(f"   @0x{off:x} {txt!r}")

print()
print("TOTAL files with real Chinese:", len(results),
      "strings:", sum(results.values()))
with open(r"__PROJECT_ROOT__/04_工具/cjk_strings.json", "w", encoding="utf-8") as f:
    json.dump(longs, f, ensure_ascii=False, indent=1)
