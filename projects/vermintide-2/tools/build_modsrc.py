"""Generate a Mod-Tools-ready source tree for VCNFix.

Output: modsrc/VCNFix/
  settings.ini
  VCNFix.mod
  resource_packages/VCNFix/VCNFix.package
  scripts/mods/VCNFix/VCNFix.lua
  scripts/mods/VCNFix/VCNFix_text.lua
  scripts/mods/VCNFix/VCNFix_data.lua
  scripts/mods/VCNFix/VCNFix_localization.lua
"""
import csv
import shutil
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
SRC = ROOT / "modsrc" / "VCNFix"
TT = Path(r"__STEAM_DIR__\steamapps\workshop\content\552500\2869214173\source")

pairs = []
for r in csv.DictReader((ROOT / "review" / "placeholder_order_fixes.csv").open(encoding="utf-8-sig")):
    pairs.append((r["zh_current"], r["zh_fixed"]))

pairs += [
    ("……对对对，我们都会死的。但是众生皆有一死啊，亲爱的们1",
     "……对对对，我们都会死的。但是众生皆有一死啊，亲爱的们！"),
    ("英雄们在升到5级、10级、15级以及20级时，将会解锁天赋点。天赋可在基地进行变更。",
     "英雄们在升到5级、10级、15级、20级以及25级时，将会解锁天赋点。天赋可在要塞进行变更。"),
    ("使用荆棘姐刺妹造成2000次流血伤害。", "使用荆棘姐妹造成2000次流血伤害。"),
    ("人类玩意儿能从100条尾巴之外闻到你的味道。", "人类玩意儿能从100个身位之外闻到你的味道。"),
    ("躲避", "闪避"),
    ("福利", "恩惠"),
    ("定制", "自定义"),
    ("地主", "旱鸭子"),
    ("推", "推搡"),
    ("%s已绑定到%s", "%s已绑定到“%s”"),
    ("减少%.1f%%超载值过载的增加速度", "减少%.1f%%过载值的增加速度"),
    ("减少%.1f%%超载值过载的增加速度。", "减少%.1f%%过载值的增加速度。"),
    ("满耐力时推搡会增加推搡的力量与范围%d%%。", "满体力时推搡会增加推搡的力量与范围%d%%。"),
]
for r in csv.DictReader((ROOT / "review" / "untranslated_fixes.csv").open(encoding="utf-8-sig")):
    pairs.append((r["en"], r["zh"]))

TERMS = [
    ("愤怒的巨魔", "胆汁巨魔"), ("同胞娜拉", "同族的娜拉"), ("阴沟鼠", "阴沟奔行鼠"),
    ("鼠特林机枪鼠", "机枪鼠"), ("次元火焰喷射器", "次元喷火鼠"),
    ("葛林姆尼尔之冠军勇士", "葛林姆尼尔的勇士"), ("道途守护者", "道路守护者"),
    ("毒气掷弹手", "毒气掷弹鼠"), ("光辉遗产", "光辉继承"),
    ("拉诺德的大惊喜", "拉诺德的爆炸性惊喜"), ("食腐动物", "拾荒者"),
    ("完成一周活动", "完成每周活动"), ("超载", "过载"),
]


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


# ---- source tree -----------------------------------------------------------
write(SRC / "settings.ini", 'boot_package = "resource_packages/VCNFix/VCNFix"\n')

write(SRC / "VCNFix.mod", '''return {
	run = function()
		fassert(rawget(_G, "new_mod"), "VCNFix must be lower than Vermintide Mod Framework in your launcher's load order.")
		new_mod("VCNFix", {
			mod_script       = "scripts/mods/VCNFix/VCNFix",
			mod_data         = "scripts/mods/VCNFix/VCNFix_data",
			mod_localization = "scripts/mods/VCNFix/VCNFix_localization"
		})
	end,
	packages = {
		"resource_packages/VCNFix/VCNFix"
	}
}
''')

write(SRC / "resource_packages" / "VCNFix" / "VCNFix.package", '''mod = [
	"VCNFix"
]

package = [
	"resource_packages/VCNFix/VCNFix"
]

lua = [
	"scripts/mods/VCNFix/*"
]
''')

fix_lines = "\n".join(f'\t["{esc(a)}"] = "{esc(b)}",' for a, b in pairs)
term_lines = "\n".join(f'\t{{ from = "{esc(a)}", to = "{esc(b)}" }},' for a, b in TERMS)

write(SRC / "scripts" / "mods" / "VCNFix" / "VCNFix_text.lua", f'''-- 由 tools/build_modsrc.py 生成，共 {len(pairs)} 条整串修正 + {len(TERMS)} 条术语
local mod = get_mod("VCNFix")

mod.texts = {{
{fix_lines}
}}

mod.terms = {{
{term_lines}
}}
''')

write(SRC / "scripts" / "mods" / "VCNFix" / "VCNFix.lua", '''local mod = get_mod("VCNFix")

-- 保存一份未被其它 mod 包装过的原始查找函数，用于兜底
local base_lookup = nil
mod.on_init = function()
	local LM = rawget(_G, "LocalizationManager")
	if LM and type(LM._base_lookup) == "function" then
		base_lookup = LM._base_lookup
	end
end

local function esc_pattern(s)
	return (s:gsub("[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%1"))
end

local function apply_terms(text)
	for i = 1, #mod.terms do
		local t = mod.terms[i]
		if text:find(t.from, 1, true) then
			text = text:gsub(esc_pattern(t.from), function() return t.to end)
		end
	end
	return text
end

mod.on_all_mods_loaded = function()
	mod:dofile("scripts/mods/VCNFix/VCNFix_text")
	mod:hook(LocalizationManager, "_base_lookup", function(func, self, text_id)
		local text = func(self, text_id)
		if text == nil and base_lookup then
			text = base_lookup(self, text_id)
		end
		if type(text) == "string" then
			local fixed = mod.texts[text]
			if fixed then
				return fixed
			end
			return apply_terms(text)
		end
		return text
	end)
	mod:info("VCNFix loaded")
end
''')

write(SRC / "scripts" / "mods" / "VCNFix" / "VCNFix_data.lua", '''local mod = get_mod("VCNFix")

return {
	name = mod:localize("mod_name"),
	description = mod:localize("mod_description"),
	is_togglable = false,
	is_mutator = false,
}
''')

write(SRC / "scripts" / "mods" / "VCNFix" / "VCNFix_localization.lua", '''return {
	mod_name = {
		en = "Chinese Text Fix",
		zh = "中文文本修正",
	},
	mod_description = {
		en = "Fixes mistranslated Chinese text: swapped numbers in talent descriptions, missing translations, inconsistent terms.",
		zh = "修正官方简中的文本问题：天赋描述里的数字错位、漏译条目、术语不一致。",
	},
}
''')

# copy engine metadata used by the mod tools project (same as other mods ship)
meta_src = TT / "core" / "physx_metadata"
if meta_src.exists():
    dst = SRC / "core" / "physx_metadata"
    dst.mkdir(parents=True, exist_ok=True)
    for f in meta_src.glob("*.physx_metadata"):
        shutil.copy2(f, dst / f.name)

print("pairs", len(pairs), "terms", len(TERMS))
for p in sorted(SRC.rglob("*")):
    if p.is_file():
        print(" ", p.relative_to(SRC), p.stat().st_size)
