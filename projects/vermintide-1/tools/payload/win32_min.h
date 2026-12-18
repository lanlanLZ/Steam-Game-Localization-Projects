/* Minimal Win32 declarations for TCC-built payloads.
 *
 * CE's bundled TinyCC build is usable but:
 *   - `__stdcall` is NOT a keyword (only __attribute__((stdcall)) works)
 *   - CE's own winapi headers blow up on winnt.h inline asm
 *   - there is no libtcc1-32.a, so we link with -nostdlib and declare
 *     every imported function ourselves (TCC turns these into PE imports)
 *   - there is no C runtime: no malloc/printf/string.h helpers
 *
 * So: no includes, no CRT. Plain data types, plain Win32 calls.
 */
#ifndef VCN_WIN32_MIN_H
#define VCN_WIN32_MIN_H

#define STD __attribute__((stdcall))

typedef unsigned char      u8;
typedef unsigned short     u16;
typedef unsigned int       u32;
typedef int                i32;
typedef long               HRESULT;
typedef void*              HANDLE;
typedef void*              HMODULE;
typedef void*              HINSTANCE;
typedef void*              HWND;
typedef unsigned long      DWORD;
typedef int                BOOL;
typedef unsigned int       UINT;
typedef char*              LPSTR;
typedef const char*        LPCSTR;

#define INVALID_HANDLE_VALUE ((HANDLE)(long)-1)
#define FILE_APPEND_DATA        4
#define FILE_SHARE_READ         1
#define FILE_SHARE_WRITE        2
#define OPEN_ALWAYS             4
#define FILE_ATTRIBUTE_NORMAL   0x80
#define DLL_PROCESS_ATTACH      1

/* ---- kernel32 ---- */
__declspec(dllimport) HANDLE  STD CreateFileA(LPCSTR, DWORD, DWORD, void*, DWORD, DWORD, void*);
__declspec(dllimport) BOOL    STD WriteFile(HANDLE, const void*, DWORD, DWORD*, void*);
__declspec(dllimport) BOOL    STD CloseHandle(HANDLE);
__declspec(dllimport) int     STD lstrlenA(LPCSTR);
__declspec(dllimport) HMODULE STD LoadLibraryA(LPCSTR);
__declspec(dllimport) HMODULE STD GetModuleHandleA(LPCSTR);
__declspec(dllimport) void*   STD GetProcAddress(HMODULE, LPCSTR);
__declspec(dllimport) UINT    STD GetSystemDirectoryA(LPSTR, UINT);
__declspec(dllimport) DWORD   STD GetModuleFileNameA(HMODULE, LPSTR, DWORD);
__declspec(dllimport) HANDLE  STD GetCurrentProcess(void);
__declspec(dllimport) void    STD Sleep(DWORD);
__declspec(dllimport) DWORD   STD GetLastError(void);

/* ---- tiny string helpers (no CRT) ---- */
static unsigned int vcn_strlen(const char* s) { unsigned int n = 0; while (s[n]) n++; return n; }

static void vcn_strcpy(char* d, const char* s) { while ((*d++ = *s++)) ; }

static void vcn_strcat(char* d, const char* s) {
    while (*d) d++;
    while ((*d++ = *s++)) ;
}

static char vcn_lower(char c) { return (c >= 'A' && c <= 'Z') ? (char)(c + 32) : c; }

static int vcn_iends_with(const char* s, const char* suffix) {
    unsigned int ls = vcn_strlen(s), lf = vcn_strlen(suffix), i;
    if (lf > ls) return 0;
    for (i = 0; i < lf; i++)
        if (vcn_lower(s[ls - lf + i]) != vcn_lower(suffix[i])) return 0;
    return 1;
}

static void vcn_str_truncate(char* s, unsigned int n) { s[n] = 0; }

#endif /* VCN_WIN32_MIN_H */
