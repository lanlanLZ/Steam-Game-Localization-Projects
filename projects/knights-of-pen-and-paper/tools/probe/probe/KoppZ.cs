using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using BepInEx;

namespace KoppFix
{
    [BepInPlugin("kopp.zfix", "Kopp Label Z Fix", "6.0")]
    public class LabelZPlugin : BaseUnityPlugin
    {
        private Type tLabel;
        private float acc = 0f;
        private Dictionary<int, float> baseZ = new Dictionary<int, float>();
        private const float Nudge = 0.02f;

        private void Start()
        {
            tLabel = Type.GetType("UILabel, Assembly-CSharp");
            Debug.Log("[KoppZ] start label=" + (tLabel != null));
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

        private void Update()
        {
            acc += Time.deltaTime;
            if (acc < 0.5f) return;
            acc = 0f;
            if (tLabel == null) { tLabel = Type.GetType("UILabel, Assembly-CSharp"); if (tLabel == null) return; }

            UnityEngine.Object[] labels = Resources.FindObjectsOfTypeAll(tLabel);
            int n = 0;
            foreach (UnityEngine.Object lo in labels)
            {
                Component c = lo as Component;
                if (c == null || !c.gameObject.activeInHierarchy) continue;
                object font = F(lo, "mFont") == null ? null : F(lo, "mFont").GetValue(lo);
                if (font == null) continue;
                string fn = ((UnityEngine.Object)font).name;
                if (fn != "Munro" && fn != "MunroFont") continue;

                PropertyInfo mp = lo.GetType().GetProperty("material", BindingFlags.Instance | BindingFlags.Public);
                Material m = mp == null ? null : mp.GetValue(lo, null) as Material;
                if (m == null || m.mainTexture == null || m.mainTexture.name != "MunroFont") continue;

                int id = c.GetInstanceID();
                Transform tr = c.transform;
                Vector3 p = tr.localPosition;
                if (!baseZ.ContainsKey(id)) { baseZ[id] = p.z; }
                float want = baseZ[id] - Nudge;
                if (Mathf.Abs(p.z - want) > 0.0001f)
                {
                    p.z = want;
                    tr.localPosition = p;
                    n++;
                }
            }
            if (n > 0) Debug.Log("[KoppZ] nudged " + n + " labels");
        }
    }
}
