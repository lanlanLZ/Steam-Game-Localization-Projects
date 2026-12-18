-- dump_handlers.lua -- disassemble the UI element-type handlers.
--
-- The dispatch at vermintide.exe+0x458E10 switches on the element type and
-- calls one handler per type, passing the element struct in edx.  One of these
-- handles TEXT; finding it gives us the string/font/position in one place.
--
-- Run in CE (attached to vermintide.exe). Output:
--   __WORKSPACE__\_build\ce_handlers.txt

local OUT = "__WORKSPACE__\\_build\\ce_handlers.txt"

local HANDLERS = {
  { 0x457830, "case2" },  { 0x457890, "case3" },  { 0x4583C0, "case4" },
  { 0x457A40, "case5" },  { 0x458000, "case6" },  { 0x457A90, "case7" },
  { 0x4580B0, "case8" },  { 0x4579A0, "case9" },  { 0x4C1B00, "case10" },
  { 0x457900, "case11" }, { 0x4578C0, "case12" }, { 0x76F730, "case14" },
  { 0x457CB0, "case15" }, { 0x457B30, "case16" }, { 0x457B90, "case17" },
  { 0x457B60, "case18" }, { 0x7AE1B0, "case19" }, { 0x457FA0, "case22" },
  { 0x457FC0, "case23" }, { 0x7B0E00, "case25" },
}

local f = io.open(OUT, "w")
if f == nil then showMessage("cannot write " .. OUT) return end
local function w(s) f:write(s .. "\n") end

if getOpenedProcessID() == 0 then
  showMessage("attach to vermintide.exe first"); f:close(); return
end
local base = getAddress("vermintide.exe")
if base == 0 then showMessage("no module"); f:close(); return end
w(string.format("-- base=%08X", base))

local disFn = nil
for _, n in ipairs({ "disassemble", "Disassemble", "disasm" }) do
  local fn = _G[n]
  if type(fn) == "function" then
    local ok, res = pcall(fn, base + 0x457A90)
    if ok and type(res) == "string" and #res > 2 then disFn = fn break end
  end
end
if disFn == nil then showMessage("no disassembler"); f:close(); return end

local function size_of(text)
  local hex = text:match("%-%s*([%x][%x ]*)%-%s")
  local n = 0
  if hex then for _ in hex:gmatch("%x%x") do n = n + 1 end end
  if n <= 0 then n = 1 end
  return n
end

for _, h in ipairs(HANDLERS) do
  local start = base + h[1]
  w("")
  w(string.format("=== %s  entry %08X", h[2], start))
  local addr = start
  local guard = 0
  local stop = start + 320
  while addr < stop and guard < 130 do
    local ok, text = pcall(disFn, addr)
    if not ok or type(text) ~= "string" or #text < 4 then break end
    -- stop once the function returns (ret / ret n)
    w(string.format("%08X  %s", addr, text))
    if text:find("ret ") or text:find("^ret") then break end
    addr = addr + size_of(text)
    guard = guard + 1
  end
end

f:close()
showMessage("done -> " .. OUT)
