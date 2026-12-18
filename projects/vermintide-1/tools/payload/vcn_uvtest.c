/* vcn_uvtest.c -- does the text renderer take glyph UVs from the atlas resource
 * size, or from a hardcoded 512?
 *
 * The 512x512 font atlas is identified by an 8-point pixel signature, then
 * re-created at 1024x1024: the original pixels stay in the top-left quadrant and
 * everything else is zero.  Glyph records are left completely untouched, so the
 * only thing that changes is the texture's reported size.
 *
 * Reading the result:
 *   text shrinks and sits in the top-left of each glyph cell
 *       -> the renderer divides by the resource size, so a 768x3552 atlas with
 *          all 2,615 characters is possible
 *   text looks exactly as before
 *       -> 512 is baked into the renderer; UVs must come from patching, or the
 *          dynamic-slot cache has to be used instead
 *
 * v2: the atlas is 512x512 with 10 mip levels and format R8G8B8A8_TYPELESS.
 * Version 1 created a 1-mip texture, so the engine's 10-mip SRV failed with
 * E_INVALIDARG.  This version keeps the mip count and generates a real mip chain.
 * CreateShaderResourceView is also hooked so the exact requested desc is logged.
 *
 * Log goes next to the DLL: binaries\d3d11.log
 */
#include "win32_min.h"

__declspec(dllimport) int  STD VirtualProtect(void*, unsigned long, unsigned long, unsigned long*);
__declspec(dllimport) void* STD VirtualAlloc(void*, unsigned long, unsigned long, unsigned long);
__declspec(dllimport) int  STD VirtualFree(void*, unsigned long, unsigned long);

#define VCN_ATLAS        512
#define VCN_BIGW         512            /* width MUST stay 512: the renderer derives
                                         * the on-screen glyph size from it, so a
                                         * wider atlas shrinks all text */
#define VCN_BIGH         5312           /* 166 rows of 32px cells, room for 2,656 */
#define VCN_MEM_COMMIT   0x1000
#define VCN_MEM_RESERVE  0x2000
#define VCN_PAGE_RW      0x04
#define VCN_MEM_RELEASE  0x8000

static u32    g_inst;
static HANDLE g_log = INVALID_HANDLE_VALUE;
static void*  g_real;
static void*  g_pfn_create_device;
static void*  g_orig_ctd;
static void*  g_orig_csrv;
static u32    g_hits;
static u32    g_seen;
static u32    g_srv_logged;

static HANDLE log_open(void) {
    char path[520];
    DWORD n;
    if (g_log != INVALID_HANDLE_VALUE) return g_log;
    n = GetModuleFileNameA((HMODULE)(unsigned long)g_inst, path, 500);
    if (n == 0 || n >= 500) return INVALID_HANDLE_VALUE;
    if (vcn_iends_with(path, ".dll")) vcn_str_truncate(path, vcn_strlen(path) - 4);
    vcn_strcat(path, ".log");
    g_log = CreateFileA(path, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE,
                        (void*)0, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, (void*)0);
    return g_log;
}

static void log_str(const char* s) {
    HANDLE h = log_open();
    DWORD w = 0;
    if (h == INVALID_HANDLE_VALUE) return;
    WriteFile(h, s, (DWORD)vcn_strlen(s), &w, (void*)0);
}

static char* app_dec(char* p, u32 v) {
    char tmp[12];
    int n = 0, i;
    if (v == 0) { *p++ = '0'; *p = 0; return p; }
    while (v > 0) { tmp[n++] = (char)('0' + (v % 10)); v /= 10; }
    for (i = n - 1; i >= 0; i--) *p++ = tmp[i];
    *p = 0;
    return p;
}

static char* app_key(char* p, const char* key, u32 v) {
    vcn_strcpy(p, key);
    return app_dec(p + vcn_strlen(key), v);
}

/* ---------- d3d11 shapes ---------- */

typedef struct {
    u32 Width, Height, MipLevels, ArraySize, Format;
    u32 SampleCount, SampleQuality;
    u32 Usage, BindFlags, CPUAccessFlags, MiscFlags;
} TEX2D_DESC;

typedef struct { const void* pSysMem; u32 SysMemPitch; u32 SysMemSlicePitch; } SUBRES;

typedef struct {
    u32 Format;
    u32 ViewDimension;
    u32 MostDetailedMip;
    u32 MipLevels;
} SRV_DESC;

typedef long (STD* PFN_CD)(void*, UINT, void*, UINT, const UINT*, UINT, UINT,
                           void**, UINT*, void**);
typedef long (STD* PFN_CTD2)(void*, const TEX2D_DESC*, const SUBRES*, void**);
typedef long (STD* PFN_CSRV)(void*, void*, const SRV_DESC*, void**);

/* exact signature of the real font atlas (RGBA8, white RGB + alpha) */
static const u32 g_sig_idx[8] =
    { 3525, 19016, 53646, 77246, 98046, 126373, 147734, 186381 };
static const u8 g_sig_a[8] = { 214, 239, 240, 255, 255, 255, 255, 235 };

static int atlas_matches(const u8* d) {
    u32 i;
    for (i = 0; i < 8; i++) {
        const u8* p = d + g_sig_idx[i] * 4;
        if (p[0] != 255 || p[1] != 255 || p[2] != 255) return 0;
        if (p[3] != g_sig_a[i]) return 0;
    }
    return 1;
}

static void zero_fill(u8* p, u32 n) {
    u32 i;
    for (i = 0; i < n; i++) p[i] = 0;
}

static void patch_slot(void* obj, u32 slot, void* fn, void** orig) {
    void** vt = *(void***)obj;
    unsigned long old = 0;
    if (!vt) return;
    VirtualProtect(&vt[slot], 4, VCN_PAGE_RW, &old);
    if (orig) *orig = vt[slot];
    vt[slot] = fn;
    VirtualProtect(&vt[slot], 4, old, &old);
}

/* ---------- mip chain ---------- */

/* 2x2 box filter, RGBA8 in place from one level to the next */
static void down2(const u8* src, u32 sw, u32 sh, u8* dst, u32 dw, u32 dh) {
    u32 x, y;
    for (y = 0; y < dh; y++) {
        for (x = 0; x < dw; x++) {
            u32 sx = x * 2, sy = y * 2;
            const u8* p00 = src + (sy * sw + sx) * 4;
            const u8* p10 = p00 + 4;
            const u8* p01 = src + ((sy + 1) * sw + sx) * 4;
            const u8* p11 = p01 + 4;
            u8* d = dst + (y * dw + x) * 4;
            u32 c;
            for (c = 0; c < 4; c++)
                d[c] = (u8)((p00[c] + p10[c] + p01[c] + p11[c] + 2) >> 2);
        }
    }
}

/* ---------- the experiment ---------- */

static HRESULT STD hook_csrv(void* self, void* res, const SRV_DESC* d, void** out) {
    HRESULT hr = ((PFN_CSRV)g_orig_csrv)(self, res, d, out);
    if (g_srv_logged < 24 && d) {
        char line[220];
        char* p;
        g_srv_logged++;
        vcn_strcpy(line, "[srv] fmt=");
        p = app_dec(line + vcn_strlen(line), d->Format);
        p = app_key(p, " dim=", d->ViewDimension);
        p = app_key(p, " mip0=", d->MostDetailedMip);
        p = app_key(p, " mips=", d->MipLevels);
        p = app_key(p, " res=", (u32)(unsigned long)res);
        p = app_key(p, " hr=", (u32)hr);
        vcn_strcat(p, "\r\n");
        log_str(line);
    }
    return hr;
}

static HRESULT STD hook_ctd(void* self, const TEX2D_DESC* desc,
                            const SUBRES* init, void** out) {
    char line[300];
    char* p;

    if (g_seen < 40 && desc && desc->Width == VCN_ATLAS && desc->Height == VCN_ATLAS) {
        g_seen++;
        vcn_strcpy(line, "[uv] 512x512 tex fmt=");
        p = app_dec(line + vcn_strlen(line), desc->Format);
        p = app_key(p, " mips=", desc->MipLevels);
        p = app_key(p, " usage=", desc->Usage);
        p = app_key(p, " bind=", desc->BindFlags);
        p = app_key(p, " init=", init ? 1u : 0u);
        vcn_strcat(p, "\r\n");
        log_str(line);
    }

    if (desc && desc->Width == VCN_ATLAS && desc->Height == VCN_ATLAS
            && init && init[0].pSysMem
            && atlas_matches((const u8*)init[0].pSysMem)) {
        u32 levels = desc->MipLevels ? desc->MipLevels : 1u;
        u32 total = 0;
        u32 w = VCN_BIGW, h = VCN_BIGH;
        u32 i;
        u8* chain;
        SUBRES* sub;

        log_str("[uv] ATLAS MATCH -- rebuilding as 512x5312\r\n");
        for (i = 0; i < levels; i++) {
            total += w * h * 4;
            w = w > 1 ? (w >> 1) : 1;
            h = h > 1 ? (h >> 1) : 1;
        }
        chain = (u8*)VirtualAlloc((void*)0, total, VCN_MEM_COMMIT | VCN_MEM_RESERVE, VCN_PAGE_RW);
        sub = (SUBRES*)VirtualAlloc((void*)0, levels * sizeof(SUBRES) + 64,
                                    VCN_MEM_COMMIT | VCN_MEM_RESERVE, VCN_PAGE_RW);
        if (chain && sub) {
            TEX2D_DESC d2;
            HRESULT hr;
            u32 r, off, cw = VCN_BIGW, ch = VCN_BIGH;
            const u8* src = (const u8*)init[0].pSysMem;

            zero_fill(chain, total);
            for (r = 0; r < VCN_ATLAS; r++) {
                const u8* s = src + r * VCN_ATLAS * 4;
                u8* d = chain + r * VCN_BIGW * 4;
                u32 c;
                for (c = 0; c < VCN_ATLAS * 4; c++) d[c] = s[c];
            }
            off = 0;
            for (i = 0; i < levels; i++) {
                u32 nw = cw > 1 ? (cw >> 1) : 1;
                u32 nh = ch > 1 ? (ch >> 1) : 1;
                sub[i].pSysMem = chain + off;
                sub[i].SysMemPitch = cw * 4;
                sub[i].SysMemSlicePitch = 0;
                if (i + 1 < levels) down2(chain + off, cw, ch, chain + off + cw * ch * 4, nw, nh);
                off += cw * ch * 4;
                cw = nw; ch = nh;
            }

            /* field-by-field: a struct assignment makes TCC emit a memmove call */
            d2.Width = VCN_BIGW;
            d2.Height = VCN_BIGH;
            d2.MipLevels = levels;
            d2.ArraySize = desc->ArraySize;
            d2.Format = desc->Format;
            d2.SampleCount = 1;
            d2.SampleQuality = 0;
            d2.Usage = desc->Usage;
            d2.BindFlags = desc->BindFlags;
            d2.CPUAccessFlags = 0;
            d2.MiscFlags = desc->MiscFlags;

            hr = ((PFN_CTD2)g_orig_ctd)(self, &d2, sub, out);
            vcn_strcpy(line, "[uv] big hr=");
            p = app_dec(line + vcn_strlen(line), (u32)hr);
            p = app_key(p, " mips=", levels);
            p = app_key(p, " tex=", (u32)(out && *out ? (u32)(unsigned long)*out : 0u));
            vcn_strcat(p, "\r\n");
            log_str(line);
            VirtualFree(chain, 0, VCN_MEM_RELEASE);
            VirtualFree(sub, 0, VCN_MEM_RELEASE);
            if ((u32)hr <= 0x7FFFFFFFu && out && *out) {
                g_hits++;
                return hr;
            }
        } else {
            log_str("[uv] VirtualAlloc failed\r\n");
            if (chain) VirtualFree(chain, 0, VCN_MEM_RELEASE);
            if (sub) VirtualFree(sub, 0, VCN_MEM_RELEASE);
        }
    }
    return ((PFN_CTD2)g_orig_ctd)(self, desc, init, out);
}

/* ---------- entry points ---------- */

static int load_real(void) {
    char dir[300];
    char path[340];
    UINT n;
    if (g_pfn_create_device) return 1;
    n = GetSystemDirectoryA(dir, 290);
    if (n == 0) { log_str("[uv] no system dir\r\n"); return 0; }
    vcn_strcpy(path, dir);
    vcn_strcat(path, "\\d3d11.dll");
    g_real = LoadLibraryA(path);
    if (!g_real) { log_str("[uv] LoadLibrary d3d11 failed\r\n"); return 0; }
    g_pfn_create_device = GetProcAddress((HMODULE)g_real, "D3D11CreateDevice");
    if (!g_pfn_create_device) { log_str("[uv] no D3D11CreateDevice\r\n"); return 0; }
    return 1;
}

__declspec(dllexport) HRESULT STD D3D11CreateDevice(
    void* adapter, UINT driver_type, void* software, UINT flags,
    const UINT* feature_levels, UINT num_levels, UINT sdk_version,
    void** device, UINT* feature_level, void** context)
{
    HRESULT hr;
    log_str("[uv] D3D11CreateDevice called\r\n");
    if (!load_real()) return (HRESULT)0x80004005L;
    hr = ((PFN_CD)g_pfn_create_device)(adapter, driver_type, software, flags,
                                       feature_levels, num_levels, sdk_version,
                                       device, feature_level, context);
    if ((u32)hr <= 0x7FFFFFFFu && device && *device && !g_orig_ctd) {
        patch_slot(*device, 5, (void*)hook_ctd, &g_orig_ctd);
        patch_slot(*device, 7, (void*)hook_csrv, &g_orig_csrv);
        log_str(g_orig_ctd ? "[uv] CreateTexture2D hooked\r\n" : "[uv] no ctd slot\r\n");
        log_str(g_orig_csrv ? "[uv] CreateShaderResourceView hooked\r\n" : "[uv] no csrv slot\r\n");
    }
    return hr;
}

int STD _dllstart(HINSTANCE inst, DWORD reason, void* reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        g_inst = (u32)(unsigned long)inst;
        log_str("[uv] attached\r\n");
    }
    return 1;
}
