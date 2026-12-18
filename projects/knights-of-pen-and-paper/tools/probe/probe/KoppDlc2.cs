using System;
using System.Collections.Generic;
using System.Reflection;
using BepInEx;
using UnityEngine;

namespace KoppDlc2
{
    [BepInPlugin("kopp.dlc.probe2", "Kopp DLC Probe 2", "1.0")]
    public class Plugin : BaseUnityPlugin
    {
        private float t = 0f;
        private bool done = false;

        private static object CallStatic(Type ty, string name, params object[] args)
        {
            var mi = ty.GetMethod(name, BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic);
            if (mi == null) return null;
            return mi.Invoke(null, args);
        }

        private void Update()
        {
            if (done) return;
            t += Time.deltaTime;
            if (t < 4f) return;
            done = true;
            try
            {
                object owned = CallStatic(typeof(DLCManager), "IsOwned", DLC_Campaign.Halloween);
                Debug.Log("[KoppDlc2] halloween_owned=" + owned);

                GameLibrary lib = GameLibrary.Instance;
                if (lib == null) { Debug.Log("[KoppDlc2] library null"); return; }
                if (lib.campaigns == null) { Debug.Log("[KoppDlc2] campaigns null"); return; }
                Debug.Log("[KoppDlc2] campaigns=" + lib.campaigns.Count);
                for (int i = 0; i < lib.campaigns.Count; i++)
                {
                    Campaign c = lib.campaigns[i];
                    if (c == null) continue;
                    List<Place> hall = c.GetPlaces(DLC_Campaign.Halloween);
                    Debug.Log("[KoppDlc2] campaign" + i + " name=" + c.name + " campaignName=" + c.campaignName
                        + " initial=" + c.initialPlace + " basePlaces=" + (c.GetPlaces(DLC_Campaign.BaseGame) == null ? -1 : c.GetPlaces(DLC_Campaign.BaseGame).Count)
                        + " halloweenPlaces=" + (hall == null ? -1 : hall.Count));
                    if (hall != null)
                    {
                        for (int j = 0; j < hall.Count; j++)
                        {
                            Place p = hall[j];
                            if (p == null) continue;
                            Debug.Log("[KoppDlc2]   place " + p.name + " level=" + p.level + " dlc=" + p.dlcRequiredToAccess);
                        }
                    }
                }
                if (lib.playersClass != null)
                {
                    for (int k = 0; k < lib.playersClass.Count; k++)
                    {
                        CharacterClass cc = lib.playersClass[k];
                        if (cc == null) continue;
                        if (cc.dlcPreRequisite != DLC_Campaign.BaseGame || cc.dlcPreRequisite != DLC_Campaign.Any)
                            Debug.Log("[KoppDlc2] class " + cc.name + " dlcRequired=" + cc.dlcPreRequisite);
                    }
                }
            }
            catch (Exception e)
            {
                Debug.Log("[KoppDlc2] error " + e);
            }
        }
    }
}
