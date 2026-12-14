using UnrealBuildTool;

public class GDUTWalkEditorTarget : TargetRules
{
    public GDUTWalkEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("GDUTWalk");
    }
}
