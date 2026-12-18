-- dump_frames.lua -- disassemble the engine frames found in the call stack.
--
-- The probe recorded this chain for every texture-set during UI rendering:
--   007E0776 (d3d state cache) <- 007D5FB5 <- 007D8C1C <- 007D7AA6
--   <- 007AEE6C <- 004E3ECC <- 00457B28 <- 00458E4C <- 0045C7A0
-- This dumps disassembly around each of them so the text path can be read.
--
-- Run in CE (attached to vermintide.exe): Table -> Show Cheat Table Lua Script,
-- paste, Execute.  Output: __WORKSPACE__\_build\ce_frames.txt

local OUT = "__WORKSPACE__\\_build\\ce_frames.txt"

local f = io.open(OUT, "w")
if f == nil then
  showMessage("cannot write " .. OUT)
  return
end
local function w(s) f:write(s .. "\n") end

if getOpenedProcessID() == 0 then
  showMessage("attach to vermintide.exe first")
  f:close()
  return
end
local base = getAddress("vermintide.exe")
if base == 0 then
  showMessage("vermintide.exe not found")
  f:close()
  return
end
w(string.format("-- base=%08X", base))

local disFn = nil
for _, n in ipairs({ "disassemble", "Disassemble", "disasm" }) do
  local fn = _G[n]
  if type(fn) == "function" then
    local ok, res = pcall(fn, base + 0x3D5FB5)
    if ok and type(res) == "string" and #res > 2 then
      disFn = fn
      w("-- api: " .. n)
      break
    end
  end
end
if disFn == nil then
  showMessage("no disassembler available from Lua")
  f:close()
  return
end

-- CE returns "ADDR - BYTES - instruction" without a length, so derive the
-- instruction size from the byte block; stepping by 1 desynchronises it.
local function size_of(text)
  local hex = text:match("%-%s*([%x][%x ]*)%-%s")
  local n = 0
  if hex then
    for _ in hex:gmatch("%x%x") do n = n + 1 end
  end
  if n <= 0 then n = 1 end
  return n
end

local targets = {
  { 0x3D5FB5, "frame1" },
  { 0x3D8C1C, "frame2" },
  { 0x3D7AA6, "frame3" },
  { 0x3AEE6C, "frame4" },
  { 0x0E3ECC, "frame5-engine" },
  { 0x057B28, "frame6-ui" },
  { 0x058E4C, "frame7-ui" },
  { 0x05C7A0, "frame8-ui" },
}

for _, t in ipairs(targets) do
  local start = base + t[1] - 64
  w(string.format(""))
  w(string.format("=== %s  base+0x%X (=%08X), 200 bytes before the frame", t[2], t[1], base + t[1]))
  local addr = start
  local stop = base + t[1] + 120
  local guard = 0
  while addr < stop and guard < 200 do
    local ok, text = pcall(disFn, addr)
    if not ok or type(text) ~= "string" or #text < 4 then break end
    local mark = ""
    if addr == base + t[1] then mark = "   <== frame" end
    w(string.format("%08X  %s%s", addr, text, mark))
    addr = addr + size_of(text)
    guard = guard + 1
  end
end

f:close()
showMessage("done -> " .. OUT)
