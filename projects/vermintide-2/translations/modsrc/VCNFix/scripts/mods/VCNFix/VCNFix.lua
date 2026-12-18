local mod = get_mod("VCNFix")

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
