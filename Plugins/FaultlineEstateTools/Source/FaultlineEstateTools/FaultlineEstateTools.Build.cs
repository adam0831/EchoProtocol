using UnrealBuildTool;

public class FaultlineEstateTools : ModuleRules
{
    public FaultlineEstateTools(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[]
        {
            "Core", "CoreUObject", "Engine", "UnrealEd", "Landscape",
            "AssetRegistry", "MaterialEditor", "Foliage", "Json"
        });
    }
}
