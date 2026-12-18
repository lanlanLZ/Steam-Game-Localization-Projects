-- dump_text_code.lua -- run inside Cheat Engine's Lua console.
--
-- v2: the previous version assumed CE's Lua exposes disassemble().  It does
-- not on every build, and it silently produced nothing (empty output).  This
-- version probes several API names and always falls back to dumping raw bytes,
-- which can be decoded offline.
--
-- How to run:
--   1. Game running, CE attached to vermintide.exe.
--   2. Table -> Show Cheat Table Lua Script, paste, Execute.
--   3. Send back  __WORKSPACE__\_build\ce_text_code.txt

local OUT = "__WORKSPACE__\\_build\\ce_text_code.txt"

local f = io.open(OUT, "w")
if f == nil then
  showMessage("cannot write " .. OUT)
  return
end
local function w(s) f:write(s .. "\n") end

if getOpenedProcessID() == 0 then
  showMessage("CE is not attached to a process. Open vermintide.exe first.")
  f:close()
  return
end

local base = getAddress("vermintide.exe")
if base == 0 then
  showMessage("vermintide.exe not found")
  f:close()
  return
end
w(string.format("-- pid=%d base=%08X", getOpenedProcessID(), base))

local function hexdump(from, count, tag)
  w(string.format("=== %s  %08X .. %08X", tag, from, from + count))
  local ok, bytes = pcall(readBytes, from, count, true)
  if not ok or bytes == nil then
    w("  readBytes failed")
    return
  end
  local line, start = {}, from
  for i = 1, #bytes do
    line[#line + 1] = string.format("%02X", bytes[i])
    if i % 16 == 0 then
      w(string.format("%08X  %s", start + i - 16, table.concat(line, " ")))
      line = {}
    end
  end
  if #line > 0 then
    w(string.format("%08X  %s", start + count - #line, table.concat(line, " ")))
  end
end

-- find which disassembler API (if any) this CE build exposes
local disName, disFn = nil, nil
for _, n in ipairs({ "disassemble", "Disassemble", "disasm" }) do
  local fn = _G[n]
  if type(fn) == "function" then
    local ok, res = pcall(fn, base + 0x3E0776)
    if ok and type(res) == "string" and #res > 2 then
      disName, disFn = n, fn
      break
    end
  end
end
w("-- disassembler API: " .. tostring(disName))

local function try_dis(from, count, tag)
  if disFn == nil then return false end
  w(string.format("=== %s (disassembly)", tag))
  local addr = from
  local emitted = 0
  local misses = 0
  while addr < from + count and emitted < 400 do
    local ok, text = pcall(disFn, addr)
    if not ok or type(text) ~= "string" or #text < 4 then
      misses = misses + 1
      if misses > 4 then return emitted > 3 end
      addr = addr + 1
    else
      -- CE returns a string like "007E06B6 - 8B 7D 0C  - mov edi,[ebp+0C]".
      -- The instruction length is not returned, so derive it from the byte
      -- block in the middle; stepping by 1 otherwise desynchronises the
      -- decoder and every following line is garbage.
      local hex = text:match("%-%s*([%x][%x ]*)%-%s")
      local size = 0
      if hex then
        for _ in hex:gmatch("%x%x") do size = size + 1 end
      end
      if size <= 0 then size = 1 end
      w(string.format("%08X  %s", addr, text))
      addr = addr + size
      emitted = emitted + 1
      misses = 0
    end
  end
  return emitted > 3
end

-- 1) the text draw setup call site
if not try_dis(base + 0x3E0776 - 192, 384, "around base+0x3E0776") then
  hexdump(base + 0x3E0776 - 512, 2048, "raw around base+0x3E0776")
end

-- 2) the atlas creation site
if not try_dis(base + 0x3E6EFE, 256, "from base+0x3E6EFE") then
  hexdump(base + 0x3E6EFE - 256, 1024, "raw around base+0x3E6EFE")
end

f:close()
showMessage("done -> " .. OUT)
