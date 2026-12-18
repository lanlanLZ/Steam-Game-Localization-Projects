"""Build the text-keyed fix .mod (exact-string fixes + term substitutions)."""
import csv
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
OUT = ROOT / "fixmod"
OUT.mkdir(exist_ok=True)

pairs = []  # (current_zh, fixed_zh, note)

for r in csv.DictReader((ROOT / "review" / "placeholder_order_fixes.csv").open(encoding="utf-8-sig")):
    pairs.append((r["zh_current"], r["zh_fixed"], f'fix #{r["id"]}'))

pairs += [
    ("……对对对，我们都会死的。但是众生皆有一死啊，亲爱的们1",
     "……对对对，我们都会死的。但是众生皆有一死啊，亲爱的们！", "number #24"),
    ("英雄们在升到5级、10级、15级以及20级时，将会解锁天赋点。天赋可在基地进行变更。",
     "英雄们在升到5级、10级、15级、20级以及25级时，将会解锁天赋点。天赋可在要塞进行变更。", "number #25"),
    ("使用荆棘姐刺妹造成2000次流血伤害。",
     "使用荆棘姐妹造成2000次流血伤害。", "typo"),
    ("人类玩意儿能从100条尾巴之外闻到你的味道。",
     "人类玩意儿能从100个身位之外闻到你的味道。", "mistranslation"),
]

for r in csv.DictReader((ROOT / "review" / "untranslated_fixes.csv").open(encoding="utf-8-sig")):
    pairs.append((r["en"], r["zh"], "untranslated"))

# 3) term-level label unification (whole-string matches, safe)
pairs += [
    ("躲避", "闪避", "label: Dodge"),
    ("福利", "恩惠", "label: Boons"),
    ("定制", "自定义", "label: Custom"),
    ("地主", "旱鸭子", "label: Landlubber"),
    ("推", "推搡", "label: Push"),
    ("%s已绑定到%s", "%s已绑定到“%s”", "label: keybind"),
    ("减少%.1f%%超载值过载的增加速度", "减少%.1f%%过载值的增加速度", "overcharge garble"),
    ("减少%.1f%%超载值过载的增加速度。", "减少%.1f%%过载值的增加速度。", "overcharge garble"),
    ("满耐力时推搡会增加推搡的力量与范围%d%%。", "满体力时推搡会增加推搡的力量与范围%d%%。", "stamina term"),
]

TERMS = [
    ("愤怒的巨魔", "胆汁巨魔"),
    ("同胞娜拉", "同族的娜拉"),
    ("阴沟鼠", "阴沟奔行鼠"),
    ("鼠特林机枪鼠", "机枪鼠"),
    ("次元火焰喷射器", "次元喷火鼠"),
    ("葛林姆尼尔之冠军勇士", "葛林姆尼尔的勇士"),
    ("道途守护者", "道路守护者"),
    ("毒气掷弹手", "毒气掷弹鼠"),
    ("光辉遗产", "光辉继承"),
    ("拉诺德的大惊喜", "拉诺德的爆炸性惊喜"),
    ("食腐动物", "拾荒者"),
    ("完成一周活动", "完成每周活动"),
    ("超载", "过载"),
    ("毒气掷弹手", "毒气掷弹鼠"),
]


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


fix_lines = "\n".join(
    f'\t["{esc(cur)}"] = "{esc(fixed)}", -- {note}' for cur, fixed, note in pairs
)
term_lines = "\n".join(f'\t{{ from = "{esc(a)}", to = "{esc(b)}" }},' for a, b in TERMS)

body = f'''-- VCNFix（测试版）
-- 1) fixes：整串替换，修参数错位/错字
-- 2) terms：术语统一（子串替换）
-- 只读 hook，不改游戏数据。

local fixes = {{
{fix_lines}
}}

local terms = {{
{term_lines}
}}

local function esc_pattern(s)
	local out = s:gsub("[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%1")
	return out
end

local function apply_terms(text)
	for i = 1, #terms do
		local t = terms[i]
		if text:find(t.from, 1, true) then
			text = text:gsub(esc_pattern(t.from), function() return t.to end)
		end
	end
	return text
end

local function install()
	local LM = rawget(_G, "LocalizationManager")
	if not LM or LM.__vcnfix then
		return LM ~= nil
	end
	local orig = LM._base_lookup
	if type(orig) ~= "function" then
		return false
	end
	LM.__vcnfix = true
	LM._base_lookup = function(self, text_id)
		local text = orig(self, text_id)
		if type(text) == "string" then
			local fixed = fixes[text]
			if fixed then
				return fixed
			end
			return apply_terms(text)
		end
		return text
	end
	if type(print) == "function" then
		print("[VCNFIX] installed, fixes=" .. tostring({len(pairs)}) .. " terms=" .. tostring({len(TERMS)}))
	end
	return true
end

return {{
	run = function()
		if not install() then
			local old = rawget(_G, "Localize")
			if type(old) == "function" then
				rawset(_G, "Localize", function(...)
					install()
					return old(...)
				end)
			end
		end
		new_mod("skip_intro", {{
			mod_script       = "scripts/mods/skip_intro/skip_intro",
			mod_data         = "scripts/mods/skip_intro/skip_intro_data",
			mod_localization = "scripts/mods/skip_intro/skip_intro_localization"
		}})
	end,
	packages = {{
		"resource_packages/skip_intro/skip_intro"
	}}
}}
'''

(OUT / "VCNFix.mod").write_text(body, encoding="utf-8")
print(f"fixes={len(pairs)} terms={len(TERMS)} bytes={len(body.encode('utf-8'))}")
