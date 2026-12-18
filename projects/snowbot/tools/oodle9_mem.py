import ctypes, os, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
off, csize, usize, out_path = int(sys.argv[1], 0), int(sys.argv[2], 0), int(sys.argv[3], 0), sys.argv[4]

lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')
lib.OodleCore_Plugins_SetAllocators.restype = None
lib.OodleCore_Plugins_SetAllocators.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
lib.OodleCore_Plugins_SetAllocators(ctypes.cast(msvcrt.malloc, ctypes.c_void_p),
                                    ctypes.cast(msvcrt.free, ctypes.c_void_p))

memsz = lib.OodleLZDecoder_MemorySizeNeeded
memsz.restype = ctypes.c_ssize_t
memsz.argtypes = [ctypes.c_int, ctypes.c_ssize_t]
fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]

data = open(PAK, 'rb').read()
payload = ctypes.create_string_buffer(data[off:off + csize], csize)
out = ctypes.create_string_buffer(usize + 65536)

for comp_id in (8, 9, 0):
    ms = memsz(comp_id, usize)
    print('compressor', comp_id, 'mem', ms, flush=True)
    if ms <= 0:
        continue
    mem = ctypes.create_string_buffer(ms)
    r = fn(ctypes.cast(payload, ctypes.c_void_p), csize, ctypes.cast(out, ctypes.c_void_p), usize,
           1, 0, 0, ctypes.cast(mem, ctypes.c_void_p), ms, 0)
    print(json.dumps({'compressor': comp_id, 'r': r, 'head': out.raw[:8].hex()}), flush=True)
    if r > 0:
        open(out_path, 'wb').write(out.raw[:r])
        print('saved', out_path, r)
        break
