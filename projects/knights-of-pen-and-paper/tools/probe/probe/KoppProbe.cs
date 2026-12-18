using System;
using System.Collections;
using System.Reflection;
using System.Text;
using UnityEngine;
using BepInEx;

namespace KoppProbe
{
    [BepInPlugin("kopp.probe", "Kopp Probe", "1.3")]
    public class ProbePlugin : BaseUnityPlugin
    {
        private float acc = 0f;
        private bool boot = false;

        private void Update()
        {
            acc += Time.deltaTime;
            if (!boot && acc > 6f) { boot = true; SafeDump("boot"); }
            if (Input.GetKeyDown(KeyCode.F9)) SafeDump("F9");
        }

        private void SafeDump(string tag)
        {
            try { Dump(tag); } catch (Exception e) { Logger.LogWarning(e.ToString()); }
        }

        private static object Field(object o, string name)
        {
            if (o == null) return null;
            Type t = o.GetType();
            while (t != null)
            {
                FieldInfo f = t.GetField(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (f != null) return f.GetValue(o);
                t = t.BaseType;
            }
            return null;
        }

        private static object Prop(object o, string name)
        {
            if (o == null) return null;
            Type t = o.GetType();
            while (t != null)
            {
                PropertyInfo p = t.GetProperty(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (p != null) return p.GetValue(o, null);
                t = t.BaseType;
            }
            return null;
        }

        private static string MatName(object m)
        {
            Material mat = m as Material;
            if (mat == null) return "null";
            Texture t = mat.mainTexture;
            return mat.name + "[" + (t == null ? "null" : t.name + " " + t.width + "x" + t.height) + "]";
        }

        private static string PanelOf(Component c)
        {
            Type tp = Type.GetType("UIPanel, Assembly-CSharp");
            if (tp == null) return "?";
            Transform tr = c.transform;
            while (tr != null)
            {
                Component p = tr.GetComponent(tp);
                if (p != null) return p.name;
                tr = tr.parent;
            }
            return "-";
        }

        private void Dump(string tag)
        {
            StringBuilder sb = new StringBuilder();
            sb.AppendLine("=== KOPP PROBE DUMP [" + tag + "] t=" + Time.time.ToString("F1") + " ===");
            Type tLabel = Type.GetType("UILabel, Assembly-CSharp");
            Type tDC = Type.GetType("UIDrawCall, Assembly-CSharp");

            if (tLabel != null)
            {
                UnityEngine.Object[] labels = Resources.FindObjectsOfTypeAll(tLabel);
                int shown = 0;
                sb.AppendLine("labels(active) follow:");
                foreach (UnityEngine.Object lo in labels)
                {
                    Component c = lo as Component;
                    if (c == null || !c.gameObject.activeInHierarchy) continue;
                    string text = (string)Field(lo, "mText");
                    if (text == null) text = "";
                    if (text.Length > 18) text = text.Substring(0, 18);
                    Color col = (Color)Field(lo, "mColor");
                    sb.AppendLine(string.Format(
                        "[label]{0} text='{1}' font={2} mat={3} color=({4:F2},{5:F2},{6:F2},{7:F2}) depth={8} pos={9} panel={10}",
                        lo.name, text.Replace("\n", "\\n"),
                        Field(lo, "mFont") == null ? "null" : ((UnityEngine.Object)Field(lo, "mFont")).name,
                        MatName(Prop(lo, "material")),
                        col.r, col.g, col.b, col.a,
                        Field(lo, "mDepth"),
                        c.transform.position.ToString(),
                        PanelOf(c)));
                    if (++shown > 40) break;
                }
            }

            if (tDC != null)
            {
                UnityEngine.Object[] dcs = Resources.FindObjectsOfTypeAll(tDC);
                sb.AppendLine("drawcalls: " + dcs.Length);
                foreach (UnityEngine.Object d in dcs)
                {
                    Component c = d as Component;
                    if (c == null) continue;
                    MeshFilter mf = c.GetComponent<MeshFilter>();
                    int vc = (mf == null || mf.sharedMesh == null) ? -1 : mf.sharedMesh.vertexCount;
                    Renderer r = c.GetComponent<Renderer>();
                    string mat = "?";
                    Material dm = Prop(d, "material") as Material;
                    sb.AppendLine(string.Format("[dc]{0} mat={1} verts={2} active={3} enabled={4} order={5} queue={6} panel={7}",
                        d.name, MatName(dm), vc, c.gameObject.activeInHierarchy,
                        r == null ? "?" : (r is MeshRenderer ? ((MeshRenderer)r).sortingOrder.ToString() : "?"),
                        dm == null ? -1 : dm.renderQueue, PanelOf(c)));
                }
            }

            Logger.LogInfo(sb.ToString());
        }
    }
}
