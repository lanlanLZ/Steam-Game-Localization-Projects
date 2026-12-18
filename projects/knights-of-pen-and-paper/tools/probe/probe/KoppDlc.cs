using System;
using BepInEx;
using UnityEngine;

namespace KoppDlc
{
    [BepInPlugin("kopp.dlc.probe", "Kopp DLC Probe", "1.0")]
    public class Plugin : BaseUnityPlugin
    {
        private float t = 0f;
        private bool done = false;
        private void Update()
        {
            if (done) return;
            t += Time.deltaTime;
            if (t < 3f) return;
            done = true;
            try
            {
                Debug.Log("[KoppDlc] base231740=" + SteamworksManager.IsSubscribedApp(231740u)
                    + " dlc324250_subscribed=" + SteamworksManager.IsSubscribedApp(324250u)
                    + " dlc324250_installed=" + SteamworksManager.IsDlcInstalled(324250)
                    + " dlc238650=" + SteamworksManager.IsSubscribedApp(238650u)
                    + " dlc239240=" + SteamworksManager.IsSubscribedApp(239240u));
            }
            catch (Exception e)
            {
                Debug.Log("[KoppDlc] error " + e);
            }
        }
    }
}
