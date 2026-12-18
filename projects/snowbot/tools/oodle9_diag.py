import ctypes, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
v = sys.argv[1]

lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')
lib.OodleCore_Plugins_SetAllocators.restype = None
lib.OodleCore_Plugins_SetAllocators.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
lib.OodleCore_Plugins_SetAllocators(ctypes.cast(msvcrt.malloc, ctypes.c_void_p),
                                    ctypes.cast(msvcrt.free, ctypes.c_void_p))

getc = lib.OodleLZ_GetChunkCompressor
getc.restype = ctypes.c_int
getc.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.POINTER(ctypes.c_ssize_t)]

memsz = lib.OodleLZDecoder_MemorySizeNeeded
memsz.restype = ctypes.c_ssize_t
memsz.argtypes = [ctypes.c_int, ctypes.c_ssize_t]

fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t

data = open(PAK, 'rb').read()
off, csize, usize = 0x924849, 9199, 17196
payload = ctypes.create_string_buffer(data[off:off + csize], csize)
p = ctypes.cast(payload, ctypes.c_void_p)
used = ctypes.c_ssize_t(0)
comp = getc(p, csize, ctypes.byref(used))
print('chunk compressor:', comp, 'used:', used.value, flush=True)

ms = memsz(max(comp, 8), usize)
mem = ctypes.create_string_buffer(max(ms, 1))
out = ctypes.create_string_buffer(usize + 65536)
O = ctypes.cast(out, ctypes.c_void_p)
M = ctypes.cast(mem, ctypes.c_void_p)
if v == '9':
    r = fn(p, csize, O, usize, 0, 0, M, ms, 0)
elif v == '10':
    r = fn(p, csize, O, usize, 1, 0, 0, M, ms, 0)
elif v == '11':
    r = fn(p, csize, O, usize, 1, 0, 0, M, ms, 0, 0)
else:
    r = fn(p, csize, O, usize, 1, 0, 0, M, ms, 0, 0, 0)
print(json.dumps({'v': v, 'r': r, 'head': out.raw[:8].hex()}))
