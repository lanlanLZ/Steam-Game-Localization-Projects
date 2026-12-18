/* vcn_min.c -- minimal, safe probe: two hooks, logging only.
 *
 * The eight-hook version crashed the game with 0xc0000095 during title-screen
 * load, before any draw was logged, so the fault is inside one of those hooks.
 * This version adds capability one step at a time so a crash always points at
 * the hook just added:
 *
 *   1. ID3D11Device::GetImmediateContext (device vtable 37)  -- find the real
 *      context, because engines that pass NULL to D3D11CreateDevice fetch it
 *      here, which is why the earlier patches saw no calls at all.
 *   2. ID3D11DeviceContext::PSSetShaderResources (context vtable 8) -- log the
 *      first few calls.  If this counter rises, the context identity is right
 *      and adding DrawIndexed/IA/Map next is safe.
 */

typedef void (STD *PFN_MIN_SRV)(void*, UINT, UINT, void* const*);
typedef void (STD *PFN_MIN_GETCTX)(void*, void**);

static PFN_MIN_SRV    g_min_orig[8];
static void*          g_min_ctx[8];
static u32            g_min_ctx_n;
static u32            g_min_calls;
static u32            g_min_logged;
static PFN_MIN_GETCTX g_min_orig_getctx;
static u32            g_min_getctx_calls;

static int min_index(void* self) {
    u32 i;
    for (i = 0; i < g_min_ctx_n; i++) {
        if (g_min_ctx[i] == self) return (int)i;
    }
    return -1;
}

static void STD min_hook_srv(void* self, UINT slot, UINT num, void* const* srv) {
    int idx = min_index(self);
    g_min_calls++;
    if (g_min_logged < 40 && srv && num > 0 && slot == 0) {
        char line[200];
        g_min_logged++;
        vcn_strcpy(line, "[min] srv call=");
        app_dec(line + vcn_strlen(line), g_min_calls);
        vcn_strcat(line, " num=");
        app_dec(line + vcn_strlen(line), num);
        vcn_strcat(line, " srv=");
        put_hex8(line + vcn_strlen(line), (u32)(unsigned long)srv[0]);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
    if (idx >= 0 && g_min_orig[idx]) {
        g_min_orig[idx](self, slot, num, srv);
    }
}

static void min_patch(void* ctx) {
    void** vt;
    unsigned long prot = 0;
    char line[200];
    if (!ctx || min_index(ctx) >= 0) return;
    if (g_min_ctx_n >= 8) return;
    vt = *(void***)ctx;
    if (!vt || !vt[8]) return;

    /* Critical: not every object handed to us as a "context" really is one.
     * The engine also passes its own wrapper objects, whose slot 8 holds a
     * small integer -- treating that as a function pointer made the game jump
     * to 0x10CA and die.  Only patch when the slot is a real d3d11 entry
     * point. */
    if (!in_d3d11(vt[8])) {
        vcn_strcpy(line, "[min] skipped non-d3d11 object ");
        put_hex8(line + vcn_strlen(line), (u32)(unsigned long)ctx);
        vcn_strcat(line, " slot8=");
        put_hex8(line + vcn_strlen(line), (u32)(unsigned long)vt[8]);
        vcn_strcat(line, "\r\n");
        log_str(line);
        return;
    }

    g_min_ctx[g_min_ctx_n] = ctx;
    g_min_orig[g_min_ctx_n] = (PFN_MIN_SRV)vt[8];
    g_min_ctx_n++;

    if (VirtualProtect(&vt[8], 4, PAGE_EXECUTE_READWRITE, &prot)) {
        vt[8] = (void*)min_hook_srv;
        VirtualProtect(&vt[8], 4, prot, &prot);
    }
    vcn_strcpy(line, "[min] context hooked ");
    put_hex8(line + vcn_strlen(line), (u32)(unsigned long)ctx);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static void STD min_hook_getctx(void* self, void** out) {
    g_min_getctx_calls++;
    if (g_min_orig_getctx) g_min_orig_getctx(self, out);
    {
        char line[200];
        vcn_strcpy(line, "[min] GetImmediateContext #");
        app_dec(line + vcn_strlen(line), g_min_getctx_calls);
        vcn_strcat(line, " -> ");
        put_hex8(line + vcn_strlen(line), (u32)(unsigned long)((out && *out) ? *out : 0));
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
    if (out && *out) min_patch(*out);
}

/* patch the device: only slot 37, and only if it really points into d3d11.dll */
static void min_device_patch(void* device) {
    void** vt;
    unsigned long prot = 0;
    if (!device) return;
    vt = *(void***)device;
    if (!vt || !vt[37]) return;
    if (!in_d3d11(vt[37])) {
        log_str("[min] slot 37 is not a d3d11 entry point, skipped\r\n");
        return;
    }
    if (!VirtualProtect(&vt[37], 4, PAGE_EXECUTE_READWRITE, &prot)) return;
    g_min_orig_getctx = (PFN_MIN_GETCTX)vt[37];
    vt[37] = (void*)min_hook_getctx;
    VirtualProtect(&vt[37], 4, prot, &prot);
    log_str("[min] device hooked (GetImmediateContext)\r\n");
}
