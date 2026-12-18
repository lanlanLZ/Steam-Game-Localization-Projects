using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using BepInEx;

namespace KoppFix
{
    [BepInPlugin("kopp.order", "Kopp Draw Order Fix", "8.0")]
    public class OrderPlugin : BaseUnityPlugin
    {
        private Type tPanel;
        private Type tCursor;
        private float acc = 0f;
        private Dictionary<string, Material> cache = new Dictionary<string, Material>();

        private void Start()
        {
            tPanel = Type.GetType("UIPanel, Assembly-CSharp");
            tCursor = Type.GetType("MouseCursor, Assembly-CSharp");
            Debug.Log("[KoppOrder] start panel=" + (tPanel != null) + " cursor=" + (tCursor != null));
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

        private static PropertyInfo P(object o, string name)
        {
            if (o == null) return null;
            Type t = o.GetType();
            while (t != null)
            {
                PropertyInfo p = t.GetProperty(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (p != null) return p;
                t = t.BaseType;
            }
            return null;
        }

        private class PItem
        {
            public Component panel;
            public float z;
            public List<Component> dcs = new List<Component>();
        }

        private MeshRenderer Ren(Component dc)
        {
            FieldInfo f = F(dc, "mRen");
            return f == null ? null : f.GetValue(dc) as MeshRenderer;
        }

        private Material Mat(Component dc)
        {
            PropertyInfo p = P(dc, "material");
            return p == null ? null : p.GetValue(dc, null) as Material;
        }

        private void Update()
        {
            acc += Time.deltaTime;
            if (acc < 0.5f) return;
            acc = 0f;
            if (tPanel == null) { tPanel = Type.GetType("UIPanel, Assembly-CSharp"); if (tPanel == null) return; }

            UnityEngine.Object[] ps = Resources.FindObjectsOfTypeAll(tPanel);
            List<PItem> panels = new List<PItem>();
            foreach (UnityEngine.Object po in ps)
            {
                Component p = po as Component;
                if (p == null || !p.gameObject.activeInHierarchy) continue;
                FieldInfo dcf = F(p, "mDrawCalls");
                IEnumerable dcs = dcf == null ? null : dcf.GetValue(p) as IEnumerable;
                if (dcs == null) continue;
                PItem pi = new PItem();
                pi.panel = p;
                float zsum = 0f; int zn = 0;
                foreach (object d in dcs)
                {
                    Component dc = d as Component;
                    if (dc == null) continue;
                    MeshRenderer ren = Ren(dc);
                    if (ren == null || !ren.enabled) continue;
                    pi.dcs.Add(dc);
                    zsum += ren.transform.position.z; zn++;
                }
                if (pi.dcs.Count == 0) continue;
                pi.z = zsum / zn;
                panels.Add(pi);
            }
            if (panels.Count == 0) return;

            // farthest panel first (larger z = farther)
            panels.Sort(delegate (PItem a, PItem b) { return b.z.CompareTo(a.z); });

            int changed = 0;
            for (int i = 0; i < panels.Count; i++)
            {
                int baseQ = 3000 + i * 10;
                PItem pi = panels[i];
                int pid = pi.panel.GetInstanceID();
                foreach (Component dc in pi.dcs)
                {
                    Material src = Mat(dc);
                    if (src == null) continue;
                    bool isFont = src.mainTexture != null && src.mainTexture.name == "MunroFont";
                    string key = pid + "|" + src.name;
                    Material clone;
                    if (!cache.TryGetValue(key, out clone) || clone == null)
                    {
                        clone = new Material(src);
                        clone.name = "Kopp-" + pi.panel.name + "-" + src.name;
                        cache[key] = clone;
                    }
                    int q = baseQ + (isFont ? 5 : 0);
                    if (clone.renderQueue != q) { clone.renderQueue = q; changed++; }
                    PropertyInfo mp = P(dc, "material");
                    if (mp != null && mp.CanWrite)
                    {
                        Material cur = mp.GetValue(dc, null) as Material;
                        if (cur != clone) { mp.SetValue(dc, clone, null); changed++; }
                    }
                }
            }

            if (tCursor != null)
            {
                UnityEngine.Object[] cs = Resources.FindObjectsOfTypeAll(tCursor);
                foreach (UnityEngine.Object co in cs)
                {
                    Component c = co as Component;
                    if (c == null || !c.gameObject.activeInHierarchy) continue;
                    Type tSprite = Type.GetType("UISprite, Assembly-CSharp");
                    Component[] children = tSprite == null ? c.GetComponentsInChildren(typeof(Component)) : c.GetComponentsInChildren(tSprite);
                    foreach (Component ch in children)
                    {
                        PropertyInfo dcP = P(ch, "drawCall");
                        object dcv = dcP == null ? null : dcP.GetValue(ch, null);
                        Component dcc = dcv as Component;
                        if (dcc == null) continue;
                        MeshRenderer ren = Ren(dcc);
                        if (ren != null && ren.sortingOrder != 999000) { ren.sortingOrder = 999000; changed++; }
                    }
                }
            }
            if (changed > 0) Debug.Log("[KoppOrder] panels=" + panels.Count + " changed=" + changed);
        }
    }
}
