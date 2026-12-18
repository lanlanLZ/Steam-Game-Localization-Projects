-- dump_switch2.lua -- disassemble the UI element-type dispatch cases.
--
-- v1 read the jump table at "base + 0x459024", but 0x459024 is already the
-- absolute address (RVA 0x59024), so it read from base+0x459024 and produced
-- garbage.  The corrected table location is base + 0x59024; its entries are
-- absolute code addresses (0x00458FB9, 0x00458F59, ...).
--
-- Run in CE (attached to vermintide.exe). Output:
--   __WORKSPACE__\_build\ce_switch2.txt

local OUT = "__WORKSPACE__\\_build\\ce_switch2.txt"
local TABLE_RVA = 0x59024
local CASES = 27

local f = io.open(OUT, "w")
if f == nil then showMessage("cannot write " .. OUT) return end
local function w(s) f:write(s .. "\n") end

if getOpenedProcessID() == 0 then
  showMessage("attach to vermintide.exe first"); f:close(); return
end
local base = getAddress("vermintide.exe")
if base == 0 then showMessage("no module"); f:close(); return end
w(string.format("-- base=%08X table=%08X", base, base + TABLE_RVA))

local disFn = nil
for _, n in ipairs({ "disassemble", "Disassemble", "disasm" }) do
  local fn = _G[n]
  if type(fn) == "function" then
    local ok, res = pcall(fn, base + 0x58E10)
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

local ok, bytes = pcall(readBytes, base + TABLE_RVA, CASES * 4, true)
if not ok or not bytes then
  w("readBytes failed"); f:close(); return
end

local targets = {}
for i = 0, CASES - 1 do
  local b0, b1, b2, b3 = bytes[i * 4 + 1], bytes[i * 4 + 2], bytes[i * 4 + 3], bytes[i * 4 + 4]
  targets[i] = b0 + b1 * 256 + b2 * 65536 + b3 * 16777216
  w(string.format("case %2d -> %08X", i, targets[i]))
end

local seen = {}
for i = 0, CASES - 1 do
  local addr = targets[i]
  if addr and addr > 0x400000 and addr < 0x1000000 and not seen[addr] then
    seen[addr] = true
    w("")
    w(string.format("=== case %d  target %08X", i, addr))
    local guard = 0
    local stop = addr + 220
    while addr < stop and guard < 90 do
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
