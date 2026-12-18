/* vcn_drawx.c -- reach the contexts the engine actually draws through.
 *
 * Round 3 finding: the immediate context's vtable was patched successfully
 * (all entry points found) yet DrawIndexed / Draw / DrawIndexedInstanced were
 * never called.  Two explanations remain:
 *
 *   1. the game records commands on a *deferred* context (render thread), or
 *   2. it calls through ID3D11DeviceContext1..N, which are separate COM
 *      interfaces with their own vtables, so patching the base vtable has no
 *      effect on those calls.
 *
 * This file covers both: hook ID3D11Device::CreateDeferredContext (slot 27) and
 * QueryInterface for the newer context interfaces, then apply the same draw
 * vtable patches to every context we can get hold of.
 */

typedef HRESULT (STD *PFN_CREATE_DEFERRED)(void*, UINT, void**);
typedef void    (STD *PFN_GET_CTX)(void*, void**);
typedef HRESULT (STD *PFN_QI)(void*, const void*, void**);

static PFN_CREATE_DEFERRED g_orig_deferred;
static PFN_GET_CTX         g_orig_get_ctx;
static u32 g_ctx_patched;

/* ID3D11DeviceContext1/2 -- raw GUID bytes, in the exact on-the-wire order.
 * (Building these from u32/u16 halves by hand got the field order wrong once
 * already, so they are spelled out.) */
static const u8 g_iid_ctx1[16] = {
    0xaa, 0x6f, 0x2c, 0xbb, 0xfb, 0xb5, 0x82, 0x40,
    0x8e, 0x6e, 0x38, 0x85, 0xb5, 0xc3, 0xb4, 0x5b
};
static const u8 g_iid_ctx2[16] = {
    0x32, 0x5b, 0x0d, 0x42, 0x0c, 0xb9, 0xa4, 0x4d,
    0xbe, 0xf0, 0x35, 0x9f, 0x6a, 0x24, 0xa8, 0x3a
};

static void reach_context(void* ctx) {
    static void* seen[8];
    static u32 seen_n;
    u32 i;
    if (!ctx) return;
    for (i = 0; i < seen_n; i++) {
        if (seen[i] == ctx) return;          /* never patch the same object twice */
    }
    if (seen_n < 8) seen[seen_n++] = ctx;
    g_ctx_patched++;
    vcn_draw_init(ctx);

    /* walk the newer interfaces: each has its own vtable */
    for (i = 0; i < 2; i++) {
        const u8* iid = i ? g_iid_ctx2 : g_iid_ctx1;
        void* other = 0;
        void** vt;
        void** myvt;
        u32 s;
        myvt = *(void***)ctx;
        if (!myvt || !myvt[0]) continue;
        if (((PFN_QI)myvt[0])(ctx, (const void*)iid, &other) != 0 || !other) continue;

        vt = *(void***)other;
        if (!vt || vt == myvt) continue;
        for (s = 8; s <= 21; s++) {
            void** slot;
            unsigned long prot = 0;
            slot = &vt[s];
            if (!VirtualProtect(slot, 4, PAGE_EXECUTE_READWRITE, &prot)) continue;
            switch (s) {
            case 8:  vt[s] = (void*)hook_ctx_ps_srv; break;
            case 12: vt[s] = (void*)hook_ctx_draw_indexed; break;
            case 13: vt[s] = (void*)hook_ctx_draw; break;
            case 14: vt[s] = (void*)hook_ctx_map; break;
            case 15: vt[s] = (void*)hook_ctx_unmap; break;
            case 18: vt[s] = (void*)hook_ctx_ia_vb; break;
            case 20: vt[s] = (void*)hook_ctx_dii; break;
            case 21: vt[s] = (void*)hook_ctx_di; break;
            }
            VirtualProtect(slot, 4, prot, &prot);
        }
        {
            char line[160];
            vcn_strcpy(line, "[draw] patched interface ctx");
            app_dec(line + vcn_strlen(line), i + 1);
            vcn_strcat(line, "\r\n");
            log_str(line);
        }
    }
}

static HRESULT STD hook_create_deferred(void* self, UINT flags, void** out) {
    HRESULT hr = g_orig_deferred(self, flags, out);
    {
        char line[160];
        vcn_strcpy(line, "[draw] CreateDeferredContext hr=");
        app_dec(line + vcn_strlen(line), (u32)hr);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
    if (hr == 0 && out && *out) {
        reach_context(*out);
    }
    return hr;
}

/* ID3D11Device::GetImmediateContext -- engines that pass NULL to CreateDevice
 * fetch their context here, which is why our earlier patches never saw a draw */
static void STD hook_get_ctx(void* self, void** out) {
    g_orig_get_ctx(self, out);
    {
        char line[160];
        vcn_strcpy(line, "[draw] GetImmediateContext -> ");
        put_hex8(line + vcn_strlen(line), (u32)(unsigned long)((out && *out) ? *out : 0));
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
    if (out && *out) reach_context(*out);
}

static void vcn_drawx_init(void* device) {
    char line[200];
    if (!device) return;
    /* Only base-interface slots here.  Slot 38 would be
     * ID3D11Device1::CreateDeferredContext1, but when the engine holds a plain
     * ID3D11Device the vtable ends at 37 -- writing past it corrupts adjacent
     * memory (this crashed the game once with 0xc0000095). */
    patch_vtable_checked(device, 27, (void*)hook_create_deferred, (void**)&g_orig_deferred);
    patch_vtable_checked(device, 37, (void*)hook_get_ctx, (void**)&g_orig_get_ctx);
    vcn_strcpy(line, "[draw] device hooks deferred=");
    app_dec(line + vcn_strlen(line), g_orig_deferred ? 1u : 0u);
    vcn_strcat(line, " getctx=");
    app_dec(line + vcn_strlen(line), g_orig_get_ctx ? 1u : 0u);
    vcn_strcat(line, "\r\n");
    log_str(line);
}
