"""Teach the existing whole-estate audit how to verify a structural opening."""

from pathlib import Path
import sys

path = Path(sys.argv[1])
source = path.read_text(encoding='utf-8')
if 'OpeningCoverageProbes' in source:
    raise SystemExit(0)

before_counters = '    int32 GroundProbes = 0;'
assert source.count(before_counters) == 1
source = source.replace(before_counters, '''    TArray<uint8> Openings;
    FFileHelper::LoadFileToArray(Openings, *(SourceDirectory() / TEXT("estate_visibility.r8")));
    const FCollisionQueryParams StructuralCoverage(SCENE_QUERY_STAT(EstateStructure), true);
    int32 OpeningCoverageProbes = 0;
''' + before_counters)
old = '''        if (!Ground(XY, Hit))
        {
            (Seam ? SeamErrors : Holes).Add(MakeShared<FJsonValueObject>(MakePoint()));
            return;
        }'''
new = '''        if (!Ground(XY, Hit))
        {
            bool bInOpening = false;
            if (Openings.Num() == Vertices * Vertices)
            {
                for (int32 V = FMath::Max(0, Y - 1); V <= FMath::Min(Vertices - 1, Y + 1); ++V)
                {
                    for (int32 U = FMath::Max(0, X - 1); U <= FMath::Min(Vertices - 1, X + 1); ++U)
                    {
                        bInOpening |= Openings[V * Vertices + U] != 0;
                    }
                }
            }
            // A declared cut still needs physical support below it. A missing
            // Landscape cell cannot pass only because it was in the mask.
            FHitResult Support;
            if (bInOpening)
            {
                ++OpeningCoverageProbes;
                if (World->LineTraceSingleByChannel(Support, FVector(XY, 140), FVector(XY, -400),
                        ECC_Visibility, StructuralCoverage) && Support.GetActor()
                    && (Support.GetActor()->ActorHasTag(TEXT("EstateBasement"))
                        || Support.GetActor()->ActorHasTag(TEXT("EstateStair"))))
                {
                    return;
                }
            }
            (Seam ? SeamErrors : Holes).Add(MakeShared<FJsonValueObject>(MakePoint()));
            return;
        }'''
assert source.count(old) == 1
source = source.replace(old, new)
assert 'World->LineTraceTestByChannel(Eye, End, ECC_Visibility, TerrainOnly)' in source
source = source.replace('World->LineTraceTestByChannel(Eye, End, ECC_Visibility, TerrainOnly)',
                        'World->LineTraceTestByChannel(Eye, End, ECC_Visibility, StructuralCoverage)')
component_line = '    Summary->SetNumberField(TEXT("component_join_probes"), SeamProbes);'
assert source.count(component_line) == 1
source = source.replace(component_line, component_line+'\n'
    '    Summary->SetNumberField(TEXT("structural_opening_probes"), OpeningCoverageProbes);')
path.write_text(source, encoding='utf-8')
