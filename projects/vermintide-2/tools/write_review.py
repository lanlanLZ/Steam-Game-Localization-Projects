"""Write the reviewed fixes for the 11 placeholder-order findings."""
import csv
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
OUT = ROOT / "review"

FIXES = [
    # id, en, zh_current, verdict, zh_fixed, note
    (1,
     "Kerillian gains %.1f%% increased movement speed for %d seconds after taking damage.",
     "凯瑞莲受到攻击后，在%d秒内增加%.1f%%的移动速度。",
     "确认（同型）",
     "凯瑞莲受到攻击后，移动速度提升%.1f%%，持续%d秒。",
     "英文参数顺序为（百分比, 秒），现译文先取%d当秒数，会把 10% 显示成 10 秒。"),
    (2,
     "Fiery Faith also increases block and push angle by %.1f%% per %d health missing.",
     "每损失%d的生命值，炽烈信仰将增大有效格挡和推击的角度%.1f%%。",
     "确认（同型）",
     "炽烈信仰使格挡与推搡角度提升%.1f%%，每损失%d点生命值生效一次。",
     "英文先百分比后血量；译文把%d放在前面，会把 5% 显示成 5 点血量。另“推击”建议统一为“推搡”。"),
    (3,
     "Witch-Hunt grants %.1f%% increased attack speed to the entire party for %d seconds when taggable enemies die.",
     "受标记的敌人死亡后，女巫狩猎技能将在%d秒内为整个小队提供%.1f%%攻击速度加成。",
     "确认（同型）",
     "受标记的敌人死亡后，女巫狩猎为整个小队提供%.1f%%攻击速度加成，持续%d秒。",
     "同上，%d 会吃到百分比数值。"),
    (4,
     "Successful charged attacks increase stamina regeneration by %.1f%% for %d seconds.",
     "成功实施冲刺攻击将在 %d内获得%.1f%%的体力值回复速度加成。",
     "确认（同型+错译）",
     "蓄力攻击命中后，体力回复速度提升%.1f%%，持续%d秒。",
     "参数顺序反了；另外 charged attack 是“蓄力攻击”不是“冲刺攻击”，且“%d内”漏了“秒”。"),
    (5,
     "Increases power boost of critical hits by %d%% when Bardin is above %.1f%% health.",
     "当巴丁的生命值高于%.1f%%时暴击伤害加成提升%d%%。",
     "确认（同型）",
     "暴击伤害加成提升%d%%，需巴丁生命值高于%.1f%%。",
     "英文先%d%%后%.1f%%，译文整体对调；条件句后置可保持顺序。"),
    (6,
     "Valiant Charge grants a %.1f%% reduction to stamina block cost for %d seconds.",
     "使用英勇冲击技能，在%d秒内格挡消耗的体力值减少%.1f%%。",
     "确认（同型）",
     "英勇冲击使格挡消耗的体力降低%.1f%%，持续%d秒。",
     "同上。"),
    (7,
     "Witch-Hunt grants %.1f%% increased critical hit chance to the entire party for %d seconds when taggable enemies die.",
     "受标记的敌人死亡后，在%d秒内为整个小队增加增加%.1f%%暴击率。",
     "确认（同型+重复字）",
     "受标记的敌人死亡后，女巫狩猎为整个小队提供%.1f%%暴击率加成，持续%d秒。",
     "参数顺序反了；另有“增加增加”重复，且漏了技能名“女巫狩猎”。"),
    (8,
     "Valiant Charge also grants %d%% Power for %d seconds.",
     "使用英勇冲击技能可获得%d秒的%d%%强度加成。",
     "确认（同型）",
     "英勇冲击还会提供%d%%战力加成，持续%d秒。",
     "英文是（战力%, 秒），译文把秒放到前面；另“强度”建议与全局“战力”统一。"),
    (9,
     "Sienna gains %.f%% attack speed when %d or more Skeletons are raised.",
     "当复活%d个或以上的骷髅时，西耶那获得%.f%%的攻击速度。",
     "确认（同型）",
     "西耶那获得%.f%%攻击速度，需复活至少%d个骷髅。",
     "英文先攻速后数量；现译文会把 15% 显示成 15 个骷髅。"),
    (10,
     "Casting Raise Dead reduces damage inflicted on Sienna by %d%% for the next %d hits.",
     "施放驱役亡灵会使西耶那受到的接下来%d次攻击的伤害降低%d%%。",
     "确认（你已实测）",
     "施放驱役亡灵会使西耶那受到的伤害降低%d%%，持续接下来的%d次攻击。",
     "就是你举例的那条：80% 与 3 次互换。"),
    (11,
     "Gain %.f%% stacking Power Level for %d seconds on charged Melee Attacks. Upon reaching %d Stacks, all Stacks are consumed, granting %.f%% Power Level for %d seconds and refreshing the duration of all other Skulls Boons.",
     "蓄力近战攻击时，每%d秒获得一层效果，增加%.f%%战力等级，当达到%d层时，消耗所有层数，获得%.f%%战力等级，持续%d秒，并刷新其他头骨恩惠的持续时间。",
     "确认（同型+断句错）",
     "蓄力近战攻击会获得%.f%%可叠加的战力等级，持续%d秒。达到%d层时消耗全部层数，获得%.f%%战力等级，持续%d秒，并刷新其他头骨恩惠的持续时间。",
     "译文把“持续%d秒”改写成“每%d秒获得一层”，导致第一个参数错位。"),
]

OUT.mkdir(exist_ok=True)
with (OUT / "placeholder_order_fixes.csv").open("w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "en", "zh_current", "verdict", "zh_fixed", "note"])
    for row in FIXES:
        w.writerow(row)

# sanity: format token order of the fix must match English
import re
FMT = re.compile(r"%%|%[-+0#]*\d*(?:\.\d+)?[diouxXeEfgGscq]")
def toks(s):
    return ["%" if m.group(0) == "%%" else m.group(0)[-1] for m in FMT.finditer(s)]

bad = []
for i, en, zh, *_rest in [(f[0], f[1], f[4]) for f in FIXES]:
    if toks(en) != toks(zh):
        bad.append((i, toks(en), toks(zh)))
print("fixes:", len(FIXES), "token-order mismatches:", bad)
