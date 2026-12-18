// ACCNDeploy - installer/uninstaller for the Alchemist's Castle CN patch.
// usage:
//   ACCNDeploy.exe find
//   ACCNDeploy.exe install <payloadDir> [--game=<dir>] [--force]
//   ACCNDeploy.exe uninstall [--game=<dir>]
// Payload layout mirrors the game folder, e.g. payload/AC_Data/Managed/ACChinese.dll
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using Microsoft.Win32;

class ACCNDeploy
{
    const string GAME_FOLDER = "Alchemist's Castle";
    const string BACKUP_NAME = "_AC_CN_Backup";
    const string GAME_EXE = "AC.exe";
    const string ANCHOR = "AC_Data\\Managed\\Assembly-CSharp.dll";

    static int Main(string[] args)
    {
        try
        {
            if (args.Length == 0) { Help(); return 2; }
            string cmd = args[0].ToLowerInvariant();
            string payload = null, game = null;
            bool force = false;
            var rest = new List<string>();
            for (int i = 1; i < args.Length; i++)
            {
                string a = args[i];
                if (a.StartsWith("--game=")) game = a.Substring(7).Trim('"');
                else if (a == "--force") force = true;
                else rest.Add(a);
            }
            if (rest.Count > 0) payload = rest[0];

            switch (cmd)
            {
                case "find": return FindCmd();
                case "install": return Install(payload, game, force);
                case "uninstall": return Uninstall(game);
                default: Help(); return 2;
            }
        }
        catch (Exception e)
        {
            Console.Error.WriteLine("ERROR: " + e.Message);
            return 1;
        }
    }

    static void Help()
    {
        Console.WriteLine("ACCNDeploy");
        Console.WriteLine("  ACCNDeploy.exe find");
        Console.WriteLine("  ACCNDeploy.exe install <payloadDir> [--game=<dir>] [--force]");
        Console.WriteLine("  ACCNDeploy.exe uninstall [--game=<dir>]");
    }

    // ---------------------------------------------------------------- game finder
    static List<string> LibraryRoots()
    {
        var roots = new List<string>();
        Action<string> add = delegate(string p)
        {
            if (string.IsNullOrEmpty(p)) return;
            p = p.Trim().TrimEnd('\\', '/');
            if (p.Length == 0) return;
            foreach (string e in roots) if (string.Equals(e, p, StringComparison.OrdinalIgnoreCase)) return;
            roots.Add(p);
        };
        try
        {
            object v = Registry.GetValue(@"HKEY_CURRENT_USER\Software\Valve\Steam", "SteamPath", null);
            if (v != null) add(v.ToString().Replace('/', '\\'));
        }
        catch { }
        try
        {
            object v = Registry.GetValue(@"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath", null);
            if (v != null) add(v.ToString().Replace('/', '\\'));
        }
        catch { }
        try
        {
            object v = Registry.GetValue(@"HKEY_LOCAL_MACHINE\SOFTWARE\Valve\Steam", "InstallPath", null);
            if (v != null) add(v.ToString().Replace('/', '\\'));
        }
        catch { }
        add(Environment.GetEnvironmentVariable("ProgramFiles(x86)") + "\\Steam");
        add(Environment.GetEnvironmentVariable("ProgramFiles") + "\\Steam");

        var all = new List<string>();
        foreach (string r in roots) if (Directory.Exists(r)) all.Add(r);
        foreach (string r in roots)
        {
            string vdf = Path.Combine(r, "steamapps\\libraryfolders.vdf");
            if (!File.Exists(vdf)) continue;
            try
            {
                string txt = File.ReadAllText(vdf);
                foreach (Match m in Regex.Matches(txt, "\"path\"\\s+\"([^\"]+)\""))
                    add2(all, m.Groups[1].Value.Replace("\\\\", "\\"));
                foreach (Match m in Regex.Matches(txt, "\"\\d+\"\\s+\"([^\"]+)\""))
                    add2(all, m.Groups[1].Value.Replace("\\\\", "\\"));
            }
            catch { }
        }
        return all;
    }

    static void add2(List<string> list, string p)
    {
        p = p.TrimEnd('\\', '/');
        if (p.Length == 0 || !Directory.Exists(p)) return;
        foreach (string e in list) if (string.Equals(e, p, StringComparison.OrdinalIgnoreCase)) return;
        list.Add(p);
    }

    static bool IsGame(string dir)
    {
        if (string.IsNullOrEmpty(dir)) return false;
        return File.Exists(Path.Combine(dir, GAME_EXE)) && File.Exists(Path.Combine(dir, ANCHOR));
    }

    static string FindGame(string explicitDir)
    {
        if (!string.IsNullOrEmpty(explicitDir))
        {
            if (IsGame(explicitDir)) return explicitDir;
            Console.Error.WriteLine("not a game folder: " + explicitDir);
            return null;
        }
        // 1) the folder this exe lives in (release package dropped into game root)
        string self = AppDomain.CurrentDomain.BaseDirectory;
        if (IsGame(self)) return Path.GetFullPath(self);
        // 2) Steam libraries
        foreach (string root in LibraryRoots())
        {
            string p = Path.Combine(root, "steamapps\\common\\" + GAME_FOLDER);
            if (IsGame(p)) return p;
        }
        return null;
    }

    static int FindCmd()
    {
        string g = FindGame(null);
        if (g == null) { Console.WriteLine("NOT FOUND"); return 1; }
        Console.WriteLine(g);
        return 0;
    }

    // ------------------------------------------------------------------ helpers
    static string Sha256(string path)
    {
        using (var s = File.OpenRead(path))
        using (var h = SHA256.Create())
        {
            byte[] d = h.ComputeHash(s);
            var b = new StringBuilder();
            foreach (byte x in d) b.Append(x.ToString("x2"));
            return b.ToString();
        }
    }


    static string PickBackup(string game, bool create)
    {
        string inside = Path.Combine(game, BACKUP_NAME);
        if (create)
        {
            try { EnsureDir(inside); return inside; }
            catch (Exception e)
            {
                Console.WriteLine("warn: cannot use " + inside + " (" + e.Message + ")");
            }
            string alt = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "ACCN_backup");
            Console.WriteLine("warn: falling back to " + alt);
            EnsureDir(alt);
            return alt;
        }
        if (File.Exists(Path.Combine(inside, "manifest.txt"))) return inside;
        string alt2 = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "ACCN_backup");
        if (File.Exists(Path.Combine(alt2, "manifest.txt"))) return alt2;
        return inside;
    }
    static void EnsureDir(string p)
    {
        if (!Directory.Exists(p)) Directory.CreateDirectory(p);
    }

    static List<string> PayloadFiles(string payload)
    {
        var list = new List<string>();
        foreach (string f in Directory.GetFiles(payload, "*", SearchOption.AllDirectories)) list.Add(f);
        return list;
    }

    static int Install(string payload, string game, bool force)
    {
        if (string.IsNullOrEmpty(payload) || !Directory.Exists(payload))
        {
            Console.Error.WriteLine("payload dir not found: " + payload);
            return 1;
        }
        string g = FindGame(game);
        if (g == null)
        {
            Console.Error.WriteLine("game folder not found. pass --game=<dir>");
            return 1;
        }
        Console.WriteLine("game: " + g);

        foreach (Process p in Process.GetProcessesByName("AC"))
        {
            try
            {
                if (p.MainModule.FileName.StartsWith(g, StringComparison.OrdinalIgnoreCase))
                {
                    Console.Error.WriteLine("the game is running - close it first");
                    return 1;
                }
            }
            catch { }
        }

        string backup = PickBackup(g, true);
        string manifest = Path.Combine(backup, "manifest.txt");
        var lines = new List<string>();
        lines.Add("# ACCNDeploy manifest");

        foreach (string src in PayloadFiles(payload))
        {
            string rel = src.Substring(payload.Length).TrimStart('\\', '/');
            string dst = Path.Combine(g, rel);
            EnsureDir(Path.GetDirectoryName(dst));
            if (File.Exists(dst))
            {
                string bpath = Path.Combine(backup, rel);
                EnsureDir(Path.GetDirectoryName(bpath));
                if (!File.Exists(bpath))
                {
                    File.Copy(dst, bpath, true);
                    lines.Add("BACKUP\t" + rel + "\t" + Sha256(bpath));
                    Console.WriteLine("backup  " + rel + "  " + Sha256(bpath));
                }
                else Console.WriteLine("keep    " + rel);
            }
            else
            {
                lines.Add("ADDED\t" + rel + "\t-");
                Console.WriteLine("added   " + rel);
            }
            try
            {
                File.Copy(src, dst, true);
            }
            catch (Exception e)
            {
                Console.Error.WriteLine("ERROR: copying " + dst + " failed: " + e.Message);
                File.WriteAllLines(manifest, lines.ToArray(), new UTF8Encoding(false));
                return 2;
            }
            Console.WriteLine("install " + rel + "  " + Sha256(dst));
        }

        File.WriteAllLines(manifest, lines.ToArray(), new UTF8Encoding(false));
        Console.WriteLine();
        Console.WriteLine("OK - patch installed. Start the game once, then send ACProbe.log back.");
        return 0;
    }

    static int Uninstall(string game)
    {
        string g = FindGame(game);
        if (g == null) { Console.Error.WriteLine("game folder not found. pass --game=<dir>"); return 1; }
        string backup = PickBackup(g, false);
        string manifest = Path.Combine(backup, "manifest.txt");
        if (!File.Exists(manifest)) { Console.Error.WriteLine("no manifest at " + manifest); return 1; }

        foreach (string line in File.ReadAllLines(manifest))
        {
            if (line.Length == 0 || line[0] == '#') continue;
            string[] p = line.Split('\t');
            if (p.Length < 2) continue;
            string rel = p[1];
            string target = Path.Combine(g, rel);
            if (p[0] == "BACKUP")
            {
                string bpath = Path.Combine(backup, rel);
                if (!File.Exists(bpath)) { Console.Error.WriteLine("MISSING backup " + rel); continue; }
                File.Copy(bpath, target, true);
                Console.WriteLine("restore " + rel + "  " + Sha256(target) + (p.Length > 2 && p[2] != "-" && p[2] != Sha256(target) ? "  <-- HASH MISMATCH" : ""));
            }
            else if (p[0] == "ADDED")
            {
                if (File.Exists(target)) { File.Delete(target); Console.WriteLine("delete  " + rel); }
            }
        }
        // drop the language preference so the unpatched game never sees index 3
        // (Unity stores PlayerPrefs as "<Key>_h<hash>" on Windows)
        try
        {
            using (RegistryKey k = Registry.CurrentUser.OpenSubKey(@"Software\Kabuk Games\Alchemist's Castle", true))
            {
                if (k != null)
                {
                    foreach (string name in k.GetValueNames())
                    {
                        if (name == "Language" || name.StartsWith("Language_"))
                        {
                            k.DeleteValue(name, false);
                            Console.WriteLine("cleared PlayerPrefs " + name);
                        }
                    }
                }
            }
        }
        catch (Exception e) { Console.WriteLine("PlayerPrefs cleanup skipped: " + e.Message); }
        try { if (Directory.Exists(backup) && Directory.GetFiles(backup, "*", SearchOption.AllDirectories).Length <= 1) Directory.Delete(backup, true); } catch { }
        Console.WriteLine();
        Console.WriteLine("OK - restored.");
        return 0;
    }
}
