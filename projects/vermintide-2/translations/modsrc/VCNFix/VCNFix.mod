return {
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
