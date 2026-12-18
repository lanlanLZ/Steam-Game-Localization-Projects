// ACChinese.dll - Simplified Chinese patch runtime for Alchemist's Castle
// (Unity 2017.4.40f1, Mono, .NET 2.0 profile).
//
// Injected by AcTool at exactly two places:
//   UIManager::Start                -> ACChinese.Bootstrap::Init()
//   OptionsPanel::OnLanguageChanged -> ACChinese.Bootstrap::TryHandleLanguageIndex(int32)
//
// No game asset is modified. Translations and the CJK glyph atlas are embedded
// resources; TMP gets the atlas through TMP_Settings.fallbackFontAssets, UGUI
// texts get an OS font when their content is Chinese.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

[assembly: System.Reflection.AssemblyVersion("1.0.0.0")]
[assembly: System.Reflection.AssemblyTitle("ACChinese")]

namespace ACChinese
{
    public static class Bootstrap
    {
        public const int CnIndex = 3;
        public const string CnLang = "Cn";
        const string MarkKey = "ACCNv1";

        static bool _inited;
        static bool _spawned;
        static Font _uiFont;
        static Type _localizerT;
        static Type _settingsT;
        static int _stringCount;
        static int _fontPages;
        static readonly List<TMP_FontAsset> _fontAssets = new List<TMP_FontAsset>();

        internal static Font UiFont { get { return _uiFont; } }

        // -------------------------------------------------------------- entry --

        public static void Init()
        {
            if (_inited) return;
            _inited = true;
            try
            {
                _localizerT = R.Find("Localizer");
                _settingsT = R.Find("Settings");
                if (_localizerT == null) { Log("Localizer type not found"); return; }

                bool firstRun = !PlayerPrefs.HasKey(MarkKey);
                if (firstRun) { PlayerPrefs.SetInt(MarkKey, 1); PlayerPrefs.Save(); }

                _uiFont = MakeUiFont();
                InjectStrings();

                int saved = PlayerPrefs.GetInt("Language", 0);
                int wanted = firstRun ? CnIndex : saved;
                if (wanted < 0 || wanted > CnIndex) wanted = CnIndex;

                // Persist the default so the next launch (where firstRun is false)
                // still comes up in Chinese. Never touch it afterwards: an explicit
                // choice in the dropdown is stored by the game / TryHandleLanguageIndex.
                if (firstRun)
                {
                    PlayerPrefs.SetInt("Language", wanted);
                    PlayerPrefs.Save();
                }

                AddLanguageOption();
                BuildTmpFonts();
                SetSettingsLanguage(wanted);
                Spawn();

                Log("init ok: firstRun=" + firstRun + " wanted=" + wanted +
                    " strings=" + _stringCount + " pages=" + _fontPages);
            }
            catch (Exception e)
            {
                Log("Init FAILED: " + e);
            }
        }

        // Front of the patched OptionsPanel::OnLanguageChanged.
        // true  -> return immediately (handled here)
        // false -> original body runs (En / Ru / Tr)
        public static bool TryHandleLanguageIndex(int index)
        {
            try
            {
                if (index != CnIndex) return false;
                SetSettingsLanguage(CnIndex);
                PlayerPrefs.SetInt("Language", CnIndex);
                PlayerPrefs.Save();
                ApplyLanguage();
                return true;
            }
            catch (Exception e)
            {
                Log("TryHandleLanguageIndex(" + index + ") FAILED: " + e);
                return true;
            }
        }

        internal static void ApplyLanguage()
        {
            object loc = R.Instance(_localizerT);
            if (loc == null) { Log("no Localizer instance"); return; }
            Type t = loc.GetType();
            MethodInfo m = t.GetMethod("ChangeLanguage", BindingFlags.Public | BindingFlags.NonPublic |
                BindingFlags.Instance, null, new Type[] { typeof(string) }, null);
            if (m == null) { Log("no ChangeLanguage(string)"); return; }
            m.Invoke(loc, new object[] { CnLang });
            Log("language -> " + CnLang);
        }

        static bool ActiveCn()
        {
            object loc = R.Instance(_localizerT);
            if (loc == null) return false;
            return (R.Field(loc, "currentLanguage") as string) == CnLang;
        }

        // ------------------------------------------------------------- dialog --

        // Re-entrancy guard. We call the original SetMessage ourselves and that
        // call lands on the patched method head again; it has to fall through.
        static bool _inDialog;

        // Front of the patched DialogPanel::SetMessage(string, Sprite).
        // true -> return at once (this call is handled here)
        //
        // The game splits a message into pages on spaces only, so a CJK text has
        // no break opportunity and ends up as one clipped page. We let the
        // original run once (it drives the icon, the "Next" prompt and the entity
        // disabling), then replace its page list with properly measured pages.
        public static bool TryDialogMessage(object panel, string msg, Sprite icon)
        {
            if (_inDialog) return false;
            if (panel == null || msg == null) return false;
            if (!TextUtil.HasCjk(msg) || !ActiveCn()) return false;

            Component comp = panel as Component;
            if (comp == null) return false;
            Type pt = comp.GetType();
            Log("dialog: enter len=" + msg.Length + " cn=" + ActiveCn() +
                " charCount=" + R.Field(panel, "charCount"));
            MethodInfo orig = pt.GetMethod("SetMessage",
                BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance, null,
                new Type[] { typeof(string), typeof(Sprite) }, null);
            TMP_Text txt = R.Field(panel, "text") as TMP_Text;
            if (orig == null || txt == null) { Log("dialog: missing SetMessage/text"); return false; }

            _inDialog = true;
            try { orig.Invoke(comp, new object[] { "x", icon }); }
            catch (Exception e) { Log("dialog: original threw: " + e); return false; }
            finally { _inDialog = false; }

            try
            {
                IList list = R.Field(panel, "messages") as IList;
                if (list == null) { Log("dialog: messages not IList"); return true; }

                object ccObj = R.Field(panel, "charCount");
                int charCount = ccObj == null ? 250 : Convert.ToInt32(ccObj);
                List<string> pages = Paginate(txt, msg, charCount);
                list.Clear();
                for (int i = 0; i < pages.Count; i++) list.Add(pages[i]);

                R.Set(panel, "messageIndex", 0);
                MethodInfo write = pt.GetMethod("WriteMessage",
                    BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance, null,
                    new Type[] { typeof(int) }, null);
                if (write != null) write.Invoke(comp, new object[] { 0 });
                Log("dialog: cn pages=" + pages.Count + " chars=" + msg.Length);
            }
            catch (Exception e) { Log("dialog: paginate threw: " + e); }
            return true;
        }

        static int MeasureLines(TMP_Text t, string s)
        {
            try
            {
                t.text = s;
                t.ForceMeshUpdate();
                if (t.textInfo == null) return -1;
                return t.textInfo.lineCount;
            }
            catch (Exception) { return -1; }
        }

        // Split one long string into pages that fit the live TMP box.
        // Split one long string into pages of "budget" characters, where budget is
        // read off the live text box (width -> chars per line, height -> lines).
        // Deliberately does NOT trust per-page TMP line counts: on an inactive
        // canvas ForceMeshUpdate leaves textInfo stale ("everything fits") and the
        // text collapses back to a single clipped page, which is exactly the bug
        // this code is here to fix.
        static List<string> Paginate(TMP_Text t, string s, int charCount)
        {
            List<string> pages = new List<string>();
            if (string.IsNullOrEmpty(s)) { pages.Add(""); return pages; }

            string keep = t.text;
            int perLine = 40;
            int maxLines = 3;
            int budget = 110;
            try
            {
                Vector4 mg = t.margin;
                float fs = Mathf.Max(1f, t.fontSize);
                float w = t.rectTransform.rect.width - (mg.x + mg.z);
                float h = (t.rectTransform.rect.height - (mg.y + mg.w)) * 0.97f;

                float lineH = 0f;
                if (MeasureLines(t, "测") > 0 && t.textInfo != null && t.textInfo.lineCount > 0)
                    lineH = t.textInfo.lineInfo[0].lineHeight;
                // CJK fallback asset: pointSize 50 / lineHeight 56.08 -> 1.122 em
                if (lineH < 1f) lineH = fs * 1.122f;

                // Is live measuring usable? 60 CJK glyphs must wrap to >= 2 lines.
                bool alive = MeasureLines(t, new string('测', 60)) >= 2;
                if (alive)
                {
                    int lo = 1, hi = 200, best = 1;
                    while (lo <= hi)
                    {
                        int mid = lo + ((hi - lo) >> 1);
                        int ln = MeasureLines(t, new string('测', mid));
                        if (ln == 1) { best = mid; lo = mid + 1; }
                        else hi = mid - 1;
                    }
                    perLine = best;
                }
                else
                {
                    perLine = Mathf.FloorToInt(w / fs);
                }
                if (perLine < 6) perLine = 6;
                if (perLine > 200) perLine = 200;

                int n = Mathf.FloorToInt(h / lineH);
                if (n >= 1 && n <= 12) maxLines = n;

                int fromBox = perLine * maxLines;
                int fromChars = Math.Max(40, charCount / 2);
                budget = (fromBox >= 40 && fromBox <= 1200) ? Math.Min(fromBox, fromChars) : fromChars;
                Log("dialog: measure alive=" + alive + " box=" + w.ToString("F1") + "x" + h.ToString("F1") +
                    " fs=" + fs.ToString("F1") + " lineH=" + lineH.ToString("F1") +
                    " perLine=" + perLine + " lines=" + maxLines + " boxBudget=" + fromBox +
                    " charCount=" + charCount + " budget=" + budget);
            }
            catch (Exception e) { Log("dialog: measure threw " + e.Message); }

            SplitBudget(s, budget, pages);
            try { t.text = keep; } catch (Exception) { }
            return pages;
        }

        static void SplitBudget(string s, int budget, List<string> pages)
        {
            int pos = 0;
            int guard = 0;
            while (pos < s.Length && guard++ < 300)
            {
                int take = Math.Min(budget, s.Length - pos);
                if (take < s.Length - pos) take = Retreat(s, pos, take);
                if (take <= 0) take = 1;
                pages.Add(s.Substring(pos, take));
                pos += take;
                while (pos < s.Length && (s[pos] == ' ' || s[pos] == '\r' || s[pos] == '\n')) pos++;
            }
            if (pages.Count == 0) pages.Add(s);
        }

        // Pull the cut back to the nearest sentence/clause end and never inside a
        // <sprite=…> style tag.
        static int Retreat(string s, int pos, int len)
        {
            int min = Math.Max(1, (int)(len * 0.55f));
            for (int k = len; k > min; k--)
            {
                char c = s[pos + k - 1];
                if (c == '\n' || c == '。' || c == '！' || c == '？' || c == '；' || c == '，' ||
                    c == '、' || c == '…' || c == '」' || c == '）' || c == ')' || c == '!')
                { len = k; break; }
            }
            int lt = s.LastIndexOf('<', pos + len - 1);
            int gt = s.LastIndexOf('>', pos + len - 1);
            if (lt > gt && lt > pos) len = lt - pos;
            return len;
        }

        // ------------------------------------------------------ journal titles --

        static Type _journalPanelT;
        static readonly Dictionary<int, string> _origEntryNames = new Dictionary<int, string>();

        static object FindJournalPanel()
        {
            if (_journalPanelT == null) _journalPanelT = R.Find("JournalPanel");
            if (_journalPanelT == null) return null;
            UnityEngine.Object[] all = Resources.FindObjectsOfTypeAll(_journalPanelT);
            if (all == null) return null;
            for (int i = 0; i < all.Length; i++)
            {
                Component c = all[i] as Component;
                if (c != null && c.gameObject.scene.IsValid()) return c;
            }
            return null;
        }

        // "Entry #29" comes from the prefab (JournalEntry.name), not from the XML.
        internal static void EnsureJournalTitles()
        {
            try
            {
                object jp = FindJournalPanel();
                if (jp == null) return;
                Array arr = R.Field(jp, "journal") as Array;
                if (arr == null) return;
                bool cn = ActiveCn();
                int changed = 0;
                for (int i = 0; i < arr.Length; i++)
                {
                    object e = arr.GetValue(i);
                    if (e == null) continue;
                    object ido = R.Field(e, "id");
                    int id = ido == null ? i + 1 : Convert.ToInt32(ido);
                    string cur = R.Field(e, "name") as string;
                    if (!_origEntryNames.ContainsKey(id) && cur != null && cur != "")
                        _origEntryNames[id] = cur;
                    string want = cn ? ("日志 #" + id)
                                     : (_origEntryNames.ContainsKey(id) ? _origEntryNames[id] : cur);
                    if (want != null && want != cur && R.Set(e, "name", want)) changed++;
                }
                if (changed > 0) Log("journal titles -> " + (cn ? "cn(" + changed + ")" : "orig(" + changed + ")"));
            }
            catch (Exception e) { Log("journal titles FAILED: " + e.Message); }
        }

        // ----------------------------------------------------------- language --

        static Dropdown FindLanguageDrop()
        {
            object ui = R.Instance(R.Find("UIManager"));
            if (ui == null) return null;
            object panel = R.Field(ui, "optionsPanel");
            if (panel == null) return null;
            return R.Field(panel, "languageDrop") as Dropdown;
        }

        static void AddLanguageOption()
        {
            Dropdown drop = FindLanguageDrop();
            if (drop == null) { Log("languageDrop not reachable yet"); return; }
            FixDropdown(drop);
            Log("languageDrop options=" + drop.options.Count + " value=" + drop.value);
        }

        internal static bool FixDropdown(Dropdown drop)
        {
            if (drop == null) return false;
            bool changed = false;
            List<Dropdown.OptionData> opts = new List<Dropdown.OptionData>(drop.options);
            while (opts.Count < CnIndex) { opts.Add(new Dropdown.OptionData("?")); changed = true; }
            if (opts.Count == CnIndex)
            {
                opts.Add(new Dropdown.OptionData("简体中文"));
                drop.options = opts;
                changed = true;
            }
            if (_uiFont != null)
            {
                if (drop.captionText != null)
                {
                    if (drop.captionText.font != _uiFont) { drop.captionText.font = _uiFont; changed = true; }
                    if (drop.captionText.fontSize != 18) { drop.captionText.fontSize = 18; changed = true; }
                }
                if (drop.itemText != null)
                {
                    if (drop.itemText.font != _uiFont) { drop.itemText.font = _uiFont; changed = true; }
                    if (drop.itemText.fontSize != 16) { drop.itemText.fontSize = 16; changed = true; }
                }
            }
            return changed;
        }

        static void SetSettingsLanguage(int v)
        {
            if (_settingsT == null) return;
            FieldInfo f = _settingsT.GetField("language", BindingFlags.Public | BindingFlags.NonPublic |
                BindingFlags.Static | BindingFlags.FlattenHierarchy);
            if (f != null) f.SetValue(null, v);
            else Log("Settings.language not found");
        }

        // ------------------------------------------------------------ strings --

        static void InjectStrings()
        {
            Hashtable table = LoadStrings();
            _stringCount = table.Count;
            if (table.Count == 0) { Log("no embedded strings"); return; }

            object dict = R.StaticField(_localizerT, "localTextDict");
            IDictionary d = dict as IDictionary;
            if (d == null) { Log("localTextDict not ready"); return; }

            int ok = 0, fallback = 0;
            foreach (DictionaryEntry e in d)
            {
                object lt = e.Value;
                if (lt == null) continue;
                IDictionary texts = R.Field(lt, "text") as IDictionary;
                if (texts == null) continue;
                string key = (string)e.Key;
                if (table.ContainsKey(key))
                {
                    texts[CnLang] = (string)table[key];
                    ok++;
                }
                else if (texts.Contains("En"))
                {
                    // keep untranslated keys quiet: fall back to the English string
                    // instead of letting LocalText.Get log an error for every lookup
                    texts[CnLang] = (string)texts["En"];
                    fallback++;
                }
            }
            Log("strings injected=" + ok + " keptEnglish=" + fallback + " dictCount=" + d.Count);
        }

        static Hashtable LoadStrings()
        {
            Hashtable t = new Hashtable();
            Stream s = R.Resource("CnStrings");
            if (s == null) return t;
            using (StreamReader r = new StreamReader(s, Encoding.UTF8))
            {
                string line;
                while ((line = r.ReadLine()) != null)
                {
                    if (line.Length == 0) continue;
                    int tab = line.IndexOf('\t');
                    if (tab <= 0) continue;
                    t[line.Substring(0, tab)] = line.Substring(tab + 1).Replace("\\n", "\n");
                }
            }
            return t;
        }

        // ---------------------------------------------------------- tmp font --

        // A live TMP bitmap material (the game's pixel font). Copied so our material
        // inherits sensible shader defaults instead of zeroed-out ones.
        static Material FindBitmapMaterial()
        {
            try
            {
                UnityEngine.Object[] all = Resources.FindObjectsOfTypeAll(typeof(TMP_FontAsset));
                for (int i = 0; i < all.Length; i++)
                {
                    TMP_FontAsset fa = all[i] as TMP_FontAsset;
                    if (fa == null || fa.material == null) continue;
                    if (!string.IsNullOrEmpty(fa.name) && fa.name.StartsWith("ACCN CJK")) continue;
                    bool bitmap = false;
                    if (fa.material.shader != null)
                    {
                        string sn = fa.material.shader.name;
                        bitmap = sn.IndexOf("Bitmap", StringComparison.OrdinalIgnoreCase) >= 0;
                    }
                    if (!bitmap) continue;
                    if (fa.name != null && fa.name.IndexOf("uni0553", StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        Log("tmp: proto material from " + fa.name);
                        return fa.material;
                    }
                }
                // second pass: any bitmap material at all
                for (int i = 0; i < all.Length; i++)
                {
                    TMP_FontAsset fa = all[i] as TMP_FontAsset;
                    if (fa == null || fa.material == null || fa.material.shader == null) continue;
                    if (fa.name != null && fa.name.StartsWith("ACCN CJK")) continue;
                    if (fa.material.shader.name.IndexOf("Bitmap", StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        Log("tmp: proto material from " + fa.name + " (any)");
                        return fa.material;
                    }
                }
            }
            catch (Exception e) { Log("tmp: FindBitmapMaterial " + e.Message); }
            Log("tmp: no bitmap proto material, using bare shader");
            return null;
        }

        static void BuildTmpFonts()
        {
            Stream s = R.Resource("CjkAtlas");
            if (s == null) { Log("no CjkAtlas resource"); return; }

            using (BinaryReader br = new BinaryReader(s))
            {
                byte[] magic = br.ReadBytes(4);
                if (magic.Length != 4 || magic[0] != 'A' || magic[1] != 'C' ||
                    magic[2] != 'F' || magic[3] != '1') { Log("bad atlas magic"); return; }

                int aw = br.ReadUInt16();
                int ah = br.ReadUInt16();
                int pages = br.ReadUInt16();
                int count = br.ReadUInt16();

                // metrics baked next to the pages (TMP scales by fontSize / PointSize)
                float pointSize = br.ReadSingle();
                float lineHeight = br.ReadSingle();
                float ascender = br.ReadSingle();
                float descender = br.ReadSingle();
                float capHeight = br.ReadSingle();

                List<List<TMP_Glyph>> perPage = new List<List<TMP_Glyph>>();
                for (int i = 0; i < pages; i++) perPage.Add(new List<TMP_Glyph>());
                for (int i = 0; i < count; i++)
                {
                    int cp = br.ReadInt32();
                    int page = br.ReadInt16();
                    float x = br.ReadInt16(), y = br.ReadInt16();
                    float w = br.ReadInt16(), h = br.ReadInt16();
                    float xo = br.ReadInt16(), yo = br.ReadInt16(), xa = br.ReadInt16();
                    TMP_Glyph g = new TMP_Glyph();
                    g.id = cp;
                    g.x = x; g.y = y; g.width = w; g.height = h;
                    g.xOffset = xo; g.yOffset = yo; g.xAdvance = xa;
                    g.scale = 1f;
                    if (page >= 0 && page < pages) perPage[page].Add(g);
                }

                Shader sh = Shader.Find("TextMeshPro/Bitmap");
                if (sh == null) sh = Shader.Find("TextMeshPro/Distance Field");
                if (sh == null) { Log("no TMP shader found"); return; }
                Material proto = FindBitmapMaterial();

                object settings = null;
                try
                {
                    PropertyInfo pi = typeof(TMP_Settings).GetProperty("instance",
                        BindingFlags.Public | BindingFlags.Static);
                    if (pi != null) settings = pi.GetValue(null, null);
                }
                catch (Exception e) { Log("TMP_Settings.instance failed: " + e.Message); }

                List<TMP_FontAsset> fallbacks = null;
                if (settings != null) fallbacks = R.Field(settings, "m_fallbackFontAssets") as List<TMP_FontAsset>;
                if (fallbacks == null) fallbacks = new List<TMP_FontAsset>();

                int built = 0;
                for (int i = 0; i < pages; i++)
                {
                    byte[] raw = br.ReadBytes(aw * ah);

                    Texture2D tex = new Texture2D(aw, ah, TextureFormat.Alpha8, false);
                    tex.name = "ACCN CJK Atlas " + i;
                    tex.filterMode = FilterMode.Bilinear;
                    tex.wrapMode = TextureWrapMode.Clamp;
                    tex.LoadRawTextureData(raw);
                    tex.Apply(false, false);

                    Material mat = proto != null ? new Material(proto) : new Material(sh);
                    mat.name = "ACCN CJK Material " + i;
                    mat.SetTexture("_MainTex", tex);
                    // TMP's bitmap shader derives its sampling offsets from these; a
                    // material built from scratch leaves them at 0 and the shader then
                    // samples past the glyph rect (neighbour ink shows up as specks).
                    mat.SetFloat("_TextureWidth", aw);
                    mat.SetFloat("_TextureHeight", ah);
                    mat.SetFloat("_GradientScale", 1f);
                    mat.SetFloat("_ScaleRatioA", 1f);
                    mat.SetFloat("_ScaleRatioB", 1f);
                    mat.SetFloat("_ScaleRatioC", 1f);
                    mat.SetFloat("_FaceDilate", 0f);
                    mat.SetFloat("_OutlineWidth", 0f);
                    mat.SetFloat("_OutlineSoftness", 0f);
                    mat.SetFloat("_UnderlaySoftness", 0f);
                    mat.SetFloat("_WeightNormal", 0f);
                    mat.SetFloat("_WeightBold", 0.75f);

                    TMP_FontAsset fa = ScriptableObject.CreateInstance<TMP_FontAsset>();
                    fa.name = "ACCN CJK " + i;

                    FaceInfo fi = new FaceInfo();
                    fi.Name = "ACCN CJK " + i;
                    fi.PointSize = pointSize;
                    fi.Scale = 1f;
                    fi.CharacterCount = perPage[i].Count;
                    fi.LineHeight = lineHeight;
                    fi.Baseline = 0f;
                    fi.Ascender = ascender;
                    fi.CapHeight = capHeight;
                    fi.Descender = descender;
                    fi.CenterLine = (ascender + descender) * 0.5f;
                    fi.SuperscriptOffset = capHeight;
                    fi.SubscriptOffset = descender * 0.5f;
                    fi.SubSize = 0.5f;
                    fi.Underline = 0f;
                    fi.UnderlineThickness = pointSize * 0.0676f;
                    fi.strikethrough = pointSize * 0.2432f;
                    fi.strikethroughThickness = pointSize * 0.0135f;
                    fi.TabWidth = pointSize * 2f;
                    fi.Padding = 0f;
                    fi.AtlasWidth = aw;
                    fi.AtlasHeight = ah;

                    Dictionary<int, TMP_Glyph> cd = new Dictionary<int, TMP_Glyph>();
                    for (int k = 0; k < perPage[i].Count; k++) cd[perPage[i][k].id] = perPage[i][k];

                    R.Set(fa, "m_fontInfo", fi);
                    R.Set(fa, "atlas", tex);
                    R.Set(fa, "m_glyphInfoList", perPage[i]);
                    R.Set(fa, "m_characterDictionary", cd);
                    R.Set(fa, "m_kerningDictionary", new Dictionary<int, TMPro.KerningPair>());
                    R.Set(fa, "fontAssetType", TMP_FontAsset.FontAssetTypes.Bitmap);
                    R.Set(fa, "material", mat);
                    R.Set(fa, "hashCode", ("ACCN CJK " + i).GetHashCode());
                    R.Set(fa, "materialHashCode", mat.name.GetHashCode());

                    _fontAssets.Add(fa);
                    fallbacks.Add(fa);
                    built++;
                }

                if (settings != null && built > 0)
                    R.Set(settings, "m_fallbackFontAssets", fallbacks);

                _fontPages = built;
                Log("tmp fonts built pages=" + built + " glyphs=" + count + " fallbacks=" + fallbacks.Count);
            }
        }

        // ---------------------------------------------------------- ugui font --

        static Font MakeUiFont()
        {
            string[] names = new string[]
            {
                "Microsoft YaHei UI", "Microsoft YaHei", "SimHei", "SimSun",
                "DengXian", "KaiTi", "FangSong", "Noto Sans CJK SC",
                "Source Han Sans SC", "PingFang SC", "Heiti SC", "Arial Unicode MS"
            };
            Font f = null;
            try { f = Font.CreateDynamicFontFromOSFont(names, 24); }
            catch (Exception e) { Log("CreateDynamicFontFromOSFont(names) failed: " + e.Message); }
            if (f == null)
            {
                try { f = Font.CreateDynamicFontFromOSFont("Arial", 24); }
                catch (Exception) { }
            }
            if (f != null)
            {
                try { f.name = "ACCN CJK UI"; }
                catch (Exception) { }
                Log("ui font=" + f.name);
            }
            return f;
        }

        // ------------------------------------------------------------- others --

        static void Spawn()
        {
            if (_spawned) return;
            _spawned = true;
            GameObject go = new GameObject("ACCN.Watcher");
            go.hideFlags = HideFlags.HideAndDontSave;
            UnityEngine.Object.DontDestroyOnLoad(go);
            go.AddComponent<Watcher>();
        }

        internal static bool HasCjk(string s) { return TextUtil.HasCjk(s); }

        internal static void Log(string msg) { Logger.Write(msg); }
    }

    // Periodic sweep: Chinese UGUI text gets the OS font, the rest gets its own font back.
    public class Watcher : MonoBehaviour
    {
        readonly Dictionary<int, Font> _orig = new Dictionary<int, Font>();
        float _next;
        int _frame;
        string _lang;

        void Update()
        {
            _frame++;
            try
            {
                if (_frame == 5) LateCheck();
                if (Time.unscaledTime >= _next)
                {
                    _next = Time.unscaledTime + 0.25f;
                    Sweep();
                }
            }
            catch (Exception e) { Bootstrap.Log("watcher: " + e.Message); }
        }

        void LateCheck()
        {
            Type uiT = R.Find("UIManager");
            object ui = R.Instance(uiT);
            object panel = ui == null ? null : R.Field(ui, "optionsPanel");
            object dropObj = panel == null ? null : R.Field(panel, "languageDrop");
            Dropdown drop = dropObj as Dropdown;
            if (drop != null && Bootstrap.FixDropdown(drop))
                Bootstrap.Log("late: dropdown fixed, options=" + drop.options.Count);

            Type locT = R.Find("Localizer");
            object loc = R.Instance(locT);
            if (loc == null) return;
            string cur = R.Field(loc, "currentLanguage") as string;
            int want = (int)(R.StaticField(R.Find("Settings"), "language") ?? 0);
            if (want == Bootstrap.CnIndex && cur != Bootstrap.CnLang)
            {
                Bootstrap.ApplyLanguage();
                Bootstrap.Log("late: forced Cn (was " + cur + ")");
            }
            Bootstrap.EnsureJournalTitles();
        }

        void Sweep()
        {
            // journal titles follow the active language
            object loc = R.Instance(R.Find("Localizer"));
            string cur = loc == null ? null : R.Field(loc, "currentLanguage") as string;
            if (cur != null && cur != _lang)
            {
                _lang = cur;
                Bootstrap.EnsureJournalTitles();
            }

            Font cjk = Bootstrap.UiFont;
            if (cjk == null) return;
            UnityEngine.Object[] all = Resources.FindObjectsOfTypeAll(typeof(Text));
            if (all == null) return;
            for (int i = 0; i < all.Length; i++)
            {
                Text tx = all[i] as Text;
                if (tx == null) continue;
                if (!tx.gameObject.scene.IsValid()) continue;      // prefab / asset templates
                string s = tx.text;
                if (s == null || s.Length == 0) continue;
                int id = tx.GetInstanceID();
                if (Bootstrap.HasCjk(s))
                {
                    if (tx.font != cjk)
                    {
                        if (!_orig.ContainsKey(id)) _orig[id] = tx.font;
                        tx.font = cjk;
                    }
                }
                else if (tx.font == cjk && _orig.ContainsKey(id) && _orig[id] != null)
                {
                    tx.font = _orig[id];
                }
            }
        }
    }

    public static class TextUtil
    {
        public static bool HasCjk(string s)
        {
            if (s == null) return false;
            for (int i = 0; i < s.Length; i++)
            {
                char c = s[i];
                if (c >= 0x2E80 && c <= 0x9FFF) return true;
                if (c >= 0x3000 && c <= 0x303F) return true;
                if (c >= 0xF900 && c <= 0xFAFF) return true;
                if (c >= 0xFF00 && c <= 0xFFEF) return true;
                if (c == 0x2014 || c == 0x2026 || c == 0x00B7) return true;
            }
            return false;
        }
    }

    public static class Logger
    {
        static string _path;
        static bool _dead;

        public static void Write(string msg)
        {
            try { Debug.Log("[ACCN] " + msg); }
            catch (Exception) { }
            if (_dead) return;
            try
            {
                if (_path == null)
                {
                    try
                    {
                        string p = Path.Combine(Application.persistentDataPath, "ACCN.log");
                        string dir = Path.GetDirectoryName(p);
                        if (!string.IsNullOrEmpty(dir) && !Directory.Exists(dir)) Directory.CreateDirectory(dir);
                        if (File.Exists(p) && new FileInfo(p).Length > 4 * 1024 * 1024) File.Delete(p);
                        _path = p;
                    }
                    catch (Exception)
                    {
                        _path = Path.Combine(Path.GetTempPath(), "ACCN.log");
                    }
                }
                using (StreamWriter w = new StreamWriter(_path, true, Encoding.UTF8))
                {
                    w.WriteLine(DateTime.Now.ToString("HH:mm:ss.fff") + "  " + msg);
                }
            }
            catch (Exception) { _dead = true; }
        }
    }

    // Game types are resolved by name so ACChinese never links against
    // Assembly-CSharp (no circular reference, works on both original and patched dll).
    public static class R
    {
        public static Type Find(string name)
        {
            Assembly[] asms = AppDomain.CurrentDomain.GetAssemblies();
            for (int i = 0; i < asms.Length; i++)
            {
                try
                {
                    Type t = asms[i].GetType(name, false);
                    if (t != null) return t;
                }
                catch (Exception) { }
            }
            return Type.GetType(name + ", Assembly-CSharp", false);
        }

        public static object Field(object obj, string name)
        {
            if (obj == null) return null;
            for (Type t = obj.GetType(); t != null; t = t.BaseType)
            {
                FieldInfo f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic |
                    BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly);
                if (f != null) return f.GetValue(f.IsStatic ? null : obj);
            }
            return null;
        }

        public static object StaticField(Type t, string name)
        {
            if (t == null) return null;
            for (Type x = t; x != null; x = x.BaseType)
            {
                FieldInfo f = x.GetField(name, BindingFlags.Public | BindingFlags.NonPublic |
                    BindingFlags.Static | BindingFlags.DeclaredOnly);
                if (f != null) return f.GetValue(null);
            }
            return null;
        }

        public static bool Set(object obj, string name, object val)
        {
            if (obj == null) return false;
            for (Type t = obj.GetType(); t != null; t = t.BaseType)
            {
                FieldInfo f = t.GetField(name, BindingFlags.Public | BindingFlags.NonPublic |
                    BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly);
                if (f != null) { f.SetValue(f.IsStatic ? null : obj, val); return true; }
            }
            return false;
        }

        public static object Instance(Type t)
        {
            if (t == null) return null;
            for (Type x = t; x != null; x = x.BaseType)
            {
                PropertyInfo p = x.GetProperty("Instance", BindingFlags.Public | BindingFlags.NonPublic |
                    BindingFlags.Static | BindingFlags.DeclaredOnly);
                if (p != null) { try { return p.GetValue(null, null); } catch (Exception) { } }
                FieldInfo f = x.GetField("instance", BindingFlags.Public | BindingFlags.NonPublic |
                    BindingFlags.Static | BindingFlags.DeclaredOnly);
                if (f != null) { try { return f.GetValue(null); } catch (Exception) { } }
            }
            return null;
        }

        public static Stream Resource(string name)
        {
            try { return Assembly.GetExecutingAssembly().GetManifestResourceStream(name); }
            catch (Exception) { return null; }
        }
    }
}
