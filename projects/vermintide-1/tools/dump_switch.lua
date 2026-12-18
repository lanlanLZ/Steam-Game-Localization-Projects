-- dump_switch.lua -- dump the UI element type dispatch table and its cases.
--
-- At vermintide.exe+0x458E10 the engine dispatches on a UI element type:
--     cmp ebx,1A
--     jmp dword ptr [ebx*4+00459024]
-- One of those 27 cases renders TEXT.  Finding it gives us the place where the
-- string, font and position are all available in one struct -- the ideal hook
-- point for a Chinese patch.
--
-- Run in CE (attached to vermintide.exe): Table -> Show Cheat Table Lua Script,
-- paste, Execute.  Output: __WORKSPACE__\_build\ce_switch.txt

local OUT = "__WORKSPACE__\\_build\\ce_switch.txt"
local TABLE_RVA = 0x459024
local CASES = 27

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
    local ok, res = pcall(fn, base + 0x458E10)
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

-- 1) read the jump table
w("=== jump table at base+0x459024")
local ok, bytes = pcall(readBytes, base + TABLE_RVA, CASES * 4, true)
local targets = {}
if ok and bytes then
  for i = 0, CASES - 1 do
    local b0, b1, b2, b3 = bytes[i * 4 + 1], bytes[i * 4 + 2], bytes[i * 4 + 3], bytes[i * 4 + 4]
    local addr = b0 + b1 * 256 + b2 * 65536 + b3 * 16777216
    targets[i] = addr
    w(string.format("  case %2d -> %08X   (vermintide+0x%X)", i, addr, addr - base))
  end
else
  w("  readBytes failed")
end

-- 2) disassemble the first instructions of each distinct case
local seen = {}
for i = 0, CASES - 1 do
  local addr = targets[i]
  if addr and addr ~= 0 and not seen[addr] then
    seen[addr] = true
    w("")
    w(string.format("=== case %d  target %08X", i, addr))
    local guard = 0
    local stop = addr + 160
    while addr < stop and guard < 60 do
      local ok2, text = pcall(disFn, addr)
      if not ok2 or type(text) ~= "string" or #text < 4 then break end
      w(string.format("%08X  %s", addr, text))
      addr = addr + size_of(text)
      guard = guard + 1
    end
  end
end

f:close()
showMessage("done -> " .. OUT)
