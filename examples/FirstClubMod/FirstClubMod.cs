using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;

[BepInPlugin("local.tyrone.firstclubmod", "First Club Mod", "1.0.0")]
public sealed class FirstClubMod : BasePlugin
{
    private static ManualLogSource log;
    private static ClubHud lastHud;

    public override void Load()
    {
        log = Log;
        var target = AccessTools.DeclaredMethod(typeof(ClubHud), "UpdateCard", System.Type.EmptyTypes);
        if (target == null)
        {
            Log.LogWarning("This game version has no matching ClubHud.UpdateCard method.");
            return;
        }

        new Harmony("local.tyrone.firstclubmod").Patch(target,
            postfix: new HarmonyMethod(typeof(FirstClubMod), nameof(AfterUpdateCard)));
    }

    private static void AfterUpdateCard(ClubHud __instance)
    {
        if (__instance == lastHud)
            return;

        lastHud = __instance;
        log.LogInfo("Club roster refreshed.");
    }
}
