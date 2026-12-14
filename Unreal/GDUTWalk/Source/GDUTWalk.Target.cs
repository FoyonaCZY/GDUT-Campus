using UnrealBuildTool;

public class GDUTWalkTarget : TargetRules
{
    public GDUTWalkTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("GDUTWalk");
    }
}
