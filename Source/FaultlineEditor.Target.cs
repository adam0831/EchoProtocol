using UnrealBuildTool;
public class FaultlineEditorTarget : TargetRules
{
    public FaultlineEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("Faultline");
    }
}
