/* vcn_iat.c -- observe which files the game opens, by patching the main
 * module's import table for CreateFileA / CreateFileW.
 *
 * Why: the bundle font resources turned out not to be read at runtime, and a
 * full scan found no TrueType file anywhere in the game data.  The remaining
 * explanation is that the engine ships its own TTF parser and reads a font
 * from the system font directory.  If that is true, the open calls will show
 * it -- and the same hook can later redirect that read to a font of our own.
 *
 * Also logs the bundle files the game touches, which confirms on disk which
 * packages are actually loaded.
 */

#define VCN_LOG_LIMIT 300

static void* g_orig_cfa;
static void* g_orig_cfw;
static u32   g_file_logged;

static int ci_contains(const char* hay, const char* needle) {
    u32 i, j;
    if (!hay || !needle) return 0;
    for (i = 0; hay[i]; i++) {
        for (j = 0; needle[j]; j++) {
            char a = hay[i + j];
            char b = needle[j];
            if (a >= 'A' && a <= 'Z') a = (char)(a - 'A' + 'a');
            if (b >= 'A' && b <= 'Z') b = (char)(b - 'A' + 'a');
            if (a != b) break;
        }
        if (!needle[j]) return 1;
    }
    return 0;
}

static void log_file(const char* tag, const char* path) {
    char line[460];
    if (g_file_logged >= VCN_LOG_LIMIT || !path) return;
    if (!(ci_contains(path, "font") || ci_contains(path, ".ttf")
          || ci_contains(path, ".ttc") || ci_contains(path, ".otf")
          || ci_contains(path, "bundle") || ci_contains(path, ".stream"))) {
        return;
    }
    g_file_logged++;
    vcn_strcpy(line, "[file] ");
    vcn_strcat(line, tag);
    vcn_strcat(line, " ");
    {
        u32 k = 0;
        while (path[k] && k < 400) { line[vcn_strlen(line)] = path[k]; k++; line[vcn_strlen(line)] = 0; }
    }
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static HANDLE STD hook_cfa(const char* name, DWORD access, DWORD share, void* sa,
                           DWORD disp, DWORD flags, void* tmpl) {
    log_file("A", name);
    return ((HANDLE (STD *)(const char*, DWORD, DWORD, void*, DWORD, DWORD, void*))
            g_orig_cfa)(name, access, share, sa, disp, flags, tmpl);
}

static HANDLE STD hook_cfw(const unsigned short* name, DWORD access, DWORD share,
                           void* sa, DWORD disp, DWORD flags, void* tmpl) {
    char narrow[420];
    u32 k;
    if (name) {
        for (k = 0; k < 400 && name[k]; k++) narrow[k] = (char)name[k];
        narrow[k] = 0;
        log_file("W", narrow);
    }
    return ((HANDLE (STD *)(const unsigned short*, DWORD, DWORD, void*, DWORD, DWORD, void*))
            g_orig_cfw)(name, access, share, sa, disp, flags, tmpl);
}

static int streq(const char* a, const char* b) {
    while (*a && *a == *b) { a++; b++; }
    return *a == 0 && *b == 0;
}

/* patch one import-table entry inside the main module */
static void patch_iat_entry(u32* iat_slot, void* fn, void** old) {
    unsigned long prot = 0;
    if (!iat_slot) return;
    if (!VirtualProtect(iat_slot, 4, PAGE_EXECUTE_READWRITE, &prot)) return;
    if (old) *old = (void*)*iat_slot;
    *iat_slot = (u32)(unsigned long)fn;
    VirtualProtect(iat_slot, 4, prot, &prot);
}

static void vcn_iat_init(void) {
    u8* base = (u8*)GetModuleHandleA((const char*)0);
    u32 pe, imp_rva;
    u8* opt;
    u16 magic;
    u8* desc;
    u32 hits = 0;
    if (!base) return;
    pe = *(u32*)(base + 0x3C);
    opt = base + pe + 24;
    magic = *(u16*)opt;
    imp_rva = *(u32*)(opt + (magic == 0x10b ? 0x68 : 0x78));
    if (!imp_rva) return;
    desc = base + imp_rva;
    while (*(u32*)(desc + 12)) {                 /* Name != 0 */
        u32 oft = *(u32*)desc;
        u32 ft = *(u32*)(desc + 16);
        u32* names = (u32*)(base + (oft ? oft : ft));
        u32* iat = (u32*)(base + ft);
        u32 i = 0;
        while (names[i]) {
            u32 rva = names[i];
            if (!(rva & 0x80000000)) {
                char* fname = (char*)(base + rva + 2);
                if (streq(fname, "CreateFileA")) {
                    patch_iat_entry(&iat[i], (void*)hook_cfa, &g_orig_cfa);
                    hits++;
                } else if (streq(fname, "CreateFileW")) {
                    patch_iat_entry(&iat[i], (void*)hook_cfw, &g_orig_cfw);
                    hits++;
                }
            }
            i++;
        }
        desc += 20;
    }
    {
        char line[120];
        vcn_strcpy(line, "[iat] file hooks=");
        app_dec(line + vcn_strlen(line), hits);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
}
