"""Build a probe mod that records what the engine actually asks the localiser for.

It does not change any text: it wraps lookup, writes the first N distinct request
strings to a log, and returns the original result.  Comparing that log against
our dictionary tells us the real match rate before we invest in font work.
"""
import json
import os
import sys
import zipfile

OUT = r"__WORKSPACE__\_build\VCNProbe.mod"
LOG = r"__WORKSPACE__\_build\probe_keys.txt"

LUA = r'''-- VCNProbe: record localiser requests, change nothing.
local OUT = [[%s]]
local CAP = 4000

local fh = io.open(OUT, "w")
local seen, count = {}, 0

local ud = Managers and Managers.localizer and Managers.localizer._localizer
if ud == nil then return end
local mt = getmetatable(ud)
local idx = type(mt) == "table" and (mt.__index or mt) or nil
if type(idx) ~= "table" or type(idx.lookup) ~= "function" then return end

local old = idx.lookup
idx.lookup = function(self, s, ...)
    local r = old(self, s, ...)
    if count < CAP then
        local key = tostring(s) .. "\t" .. tostring(r)
        if not seen[key] then
            seen[key] = true
            count = count + 1
            if fh then fh:write(key .. "\n"); fh:flush() end
        end
    end
    return r
end
''' % LOG

CONFIG = {
    "mod_name": "VCNProbe",
    "version": "1.0.0",
    "author": "dsh",
    "patch": ["patch/probe"],
}


def main():
    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("config.json", json.dumps(CONFIG, indent="\t", ensure_ascii=False))
        z.writestr("patch/probe.lua", LUA)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")
    print("log will be written to", LOG)
    return 0


if __name__ == "__main__":
    sys.exit(main())
