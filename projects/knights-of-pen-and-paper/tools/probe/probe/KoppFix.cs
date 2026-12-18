using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using BepInEx;

namespace KoppFix
{
    [BepInPlugin("kopp.fix", "Kopp UI Order Fix", "5.0")]
    public class FontFixPlugin : BaseUnityPlugin
    {
        private Type tPanel;
        private Type tDC;
        private float acc = 0f;
        private string lastMap = "";
        private Dictionary<int, float> stamp = new Dictionary<int, float>();
        private Dictionary<int, bool> active = new Dictionary<int, bool>();

        private void Start()
        {
            tPanel = Type.GetType("UIPanel, Assembly-CSharp");
            tDC = Type.GetType("UIDrawCall, Assembly-CSharp");
            Debug.Log("[KoppFix] v5 start panel=" + (tPanel != null) + " dc=" + (tDC != null));
        }

        private static FieldInfo F(object o, string name)
        {
            if (o == null) return null;
            Type t = o.GetType();
            while (t != null)
            {
                FieldInfo f = t.GetField(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (f != null) return f;
                t = t.BaseType;
            }
            return null;
        }

        // lexicographic hierarchy compare: root-most sibling index first
        private static List<int> PathOf(Transform tr)
        {
            List<int> p = new List<int>();
            while (tr != null) { p.Add(tr.GetSiblingIndex()); tr = tr.parent; }
            p.Reverse();
            return p;
        }

        private static int ComparePath(List<int> a, List<int> b)
        {
            int n = Mathf.Min(a.Count, b.Count);
            for (int i = 0; i < n; i++)
                if (a[i] != b[i]) return a[i].CompareTo(b[i]);
            return a.Count.CompareTo(b.Count);
        }

        private void Update()
        {
            acc += Time.deltaTime;
            if (acc < 0.5f) return;
            acc = 0f;
            if (tPanel == null) { tPanel = Type.GetType("UIPanel, Assembly-CSharp"); if (tPanel == null) return; }
            if (tDC == null) { tDC = Type.GetType("UIDrawCall, Assembly-CSharp"); if (tDC == null) return; }

            UnityEngine.Object[] ps = Resources.FindObjectsOfTypeAll(tPanel);
            List<Component> panels = new List<Component>();
            foreach (UnityEngine.Object po in ps)
            {
                Component p = po as Component;
                if (p == null || !p.gameObject.activeInHierarchy) continue;
                object dcList = F(p, "mDrawCalls").GetValue(p);
                IEnumerable list = dcList as IEnumerable;
                if (list == null) continue;
                bool has = false;
                foreach (object d in list) { if (d != null) { has = true; break; } }
                if (has) panels.Add(p);
            }
            if (panels.Count == 0) return;

            // stamp activation time per panel: later activated = drawn on top
            foreach (Component p in panels)
            {
                int id = p.GetInstanceID();
                if (!stamp.ContainsKey(id)) { stamp[id] = 0f; active[id] = true; }
                else if (!active[id]) { stamp[id] = Time.time; active[id] = true; }
            }
            // clear actives that disappeared
            List<int> gone = new List<int>();
            foreach (KeyValuePair<int, bool> kv in active) if (!panels.Exists(delegate (Component c) { return c.GetInstanceID() == kv.Key; })) gone.Add(kv.Key);
            foreach (int g in gone) { active[g] = false; }

            panels.Sort(delegate (Component a, Component b) {
                float sa = stamp[a.GetInstanceID()], sb2 = stamp[b.GetInstanceID()];
                if (sa != sb2) return sa.CompareTo(sb2);
                return ComparePath(PathOf(a.transform), PathOf(b.transform));
            });

            string map = "";
            int scene = 0;
            for (int i = 0; i < panels.Count; i++)
            {
                int baseOrder = (i + 1) * 10;
                IEnumerable dcs = (IEnumerable)F(panels[i], "mDrawCalls").GetValue(panels[i]);
                int sub = 0;
                foreach (object d in dcs)
                {
                    if (d == null) continue;
                    Component dc = d as Component;
                    FieldInfo renF = F(dc, "mRen");
                    MeshRenderer ren = renF == null ? null : renF.GetValue(dc) as MeshRenderer;
                    if (ren == null) continue;
                    PropertyInfo matP = dc.GetType().GetProperty("material", BindingFlags.Instance | BindingFlags.Public);
                    Material mat = matP == null ? null : matP.GetValue(dc, null) as Material;
                    bool isFont = mat != null && mat.mainTexture != null && mat.mainTexture.name == "MunroFont";
                    int order = baseOrder + (isFont ? 5 : sub);
                    if (!isFont) sub++;
                    if (ren.sortingOrder != order) { ren.sortingOrder = order; scene++; }
                }
                map += panels[i].name + "=" + baseOrder + " ";
            }
            if (map != lastMap) { Debug.Log("[KoppFix] v5 order map: " + map); lastMap = map; }
            if (scene > 0) Debug.Log("[KoppFix] v5 set sortingOrder on " + scene + " drawcalls");
        }
    }
}
