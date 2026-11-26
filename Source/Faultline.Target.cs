using UnrealBuildTool;
public class FaultlineTarget : TargetRules
{
    public FaultlineTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("Faultline");
    }
}
