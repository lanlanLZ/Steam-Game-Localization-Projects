// ACChinese.dll - injected into Alchemist's Castle by AcTool (Assembly-CSharp patch).
// Phase 0: probe. Writes a structured log of everything the localization/font work needs.
// Compiled against the game's own .NET 2.0 profile assemblies.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

namespace ACChinese
{
    public static class Bootstrap
    {
        public static void Init()
        {
            try { Debug.Log("[ACProbe] Bootstrap.Init fired (patched Assembly-CSharp loaded)"); } catch { }
            try
            {
                Probe.Start();
                Runner.Ensure();
            }
            catch (Exception e) { try { Debug.LogError("[ACProbe] INIT-EXCEPTION " + e); } catch { } Probe.Raw("INIT-EXCEPTION " + e); }
        }

        // used by the language patch (phase 2); probe build returns false so nothing changes
        public static bool TryHandleLanguageIndex(int index) { return false; }
    }

    public class Runner : MonoBehaviour
    {
        static Runner inst;
        int frame;

        public static void Ensure()
        {
            if (inst != null) return;
            GameObject go = new GameObject("ACChineseRunner");
            UnityEngine.Object.DontDestroyOnLoad(go);
            inst = go.AddComponent<Runner>();
            Probe.Raw("RUNNER created");
        }

        void Update()
        {
            frame++;
            try
            {
                if (frame == 3) Probe.Scene("t=3frames");
                else if (frame == 90) Probe.Scene("t=90frames");
                else if (frame == 200) Probe.FontSwapTest("ugui");
                else if (frame == 260) Probe.FallbackTest();
            }
            catch (Exception e) { try { Debug.LogError("[ACProbe] frame " + frame + " " + e); } catch { } }
        }
    }

    // ------------------------------------------------------------------ logging
    public static class Probe
    {
        static StreamWriter w;
        static string path;

        public static void Start()
        {
            string[] tries = new string[] {
                Path.Combine(Application.persistentDataPath, "ACProbe.log"),
                Path.Combine(Path.GetTempPath(), "ACProbe.log"),
                Path.Combine(Application.dataPath, "../ACProbe.log")
            };
            for (int i = 0; i < tries.Length && w == null; i++)
            {
                try
                {
                    path = tries[i];
                    FileStream fs = new FileStream(path, FileMode.Create, FileAccess.Write, FileShare.Read);
                    w = new StreamWriter(fs, new UTF8Encoding(false));
                    w.AutoFlush = true;
                }
                catch (Exception e)
                {
                    w = null;
                    try { Debug.LogError("[ACProbe] log open failed " + tries[i] + ": " + e.Message); } catch { }
                }
            }
            Raw("==== ACProbe start ====");
            Env();
            LocalizerInfo();
        }

        public static void Raw(string s)
        {
            try { Debug.Log("[ACProbe] " + s); } catch { }
            if (w == null) return;
            try { w.WriteLine(s); } catch { }
        }
        public static void Section(string s) { Raw(""); Raw("##### " + s); }
        static string E(string s)
        {
            if (s == null) return "<null>";
            StringBuilder b = new StringBuilder();
            foreach (char c in s)
            {
                if (c == '\n') b.Append("\\n");
                else if (c == '\r') b.Append("\\r");
                else if (c == '\t') b.Append("\\t");
                else b.Append(c);
            }
            string r = b.ToString();
            return r.Length > 300 ? r.Substring(0, 300) + "..." : r;
        }
        static string N(UnityEngine.Object o) { return o == null ? "<null>" : o.name; }

        // ---------------------------------------------------------- reflection utils
        public static object Field(object o, string name)
        {
            if (o == null) return null;
            Type t = o.GetType();
            while (t != null)
            {
                FieldInfo f = t.GetField(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
                if (f != null) { try { return f.GetValue(o); } catch { return null; } }
                t = t.BaseType;
            }
            return null;
        }
        public static object Prop(object o, string name)
        {
            if (o == null) return null;
            Type t = o.GetType();
            while (t != null)
            {
                PropertyInfo p = t.GetProperty(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
                if (p != null) { try { return p.GetValue(o, null); } catch { return null; } }
                t = t.BaseType;
            }
            return null;
        }
        public static object Call(object o, string name, params object[] args)
        {
            if (o == null) return null;
            Type t = o.GetType();
            while (t != null)
            {
                MethodInfo[] ms = t.GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                foreach (MethodInfo m in ms)
                {
                    if (m.Name != name) continue;
                    if (m.GetParameters().Length != args.Length) continue;
                    try { return m.Invoke(o, args); } catch (Exception e) { Raw("call " + name + " threw: " + (e.InnerException != null ? e.InnerException.Message : e.Message)); return null; }
                }
                t = t.BaseType;
            }
            return null;
        }
        public static Type FindType(string full)
        {
            Type t = Type.GetType(full);
            if (t != null) return t;
            Assembly[] asms = AppDomain.CurrentDomain.GetAssemblies();
            for (int i = 0; i < asms.Length; i++)
            {
                try { t = asms[i].GetType(full, false); } catch { t = null; }
                if (t != null) return t;
            }
            return null;
        }

        // ------------------------------------------------------------------ sections
        static void Env()
        {
            Section("ENV");
            Raw("ENV|unity=" + Application.unityVersion + "|product=" + Application.productName + "|version=" + Application.version);
            Raw("ENV|persistentDataPath=" + Application.persistentDataPath);
            Raw("ENV|dataPath=" + Application.dataPath);
            Raw("ENV|logpath=" + path);
            Raw("ENV|screen=" + Screen.width + "x" + Screen.height + "|safeArea=" + Screen.safeArea);
            Raw("ENV|os=" + SystemInfo.operatingSystem + "|gfx=" + SystemInfo.graphicsDeviceType + "|gfxname=" + SystemInfo.graphicsDeviceName);
            Raw("ENV|systemLanguage=" + Application.systemLanguage);
            Raw("ENV|screenres=" + Screen.currentResolution);
        }

        static void LocalizerInfo()
        {
            Section("LOCALIZER");
            try
            {
                Type lt = FindType("Localizer");
                if (lt == null) { Raw("LOCALIZER|missing type"); return; }
                object inst = StaticMember(lt, "Instance");
                object d = StaticMember(lt, "localTextDict");
                IDictionary dd = d as IDictionary;
                Raw("LOCALIZER|instance=" + (inst != null ? "yes" : "no") + "|dictCount=" + (dd != null ? dd.Count : -1));
                if (inst != null)
                {
                    object lang = Field(inst, "currentLanguage");
                    Raw("LOCALIZER|currentLanguage=" + E(Convert.ToString(lang)));
                    object act = Field(inst, "langaugeChangedAction");
                    Raw("LOCALIZER|langaugeChangedAction=" + (act != null ? "set" : "null"));
                }
                if (dd != null)
                {
                    StringBuilder keys = new StringBuilder();
                    int n = 0;
                    foreach (object k in dd.Keys) { if (n++ > 0) keys.Append(","); keys.Append(k); if (n > 8) { keys.Append(",..."); break; } }
                    Raw("LOCALIZER|sampleKeys=" + E(keys.ToString()));
                }
            }
            catch (Exception e) { Raw("LOCALIZER|EX " + e.Message); }
        }

        public static object StaticMember(Type t, string name)
        {
            while (t != null)
            {
                FieldInfo f = t.GetField(name, BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic);
                if (f != null) { try { return f.GetValue(null); } catch { return null; } }
                PropertyInfo p = t.GetProperty(name, BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic);
                if (p != null) { try { return p.GetValue(null, null); } catch { return null; } }
                t = t.BaseType;
            }
            return null;
        }

        static string GoPath(Transform t)
        {
            if (t == null) return "<null>";
            StringBuilder b = new StringBuilder(t.name);
            Transform p = t.parent;
            int guard = 0;
            while (p != null && guard++ < 12) { b.Insert(0, p.name + "/"); p = p.parent; }
            return b.ToString();
        }

        // ------------------------------------------------------------------- scene dump
        public static void Scene(string tag)
        {
            Section("SCENE " + tag);
            try
            {
                Type loc = FindType("Local");
                if (loc != null)
                {
                    UnityEngine.Object[] arr = Resources.FindObjectsOfTypeAll(loc);
                    Raw("LOCALCOUNT|" + (arr == null ? -1 : arr.Length));
                    if (arr != null)
                        for (int i = 0; i < arr.Length; i++)
                        {
                            Component c = arr[i] as Component;
                            if (c == null || c.hideFlags != HideFlags.None || !c.gameObject.scene.IsValid()) continue;
                            object key = Field(c, "textName");
                            object txt = Field(c, "txt");
                            Text ut = txt as Text;
                            Raw("LOCAL|go=" + GoPath(c.transform)
                                + "|key=" + E(Convert.ToString(key))
                                + "|cur=" + (ut != null ? E(ut.text) : "<no Text>")
                                + "|font=" + (ut != null && ut.font != null ? ut.font.name : "<null>")
                                + "|fsize=" + (ut != null ? ut.fontSize.ToString() : "-")
                                + "|rect=" + (c.transform is RectTransform ? ((RectTransform)c.transform).rect.width.ToString("0.0") + "x" + ((RectTransform)c.transform).rect.height.ToString("0.0") : "-")
                                + "|active=" + (c.gameObject.activeInHierarchy ? "1" : "0"));
                        }
                }
            }
            catch (Exception e) { Raw("LOCAL|EX " + e.Message); }

            try
            {
                UnityEngine.Object[] arr = Resources.FindObjectsOfTypeAll(typeof(TMP_Text));
                Raw("TMPTEXTCOUNT|" + (arr == null ? -1 : arr.Length));
                HashSet<string> fonts = new HashSet<string>();
                if (arr != null)
                    for (int i = 0; i < arr.Length; i++)
                    {
                        TMP_Text t = arr[i] as TMP_Text;
                        if (t == null || t.hideFlags != HideFlags.None || !t.gameObject.scene.IsValid()) continue;
                        RectTransform r = t.rectTransform;
                        string sh = (t.fontSharedMaterial != null && t.fontSharedMaterial.shader != null) ? t.fontSharedMaterial.shader.name : "<null>";
                        Raw("TMP|go=" + GoPath(t.transform)
                            + "|font=" + (t.font != null ? t.font.name : "<null>")
                            + "|fsize=" + t.fontSize.ToString("0.0")
                            + "|auto=" + (t.enableAutoSizing ? "1" : "0")
                            + "|minmax=" + t.fontSizeMin.ToString("0") + "-" + t.fontSizeMax.ToString("0")
                            + "|rect=" + (r != null ? r.rect.width.ToString("0.0") + "x" + r.rect.height.ToString("0.0") : "-")
                            + "|align=" + t.alignment
                            + "|wrap=" + (t.enableWordWrapping ? "1" : "0")
                            + "|shader=" + sh
                            + "|text=" + E(t.text));
                        if (t.font != null) fonts.Add(t.font.name);
                    }
                foreach (string f in fonts) DumpFontAssetByName(f);
            }
            catch (Exception e) { Raw("TMP|EX " + e); }

            try
            {
                UnityEngine.Object[] arr = Resources.FindObjectsOfTypeAll(typeof(Text));
                Raw("UITEXTCOUNT|" + (arr == null ? -1 : arr.Length));
                HashSet<string> fonts = new HashSet<string>();
                if (arr != null)
                    for (int i = 0; i < arr.Length; i++)
                    {
                        Text t = arr[i] as Text;
                        if (t == null || t.hideFlags != HideFlags.None || !t.gameObject.scene.IsValid()) continue;
                        RectTransform r = t.rectTransform;
                        Raw("UITEXT|go=" + GoPath(t.transform)
                            + "|font=" + (t.font != null ? t.font.name : "<null>")
                            + "|dyn=" + (t.font != null ? (t.font.dynamic ? "1" : "0") : "-")
                            + "|fsize=" + t.fontSize
                            + "|rect=" + (r != null ? r.rect.width.ToString("0.0") + "x" + r.rect.height.ToString("0.0") : "-")
                            + "|align=" + t.alignment
                            + "|hOverflow=" + t.horizontalOverflow + "|vOverflow=" + t.verticalOverflow
                            + "|text=" + E(t.text));
                        if (t.font != null) fonts.Add(t.font.name);
                    }
                Raw("UIFONTS|" + string.Join(",", new List<string>(fonts).ToArray()));
                UnityEngine.Object[] fa = Resources.FindObjectsOfTypeAll(typeof(Font));
                if (fa != null)
                    for (int i = 0; i < fa.Length; i++)
                    {
                        Font f = fa[i] as Font;
                        if (f == null || f.hideFlags != HideFlags.None) continue;
                        string names = "";
                        if (f.fontNames != null) names = string.Join(";", f.fontNames);
                        Raw("UIFONT|" + f.name + "|dyn=" + (f.dynamic ? "1" : "0") + "|size=" + f.fontSize + "|names=" + E(names));
                    }
            }
            catch (Exception e) { Raw("UITEXT|EX " + e); }

            try
            {
                Type st = FindType("Settings");
                Type uim = FindType("UIManager");
                object sl = st != null ? StaticMember(st, "language") : null;
                object op = uim != null ? StaticMember(uim, "optionsPanel") : null;
                Raw("SETTINGS|language=" + (sl != null ? Convert.ToString(sl) : "<null>") + "|playerPrefsLanguage=" + PlayerPrefs.GetInt("Language", -999) + "|saved=" + PlayerPrefs.GetInt("Saved", -999));
                if (op != null)
                {
                    object dd = Field(op, "languageDrop");
                    Dropdown d = dd as Dropdown;
                    if (d != null)
                    {
                        List<string> opts = new List<string>();
                        for (int i = 0; i < d.options.Count; i++) opts.Add(d.options[i].text);
                        Raw("OPTIONS|count=" + d.options.Count + "|value=" + d.value + "|items=" + E(string.Join(" | ", opts.ToArray())));
                        Raw("OPTIONS|captionFont=" + (d.captionText != null && d.captionText.font != null ? d.captionText.font.name : "<null>")
                            + "|captionSize=" + (d.captionText != null ? d.captionText.fontSize.ToString() : "-")
                            + "|itemText=" + (d.itemText != null ? d.itemText.name : "<null>")
                            + "|itemFont=" + (d.itemText != null && d.itemText.font != null ? d.itemText.font.name : "<null>")
                            + "|itemSize=" + (d.itemText != null ? d.itemText.fontSize.ToString() : "-"));
                        RectTransform dr = d.transform as RectTransform;
                        Raw("OPTIONS|rect=" + (dr != null ? dr.rect.width.ToString("0.0") + "x" + dr.rect.height.ToString("0.0") : "-"));
                    }
                    else Raw("OPTIONS|languageDrop missing");
                }
                else Raw("OPTIONS|optionsPanel missing");
            }
            catch (Exception e) { Raw("OPTIONS|EX " + e); }

            // shader availability + tmp settings
            try
            {
                Raw("SHADER|Bitmap=" + (Shader.Find("TextMeshPro/Bitmap") != null ? "yes" : "NULL")
                    + "|DistanceField=" + (Shader.Find("TextMeshPro/Distance Field") != null ? "yes" : "NULL")
                    + "|MobileDF=" + (Shader.Find("TextMeshPro/Mobile/Distance Field") != null ? "yes" : "NULL")
                    + "|UGUIDefault=" + (Shader.Find("UI/Default") != null ? "yes" : "NULL"));
            }
            catch (Exception e) { Raw("SHADER|EX " + e.Message); }

            try
            {
                Type stt = FindType("TMPro.TMP_Settings");
                if (stt != null)
                {
                    object inst = StaticMember(stt, "instance");
                    object dfs = Prop(inst, "defaultFontAsset");
                    object fbs = Prop(inst, "fallbackFontAssets");
                    object mg = Prop(inst, "missingGlyphCharacter");
                    IList list = fbs as IList;
                    Raw("TMPSETTINGS|instance=" + (inst != null ? "yes" : "null")
                        + "|defaultFont=" + N(dfs as UnityEngine.Object)
                        + "|fallbacks=" + (list != null ? list.Count : -1)
                        + "|missingGlyph=" + Convert.ToString(mg));
                }
            }
            catch (Exception e) { Raw("TMPSETTINGS|EX " + e.Message); }
        }

        static void DumpFontAssetByName(string name)
        {
            try
            {
                UnityEngine.Object[] arr = Resources.FindObjectsOfTypeAll(typeof(TMP_FontAsset));
                if (arr == null) return;
                for (int i = 0; i < arr.Length; i++)
                {
                    TMP_FontAsset fa = arr[i] as TMP_FontAsset;
                    if (fa == null || fa.name != name) continue;
                    DumpFontAsset(fa);
                    return;
                }
            }
            catch (Exception e) { Raw("FONT|EX " + e.Message); }
        }

        static string Fs(object o, string field)
        {
            object v = Field(o, field);
            if (v == null) return "?";
            try { return Convert.ToString(Convert.ToSingle(v)); } catch { return Convert.ToString(v); }
        }

        public static void DumpFontAsset(TMP_FontAsset fa)
        {
            try
            {
                if (fa == null) return;
                object fi = Field(fa, "m_fontInfo");
                object atlas = Field(fa, "atlas");
                Texture2D tex = atlas as Texture2D;
                object glyphs = Field(fa, "m_glyphInfoList");
                IList gl = glyphs as IList;
                Material mat = Field(fa, "material") as Material;
                if (mat == null) mat = fa.material;
                string sh = (mat != null && mat.shader != null) ? mat.shader.name : "<null>";
                Raw("FONT|" + fa.name
                    + "|pointSize=" + (fi != null ? Fs(fi, "PointSize") : "?")
                    + "|lineHeight=" + (fi != null ? Fs(fi, "LineHeight") : "?")
                    + "|baseline=" + (fi != null ? Fs(fi, "Baseline") : "?")
                    + "|ascender=" + (fi != null ? Fs(fi, "Ascender") : "?")
                    + "|descender=" + (fi != null ? Fs(fi, "Descender") : "?")
                    + "|capHeight=" + (fi != null ? Fs(fi, "CapHeight") : "?")
                    + "|scale=" + (fi != null ? Fs(fi, "Scale") : "?")
                    + "|padding=" + (fi != null ? Fs(fi, "Padding") : "?")
                    + "|atlasW=" + (fi != null ? Fs(fi, "AtlasWidth") : "?")
                    + "|atlasH=" + (fi != null ? Fs(fi, "AtlasHeight") : "?")
                    + "|glyphList=" + (gl != null ? gl.Count.ToString() : "?")
                    + "|tex=" + (tex != null ? tex.width + "x" + tex.height : "?")
                    + "|fmt=" + (tex != null ? tex.format.ToString() : "?")
                    + "|mips=" + (tex != null ? tex.mipmapCount.ToString() : "?")
                    + "|shader=" + sh
                    + "|matProps=" + (mat != null ? MatProps(mat) : "-"));
                if (tex != null)
                {
                    try
                    {
                        Color32[] px = tex.GetPixels32();
                        int w = tex.width;
                        Raw("FONTPIX|" + fa.name + "|c0=" + px[0].r + "|cA=" + px[w + 1].r + "|last=" + px[px.Length - 1].r);
                    }
                    catch (Exception e) { Raw("FONTPIX|EX " + e.Message); }
                }
                // sample glyphs
                IDictionary dict = Prop(fa, "characterDictionary") as IDictionary;
                if (dict == null) dict = Field(fa, "m_characterDictionary") as IDictionary;
                if (dict != null)
                {
                    Raw("FONTCHARS|" + fa.name + "|count=" + dict.Count);
                    int[] codes = new int[] { 65, 97, 48, 46, 0x4E2D, 0x6C49 };
                    for (int i = 0; i < codes.Length; i++)
                    {
                        if (!dict.Contains(codes[i])) { Raw("GLYPH|" + fa.name + "|" + CharDesc(codes[i]) + "|MISSING"); continue; }
                        object g = dict[codes[i]];
                        Raw("GLYPH|" + fa.name + "|" + CharDesc(codes[i])
                            + "|x=" + Field(g, "x") + "|y=" + Field(g, "y")
                            + "|w=" + Field(g, "width") + "|h=" + Field(g, "height")
                            + "|xoff=" + Field(g, "xOffset") + "|yoff=" + Field(g, "yOffset")
                            + "|xadv=" + Field(g, "xAdvance") + "|yadv=" + Field(g, "yAdvance")
                            + "|scale=" + Field(g, "scale"));
                    }
                }
            }
            catch (Exception e) { Raw("FONT|EX " + e); }
        }

        static string CharDesc(int c)
        {
            return c + "/" + (c >= 32 && c < 127 ? ((char)c).ToString() : "U+" + c.ToString("X4"));
        }

        static string MatProps(Material m)
        {
            try
            {
                StringBuilder b = new StringBuilder();
                string[] names = new string[] { "_MainTex", "_FaceTex", "_OutlineTex", "_BumpMap", "_Cube" };
                for (int i = 0; i < names.Length; i++)
                {
                    if (!m.HasProperty(names[i])) continue;
                    if (b.Length > 0) b.Append(";");
                    Texture t = m.GetTexture(names[i]);
                    b.Append(names[i] + "=" + (t != null ? t.name + "(" + t.width + "x" + t.height + ")" : "null"));
                }
                return b.ToString();
            }
            catch (Exception e) { return "EX " + e.Message; }
        }

        // --------------------------------------------------------------- test: UGUI OS font
        public static void FontSwapTest(string which)
        {
            Section("TEST ugui OS font");
            try
            {
                string[] cand = new string[] { "Microsoft YaHei UI", "Microsoft YaHei", "SimHei", "SimSun", "DengXian", "KaiTi", "FangSong" };
                Font f = Font.CreateDynamicFontFromOSFont(cand, 24);
                Raw("UIFONTOS|created=" + (f != null ? "yes" : "no") + "|name=" + (f != null ? f.name : "-") + "|dyn=" + (f != null ? f.dynamic : false) + "|names=" + (f != null && f.fontNames != null ? string.Join(";", f.fontNames) : "-"));
                if (f == null) return;
                UnityEngine.Object[] arr = Resources.FindObjectsOfTypeAll(typeof(Text));
                int done = 0;
                if (arr != null)
                    for (int i = 0; i < arr.Length; i++)
                    {
                        Text t = arr[i] as Text;
                        if (t == null || t.hideFlags != HideFlags.None || !t.gameObject.scene.IsValid()) continue;
                        if (!t.gameObject.activeInHierarchy) continue;
                        t.font = f;
                        if (done == 0) { t.text = "中文测试ABC"; f.RequestCharactersInTexture("中文测试ABC", t.fontSize); Raw("UIFONTOS|first=" + GoPath(t.transform) + "|hasZhong=" + f.HasCharacter('中')); }
                        done++;
                    }
                Raw("UIFONTOS|swapped=" + done);
            }
            catch (Exception e) { Raw("UIFONTOS|EX " + e); }
        }

        // ------------------------------------------------------- test: TMP fallback pipeline
        public static void FallbackTest()
        {
            Section("TEST TMP fallback (clone glyph of 'A' as '中')");
            try
            {
                TMP_FontAsset primary = null;
                UnityEngine.Object[] arr = Resources.FindObjectsOfTypeAll(typeof(TMP_FontAsset));
                TMP_Text sample = null;
                UnityEngine.Object[] texts = Resources.FindObjectsOfTypeAll(typeof(TMP_Text));
                if (texts != null)
                    for (int i = 0; i < texts.Length; i++)
                    {
                        TMP_Text t = texts[i] as TMP_Text;
                        if (t == null || !t.gameObject.activeInHierarchy || t.hideFlags != HideFlags.None || !t.gameObject.scene.IsValid()) continue;
                        if (t.font != null) { sample = t; primary = t.font; break; }
                    }
                Raw("FBTEST|primary=" + (primary != null ? primary.name : "<null>") + "|sample=" + (sample != null ? GoPath(sample.transform) : "<null>"));
                if (primary == null || sample == null) return;

                // glyph source: 'A' of primary
                IDictionary dict = Prop(primary, "characterDictionary") as IDictionary;
                if (dict == null) dict = Field(primary, "m_characterDictionary") as IDictionary;
                if (dict == null || !dict.Contains(65)) { Raw("FBTEST|no 'A' in primary"); return; }
                object srcGlyph = dict[65];

                TMP_FontAsset fb = ScriptableObject.CreateInstance<TMP_FontAsset>();
                fb.name = "ACTestFB";
                SetField(fb, "m_fontInfo", Field(primary, "m_fontInfo"));
                SetField(fb, "atlas", Field(primary, "atlas"));
                SetField(fb, "material", Field(primary, "material") != null ? Field(primary, "material") : primary.material);

                // build glyph list with 中 mapped onto the 'A' rect
                object gl = Field(primary, "m_glyphInfoList");
                IList glist = gl as IList;
                Type glyphType = srcGlyph.GetType();
                IList newList = (IList)Activator.CreateInstance(typeof(List<>).MakeGenericType(glyphType));
                object g2 = Activator.CreateInstance(glyphType);
                string[] flds = new string[] { "x", "y", "width", "height", "xOffset", "yOffset", "xAdvance", "yAdvance", "scale" };
                for (int i = 0; i < flds.Length; i++) SetField(g2, flds[i], Field(srcGlyph, flds[i]));
                SetField(g2, "id", 0x4E2D);
                newList.Add(g2);
                SetField(fb, "m_glyphInfoList", newList);
                Raw("FBTEST|glyphListBuilt=" + newList.Count);
                Call(fb, "ReadFontDefinition");
                IDictionary fbdict = Prop(fb, "characterDictionary") as IDictionary;
                Raw("FBTEST|afterReadDict=" + (fbdict != null ? fbdict.Count : -1) + "|hasZhong=" + (fbdict != null && fbdict.Contains(0x4E2D)));

                // register globally
                Type stt = FindType("TMPro.TMP_Settings");
                object inst = StaticMember(stt, "instance");
                object fbs = Prop(inst, "fallbackFontAssets");
                IList fbList = fbs as IList;
                Raw("FBTEST|fallbackList=" + (fbList != null ? fbList.Count.ToString() : "null") + "|hasZhongPrimary=" + primary.HasCharacter('中'));
                if (fbList != null) { fbList.Add(fb); Raw("FBTEST|added fb, size=" + fbList.Count); }

                string before = sample.text;
                sample.text = "中文测试ABC";
                sample.ForceMeshUpdate();
                Raw("FBTEST|sampleSet|before=" + E(before) + "|after=" + E(sample.text)
                    + "|chars=" + (sample.textInfo != null ? sample.textInfo.characterCount.ToString() : "-"));
                if (sample.textInfo != null)
                {
                    for (int i = 0; i < sample.textInfo.characterCount && i < 8; i++)
                    {
                        TMP_CharacterInfo ci = sample.textInfo.characterInfo[i];
                        Raw("FBTEST|ci" + i + "|char=" + ci.character + "|matRef=" + ci.materialReferenceIndex + "|pointSize=" + ci.pointSize.ToString("0.0") + "|scale=" + ci.scale.ToString("0.000"));
                    }
                }
            }
            catch (Exception e) { Raw("FBTEST|EX " + e); }
        }

        static void SetField(object o, string name, object v)
        {
            Type t = o.GetType();
            while (t != null)
            {
                FieldInfo f = t.GetField(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (f != null) { try { f.SetValue(o, v); } catch (Exception e) { Raw("SetField " + name + " failed: " + e.Message); } return; }
                t = t.BaseType;
            }
            Raw("SetField missing: " + name);
        }
    }
}
