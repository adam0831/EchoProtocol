#include "AssetRegistry/AssetRegistryModule.h"
#include "Dom/JsonObject.h"
#include "Editor.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FileHelpers.h"
#include "HAL/IConsoleManager.h"
#include "Landscape.h"
#include "LandscapeEdit.h"
#include "LandscapeEditLayer.h"
#include "LandscapeEditTypes.h"
#include "LandscapeInfo.h"
#include "LandscapeLayerInfoObject.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionComponentMask.h"
#include "Materials/MaterialExpressionConstant3Vector.h"
#include "Materials/MaterialExpressionLinearInterpolate.h"
#include "Materials/MaterialExpressionPixelDepth.h"
#include "Materials/MaterialExpressionSaturate.h"
#include "Materials/MaterialExpressionSubtract.h"
#include "Materials/MaterialExpressionLandscapeLayerBlend.h"
#include "Materials/MaterialExpressionLandscapeVisibilityMask.h"
#include "Materials/MaterialExpressionMultiply.h"
#include "Materials/MaterialExpressionScalarParameter.h"
#include "Materials/MaterialExpressionTextureSampleParameter2D.h"
#include "Materials/MaterialExpressionVectorParameter.h"
#include "Materials/MaterialExpressionWorldPosition.h"
#include "MaterialEditingLibrary.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
DEFINE_LOG_CATEGORY_STATIC(LogEstateTools, Log, All);

constexpr TCHAR StagingMap[] = TEXT("L_EchoProtocol_Mansion_Landscape");
constexpr TCHAR MaterialPackage[] = TEXT("/Game/Assets/PolyHaven/MansionLandscape/M_EstateLandscape");
constexpr int32 Vertices = 1009;
constexpr int32 SectionQuads = 63;
constexpr int32 SectionsPerSide = 2;

FString SourceDirectory()
{
    return FPaths::ProjectDir() / TEXT("SourceArt/MansionLandscape");
}

TSharedPtr<FJsonObject> ReadJson(const FString& Path)
{
    FString Content;
    TSharedPtr<FJsonObject> Result;
    if (FFileHelper::LoadFileToString(Content, *Path))
    {
        FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Content), Result);
    }
    return Result;
}

struct FEstateInput
{
    TSharedPtr<FJsonObject> Document;
    TArray<uint16> Heights;
    FVector Origin = FVector::ZeroVector;
    double Spacing = 0.0;
    double VerticalScale = 0.0;

    bool Read()
    {
        Document = ReadJson(SourceDirectory() / TEXT("estate_grade.json"));
        if (!Document || Document->GetIntegerField(TEXT("vertices")) != Vertices)
        {
            return false;
        }
        const auto& XY = Document->GetArrayField(TEXT("origin_cm"));
        if (XY.Num() != 2)
        {
            return false;
        }
        Origin = FVector(XY[0]->AsNumber(), XY[1]->AsNumber(), 0.0);
        Spacing = Document->GetNumberField(TEXT("spacing_cm"));
        VerticalScale = Document->GetNumberField(TEXT("z_scale"));
        TArray<uint8> Raw;
        if (!FFileHelper::LoadFileToArray(Raw, *(SourceDirectory() / TEXT("estate_grade.r16")))
            || Raw.Num() != Vertices * Vertices * sizeof(uint16) || Spacing != 50.0 || VerticalScale <= 0.0)
        {
            return false;
        }
        Heights.SetNumUninitialized(Vertices * Vertices);
        FMemory::Memcpy(Heights.GetData(), Raw.GetData(), Raw.Num());
        return true;
    }

    double GetHeightCm(int32 X, int32 Y) const
    {
        return (int32(Heights[Y * Vertices + X]) - 32768) * VerticalScale / 128.0;
    }
};

template <typename T>
T* MaterialNode(UMaterial& Material, int32 X, int32 Y)
{
    return CastChecked<T>(UMaterialEditingLibrary::CreateMaterialExpression(&Material, T::StaticClass(), X, Y));
}

void AddMaterialLayer(UMaterialExpressionLandscapeLayerBlend& Blend, FName Layer, UMaterialExpression& Input)
{
    FLayerBlendInput& NewLayer = Blend.Layers.AddDefaulted_GetRef();
    NewLayer.LayerName = Layer;
    NewLayer.BlendType = LB_WeightBlend;
    NewLayer.PreviewWeight = Layer == TEXT("Lawn") ? 1.0f : 0.0f;
    NewLayer.LayerInput.Connect(0, &Input);
}

UMaterial* CreateEstateMaterial(const TArray<TSharedPtr<FJsonValue>>& Names, TArray<UPackage*>& Packages)
{
    if (UMaterial* Existing = LoadObject<UMaterial>(nullptr, *(FString(MaterialPackage) + TEXT(".M_EstateLandscape"))))
    {
        return Existing;
    }
    const auto Sources = ReadJson(FPaths::ProjectDir() / TEXT("AI/landscape_material_sources.json"));
    if (!Sources)
    {
        return nullptr;
    }
    struct FTextures
    {
        FName Layer;
        float Metres = 0;
        UTexture2D* Color = nullptr;
        UTexture2D* Normal = nullptr;
        UTexture2D* Roughness = nullptr;
    };
    TArray<FTextures> Textures;
    for (const auto& Name : Names)
    {
        const FString Label = Name->AsString();
        const auto& Data = Sources->GetObjectField(Label);
        FTextures Layer;
        Layer.Layer = FName(Label);
        Layer.Metres = Data->GetNumberField(TEXT("tile_m"));
        Layer.Color = LoadObject<UTexture2D>(nullptr, *Data->GetStringField(TEXT("Color")));
        Layer.Normal = LoadObject<UTexture2D>(nullptr, *Data->GetStringField(TEXT("Normal")));
        Layer.Roughness = LoadObject<UTexture2D>(nullptr, *Data->GetStringField(TEXT("Roughness")));
        if (Layer.Metres <= 0 || !Layer.Color || !Layer.Normal || !Layer.Roughness)
        {
            UE_LOG(LogEstateTools, Error, TEXT("Missing real texture inputs for %s"), *Label);
            return nullptr;
        }
        Textures.Add(Layer);
    }
    UPackage* Package = CreatePackage(MaterialPackage);
    UMaterial* Material = NewObject<UMaterial>(Package, TEXT("M_EstateLandscape"), RF_Public | RF_Standalone | RF_Transactional);
    auto* WorldPosition = MaterialNode<UMaterialExpressionWorldPosition>(*Material, -1600, -160);
    auto* PositionXY = MaterialNode<UMaterialExpressionComponentMask>(*Material, -1340, -160);
    PositionXY->R = true;
    PositionXY->G = true;
    PositionXY->Input.Connect(0, WorldPosition);
    auto* ColorBlend = MaterialNode<UMaterialExpressionLandscapeLayerBlend>(*Material, -240, -250);
    auto* NormalBlend = MaterialNode<UMaterialExpressionLandscapeLayerBlend>(*Material, -240, 0);
    auto* RoughBlend = MaterialNode<UMaterialExpressionLandscapeLayerBlend>(*Material, -240, 250);
    for (int32 Index = 0; Index < Textures.Num(); ++Index)
    {
        const FTextures& Layer = Textures[Index];
        const int32 Row = Index * 440;
        const FString Label = Layer.Layer.ToString();
        auto* Repeat = MaterialNode<UMaterialExpressionScalarParameter>(*Material, -1330, Row + 70);
        Repeat->ParameterName = FName(Label + TEXT("_RepeatsPerCm"));
        Repeat->DefaultValue = 1.0f / (Layer.Metres * 100.0f);
        auto* UV = MaterialNode<UMaterialExpressionMultiply>(*Material, -1020, Row);
        UV->A.Connect(0, PositionXY);
        UV->B.Connect(0, Repeat);
        auto Sample = [&](UTexture2D* Texture, EMaterialSamplerType Type, const TCHAR* Suffix, int32 Col)
        {
            auto* Node = MaterialNode<UMaterialExpressionTextureSampleParameter2D>(*Material, -830 + Col * 180, Row);
            Node->ParameterName = FName(Label + TEXT("_") + Suffix);
            Node->Texture = Texture;
            Node->SamplerType = Type;
            Node->SamplerSource = SSM_Wrap_WorldGroupSettings;
            Node->Coordinates.Connect(0, UV);
            return Node;
        };
        AddMaterialLayer(*ColorBlend, Layer.Layer, *Sample(Layer.Color, SAMPLERTYPE_Color, TEXT("Color"), 0));
        AddMaterialLayer(*NormalBlend, Layer.Layer, *Sample(Layer.Normal, SAMPLERTYPE_Normal, TEXT("Normal"), 1));
        auto* Roughness = Sample(Layer.Roughness, SAMPLERTYPE_Masks, TEXT("Roughness"), 2);
        FLayerBlendInput& RoughLayer = RoughBlend->Layers.AddDefaulted_GetRef();
        RoughLayer.LayerName = Layer.Layer;
        RoughLayer.BlendType = LB_WeightBlend;
        RoughLayer.PreviewWeight = Layer.Layer == TEXT("Lawn") ? 1.0f : 0.0f;
        RoughLayer.LayerInput.Connect(1, Roughness);
    }
    UMaterialEditingLibrary::ConnectMaterialProperty(ColorBlend, TEXT(""), MP_BaseColor);
    UMaterialEditingLibrary::ConnectMaterialProperty(NormalBlend, TEXT(""), MP_Normal);
    UMaterialEditingLibrary::ConnectMaterialProperty(RoughBlend, TEXT(""), MP_Roughness);
    UMaterialEditingLibrary::RecompileMaterial(Material);
    FAssetRegistryModule::AssetCreated(Material);
    Package->MarkPackageDirty();
    Packages.Add(Package);
    return Material;
}

void ImportEstateLandscape()
{
    UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
    if (!World || World->GetMapName() != StagingMap || TActorIterator<ALandscape>(World))
    {
        UE_LOG(LogEstateTools, Error, TEXT("Import requires the empty Landscape staging map."));
        return;
    }
    FEstateInput Input;
    if (!Input.Read())
    {
        UE_LOG(LogEstateTools, Error, TEXT("The grade file is missing or does not match the estate grid."));
        return;
    }
    const auto& LayerNames = Input.Document->GetArrayField(TEXT("layer_names"));
    TArray<FLandscapeImportLayerInfo> Layers;
    TArray<UPackage*> Packages;
    for (const auto& Entry : LayerNames)
    {
        const FString Name = Entry->AsString();
        const FString RawPath = SourceDirectory() / (Name + TEXT(".r8"));
        FLandscapeImportLayerInfo Layer{FName(Name)};
        if (!FFileHelper::LoadFileToArray(Layer.LayerData, *RawPath) || Layer.LayerData.Num() != Input.Heights.Num())
        {
            UE_LOG(LogEstateTools, Error, TEXT("Invalid paint data for %s"), *Name);
            return;
        }
        const FString AssetName = TEXT("LI_Estate_") + Name;
        const FString PackageName = TEXT("/Game/Environment/MansionLandscape/Layers/") + AssetName;
        Layer.LayerInfo = LoadObject<ULandscapeLayerInfoObject>(nullptr, *(PackageName + TEXT(".") + AssetName));
        if (!Layer.LayerInfo)
        {
            UPackage* Package = CreatePackage(*PackageName);
            Layer.LayerInfo = NewObject<ULandscapeLayerInfoObject>(Package, FName(AssetName), RF_Public | RF_Standalone);
            Layer.LayerInfo->SetLayerName(FName(Name), false);
            Layer.LayerInfo->SetBlendMethod(ELandscapeTargetLayerBlendMethod::FinalWeightBlending, false);
            FAssetRegistryModule::AssetCreated(Layer.LayerInfo.Get());
            Package->MarkPackageDirty();
            Packages.Add(Package);
        }
        Layer.SourceFilePath = FPaths::ConvertRelativePathToFull(RawPath);
        Layers.Add(MoveTemp(Layer));
    }
    UMaterial* Material = CreateEstateMaterial(LayerNames, Packages);
    if (!Material || (!Packages.IsEmpty() && !UEditorLoadingAndSavingUtils::SavePackages(Packages, true)))
    {
        UE_LOG(LogEstateTools, Error, TEXT("Could not save the six paint layers and Landscape material."));
        return;
    }
    ALandscape* Landscape = World->SpawnActor<ALandscape>(Input.Origin, FRotator::ZeroRotator);
    Landscape->SetActorLabel(TEXT("Continuous estate ground"));
    Landscape->SetActorRelativeScale3D(FVector(Input.Spacing, Input.Spacing, Input.VerticalScale));
    Landscape->LandscapeMaterial = Material;
    TMap<FGuid, TArray<uint16>> HeightData;
    HeightData.Add(FGuid(), MoveTemp(Input.Heights));
    TMap<FGuid, TArray<FLandscapeImportLayerInfo>> PaintData;
    PaintData.Add(FGuid(), Layers);
    const FString GradePath = FPaths::ConvertRelativePathToFull(SourceDirectory() / TEXT("estate_grade.r16"));
    Landscape->Import(FGuid::NewGuid(), 0, 0, Vertices - 1, Vertices - 1, SectionsPerSide, SectionQuads,
        HeightData, *GradePath, PaintData, ELandscapeImportAlphamapType::Additive, TArrayView<const FLandscapeLayer>());
    ULandscapeInfo* Info = Landscape->GetLandscapeInfo();
    if (!Info)
    {
        UE_LOG(LogEstateTools, Error, TEXT("The Landscape failed to register."));
        return;
    }
    Info->UpdateLayerInfoMap(Landscape);
    for (const FLandscapeImportLayerInfo& Layer : Layers)
    {
        Landscape->AddTargetLayer(Layer.LayerName, FLandscapeTargetLayerSettings(Layer.LayerInfo, Layer.SourceFilePath));
    }
    Landscape->MarkPackageDirty();
    UE_LOG(LogEstateTools, Display, TEXT("ESTATE_IMPORT_OK: one Landscape, %d samples, %d paint layers."),
        Vertices * Vertices, Layers.Num());
}

void SyncEstatePaint(bool bApplyGrade)
{
    UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
    if (!World || World->GetMapName() != StagingMap)
    {
        return;
    }
    TActorIterator<ALandscape> Actor(World);
    if (!Actor)
    {
        return;
    }
    ALandscape* Landscape = *Actor;
    ULandscapeInfo* Info = Landscape->GetLandscapeInfo();
    const ULandscapeEditLayerBase* EditLayer = Landscape->GetEditLayerConst(0);
    FEstateInput Input;
    if (!Info || !EditLayer || !Input.Read())
    {
        return;
    }
    Info->UpdateLayerInfoMap(Landscape);
    FLandscapeEditDataInterface Edit(Info);
    Edit.SetEditLayer(EditLayer->GetGuid());
    if (bApplyGrade)
    {
        Edit.SetHeightData(0, 0, Vertices - 1, Vertices - 1, Input.Heights.GetData(), Vertices, true);
    }
    // The visibility layer opens the daylight end of the buried culvert and
    // the ground-floor stair opening without cutting the Landscape into pieces.
    TArray<UPackage*> MaterialsToSave;
    const FString VisibilityPath = SourceDirectory() / TEXT("estate_visibility.r8");
    if (bApplyGrade && FPaths::FileExists(VisibilityPath))
    {
        TArray<uint8> Visibility;
        UMaterial* Material = Cast<UMaterial>(Landscape->LandscapeMaterial);
        if (!Material || !ALandscapeProxy::VisibilityLayer
            || !FFileHelper::LoadFileToArray(Visibility, *VisibilityPath)
            || Visibility.Num() != Input.Heights.Num())
        {
            UE_LOG(LogEstateTools, Error, TEXT("Could not load the estate's structural openings."));
            return;
        }
        if (Material->GetBlendMode() != BLEND_Masked)
        {
            Material->Modify();
            Material->BlendMode = BLEND_Masked;
            auto* Mask = MaterialNode<UMaterialExpressionLandscapeVisibilityMask>(*Material, 240, 490);
            UMaterialEditingLibrary::ConnectMaterialProperty(Mask, TEXT(""), MP_OpacityMask);
            UMaterialEditingLibrary::RecompileMaterial(Material);
            Material->MarkPackageDirty();
            MaterialsToSave.Add(Material->GetOutermost());
        }
        Edit.SetAlphaData(ALandscapeProxy::VisibilityLayer, 0, 0, Vertices - 1, Vertices - 1,
            Visibility.GetData(), Vertices, ELandscapeLayerPaintingRestriction::None);
    }
    int32 Count = 0;
    for (const auto& Entry : Input.Document->GetArrayField(TEXT("layer_names")))
    {
        const FString Name = Entry->AsString();
        const FString AssetName = TEXT("LI_Estate_") + Name;
        const FString FullPath = TEXT("/Game/Environment/MansionLandscape/Layers/") + AssetName + TEXT(".") + AssetName;
        auto* Layer = LoadObject<ULandscapeLayerInfoObject>(nullptr, *FullPath);
        TArray<uint8> Paint;
        if (!Layer || !FFileHelper::LoadFileToArray(Paint, *(SourceDirectory() / (Name + TEXT(".r8"))))
            || Paint.Num() != Input.Heights.Num())
        {
            UE_LOG(LogEstateTools, Error, TEXT("Could not load Landscape paint for %s"), *Name);
            return;
        }
        const int32 LayerIndex = Info->GetLayerInfoIndex(FName(Name));
        if (LayerIndex == INDEX_NONE)
        {
            UE_LOG(LogEstateTools, Error, TEXT("The Landscape material has no paint target named %s"), *Name);
            return;
        }
        Info->Layers[LayerIndex].LayerInfoObj = Layer;
        Edit.SetAlphaData(Layer, 0, 0, Vertices - 1, Vertices - 1, Paint.GetData(),
            Vertices, ELandscapeLayerPaintingRestriction::None);
        ++Count;
    }
    Edit.Flush();
    Landscape->RequestLayersContentUpdateForceAll();
    Landscape->ForceUpdateLayersContent();
    Landscape->UpdateAllComponentMaterialInstances(true);
    if (!MaterialsToSave.IsEmpty() && !UEditorLoadingAndSavingUtils::SavePackages(MaterialsToSave, true))
    {
        UE_LOG(LogEstateTools, Error, TEXT("Could not save the estate visibility material."));
        return;
    }
    Landscape->MarkPackageDirty();
    UE_LOG(LogEstateTools, Display, TEXT("ESTATE_PAINT_OK: %d Landscape weightmaps, grade applied: %d."), Count, bApplyGrade);
}

UMaterialExpressionLandscapeLayerBlend* GetEstateColorLayers(UMaterial& Material)
{
    return Cast<UMaterialExpressionLandscapeLayerBlend>(
        UMaterialEditingLibrary::GetMaterialPropertyInputNode(&Material, MP_BaseColor));
}

bool ApplyEstateFarDetail(UMaterial& Material, UMaterialExpressionLandscapeLayerBlend& Color)
{
    auto* Normal = Cast<UMaterialExpressionLandscapeLayerBlend>(
        UMaterialEditingLibrary::GetMaterialPropertyInputNode(&Material, MP_Normal));
    if (!Normal)
    {
        return false;
    }
    UMaterialExpressionSaturate* Fade = nullptr;
    for (FLayerBlendInput& Layer : Color.Layers)
    {
        if (Layer.LayerName != TEXT("Meadow") && Layer.LayerName != TEXT("Rock"))
        {
            continue;
        }
        auto* TintMultiply = Cast<UMaterialExpressionMultiply>(Layer.LayerInput.Expression);
        auto* NormalLayer = Normal->Layers.FindByPredicate([&Layer](const FLayerBlendInput& Match)
        {
            return Match.LayerName == Layer.LayerName;
        });
        if (!TintMultiply || !NormalLayer)
        {
            return false;
        }
        if (Cast<UMaterialExpressionLinearInterpolate>(TintMultiply->A.Expression)
            && Cast<UMaterialExpressionLinearInterpolate>(NormalLayer->LayerInput.Expression))
        {
            continue;
        }
        auto* Source = Cast<UMaterialExpressionTextureSampleParameter2D>(TintMultiply->A.Expression);
        auto* NearUV = Source ? Cast<UMaterialExpressionMultiply>(Source->Coordinates.Expression) : nullptr;
        if (!Source || !NearUV || !NearUV->A.Expression || !NormalLayer->LayerInput.Expression)
        {
            return false;
        }
        if (!Fade)
        {
            auto* Depth = MaterialNode<UMaterialExpressionPixelDepth>(Material, -1950, -490);
            auto* Start = MaterialNode<UMaterialExpressionScalarParameter>(Material, -1950, -645);
            Start->ParameterName = TEXT("Hills_FarDetailStartCm");
            Start->DefaultValue = 2000.0f;
            auto* Range = MaterialNode<UMaterialExpressionScalarParameter>(Material, -1950, -755);
            Range->ParameterName = TEXT("Hills_FarDetailInverseRangeCm");
            Range->DefaultValue = 1.0f / 5500.0f;
            auto* Distance = MaterialNode<UMaterialExpressionSubtract>(Material, -1750, -555);
            Distance->A.Connect(0, Depth);
            Distance->B.Connect(0, Start);
            auto* Weight = MaterialNode<UMaterialExpressionMultiply>(Material, -1550, -600);
            Weight->A.Connect(0, Distance);
            Weight->B.Connect(0, Range);
            Fade = MaterialNode<UMaterialExpressionSaturate>(Material, -1370, -600);
            Fade->Input.Connect(0, Weight);
        }
        const int32 Row = Source->MaterialExpressionEditorY + 365;
        auto* FarRepeat = MaterialNode<UMaterialExpressionScalarParameter>(Material, -1400, Row);
        FarRepeat->ParameterName = FName(*(Layer.LayerName.ToString() + TEXT("_FarRepeatsPerCm")));
        FarRepeat->DefaultValue = Layer.LayerName == TEXT("Rock") ? 1.0f / 3300.0f : 1.0f / 4200.0f;
        auto* FarUV = MaterialNode<UMaterialExpressionMultiply>(Material, -1150, Row);
        FarUV->A.Connect(0, NearUV->A.Expression);
        FarUV->B.Connect(0, FarRepeat);
        auto* FarColor = MaterialNode<UMaterialExpressionTextureSampleParameter2D>(Material, -955, Row);
        FarColor->ParameterName = Source->ParameterName;
        FarColor->Texture = Source->Texture;
        FarColor->SamplerType = Source->SamplerType;
        FarColor->SamplerSource = Source->SamplerSource;
        FarColor->Coordinates.Connect(0, FarUV);
        auto* ColorMix = MaterialNode<UMaterialExpressionLinearInterpolate>(Material, -720, Row);
        ColorMix->A.Connect(0, Source);
        ColorMix->B.Connect(0, FarColor);
        ColorMix->Alpha.Connect(0, Fade);
        TintMultiply->A.Connect(0, ColorMix);
        // A far normal cannot resolve blades and small stones. Blending it out
        // removes the repeated sparkle across distant slopes at shallow view angles.
        auto* Neutral = MaterialNode<UMaterialExpressionConstant3Vector>(Material, -900, Row + 160);
        Neutral->Constant = FLinearColor(0.0f, 0.0f, 1.0f);
        auto* NormalMix = MaterialNode<UMaterialExpressionLinearInterpolate>(Material, -640, Row + 160);
        NormalMix->A.Connect(0, NormalLayer->LayerInput.Expression);
        NormalMix->B.Connect(0, Neutral);
        NormalMix->Alpha.Connect(0, Fade);
        NormalLayer->LayerInput.Connect(0, NormalMix);
    }
    return true;
}

void ApplyEstateSurfaceTint()
{
    UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
    const TSharedPtr<FJsonObject> Input = ReadJson(SourceDirectory() / TEXT("estate_paint.json"));
    if (!World || World->GetMapName() != StagingMap || !Input)
    {
        UE_LOG(LogEstateTools, Error, TEXT("Load the staged estate and its paint recipe first."));
        return;
    }
    TActorIterator<ALandscape> Actor(World);
    UMaterial* Material = Actor ? Cast<UMaterial>(Actor->LandscapeMaterial) : nullptr;
    auto* Blend = Material ? GetEstateColorLayers(*Material) : nullptr;
    if (!Blend)
    {
        UE_LOG(LogEstateTools, Error, TEXT("Missing layered estate material."));
        return;
    }
    int32 Updated = 0;
    Material->Modify();
    const TSharedPtr<FJsonObject> Tints = Input->GetObjectField(TEXT("tints"));
    for (FLayerBlendInput& Layer : Blend->Layers)
    {
        const TArray<TSharedPtr<FJsonValue>>* RGB = nullptr;
        if (!Tints->TryGetArrayField(Layer.LayerName.ToString(), RGB))
        {
            continue;
        }
        if (RGB->Num() != 3)
        {
            UE_LOG(LogEstateTools, Error, TEXT("Not an RGB value for %s."), *Layer.LayerName.ToString());
            return;
        }
        auto* Multiply = Cast<UMaterialExpressionMultiply>(Layer.LayerInput.Expression);
        auto* Tint = Multiply ? Cast<UMaterialExpressionVectorParameter>(Multiply->B.Expression) : nullptr;
        const FName Name(*(Layer.LayerName.ToString() + TEXT("_ColorTint")));
        if (!Tint || Tint->ParameterName != Name)
        {
            auto* Texture = Cast<UMaterialExpressionTextureSampleParameter2D>(Layer.LayerInput.Expression);
            if (!Texture)
            {
                UE_LOG(LogEstateTools, Error, TEXT("Unexpected colour input for %s."), *Layer.LayerName.ToString());
                return;
            }
            Tint = MaterialNode<UMaterialExpressionVectorParameter>(*Material, -920, Texture->MaterialExpressionEditorY - 125);
            Tint->ParameterName = Name;
            Multiply = MaterialNode<UMaterialExpressionMultiply>(*Material, -480, Texture->MaterialExpressionEditorY);
            Multiply->A.Connect(0, Texture);
            Multiply->B.Connect(0, Tint);
            Layer.LayerInput.Connect(0, Multiply);
        }
        Tint->Modify();
        Tint->DefaultValue = FLinearColor((*RGB)[0]->AsNumber(), (*RGB)[1]->AsNumber(), (*RGB)[2]->AsNumber(), 1.0);
        ++Updated;
    }
    bool bUseFarDetail = false;
    if (Input->TryGetBoolField(TEXT("far_detail"), bUseFarDetail) && bUseFarDetail
        && !ApplyEstateFarDetail(*Material, *Blend))
    {
        UE_LOG(LogEstateTools, Error, TEXT("Could not add distant hill texture blending."));
        return;
    }
    Material->MarkPackageDirty();
    UMaterialEditingLibrary::RecompileMaterial(Material);
    TArray<UPackage*> Packages{Material->GetOutermost()};
    if (Updated == 0 || !UEditorLoadingAndSavingUtils::SavePackages(Packages, true))
    {
        UE_LOG(LogEstateTools, Error, TEXT("Could not save the ground color trims."));
        return;
    }
    UE_LOG(LogEstateTools, Display, TEXT("ESTATE_COLOR_OK: %d editable color trims."), Updated);
}

void AuditEstateSurface()
{
    UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
    FEstateInput Input;
    if (!World || World->GetMapName() != StagingMap || !Input.Read())
    {
        UE_LOG(LogEstateTools, Error, TEXT("Could not load estate ground inputs."));
        return;
    }
    TActorIterator<ALandscape> Actor(World);
    if (!Actor || !Actor->GetLandscapeInfo())
    {
        UE_LOG(LogEstateTools, Error, TEXT("No Landscape for surface audit."));
        return;
    }
    ULandscapeInfo* Info = Actor->GetLandscapeInfo();
    // Read the final saved weightmaps used by the material, including the result of edit-layer blending.
    FLandscapeEditDataInterface Edit(Info);
    auto Results = MakeShared<FJsonObject>();
    auto Layers = MakeShared<FJsonObject>();
    auto Tints = MakeShared<FJsonObject>();
    TArray<TSharedPtr<FJsonValue>> FarDetailLayers;
    const int32 Area = Vertices * Vertices;
    TArray<int32> Totals;
    Totals.SetNumZeroed(Area);
    for (const auto& Entry : Input.Document->GetArrayField(TEXT("layer_names")))
    {
        const FString Name = Entry->AsString();
        const int32 LayerIndex = Info->GetLayerInfoIndex(FName(Name));
        auto* Layer = LayerIndex != INDEX_NONE ? Info->Layers[LayerIndex].LayerInfoObj.Get() : nullptr;
        TArray<uint8> Target;
        if (!Layer || !FFileHelper::LoadFileToArray(Target, *(SourceDirectory() / (Name + TEXT(".r8")))) || Target.Num() != Area)
        {
            UE_LOG(LogEstateTools, Error, TEXT("Missing current or expected weightmap for %s."), *Name);
            return;
        }
        TArray<uint8> Current;
        Current.SetNumZeroed(Area);
        Edit.GetWeightDataFast(Layer, 0, 0, Vertices - 1, Vertices - 1, Current.GetData(), Vertices);
        int32 Worst = 0;
        int32 Bad = 0;
        int32 Painted = 0;
        for (int32 Index = 0; Index < Area; ++Index)
        {
            const int32 Difference = FMath::Abs(int32(Current[Index]) - int32(Target[Index]));
            Worst = FMath::Max(Worst, Difference);
            Bad += Difference > 2;
            Painted += Current[Index] > 42;
            Totals[Index] += Current[Index];
        }
        auto LayerResult = MakeShared<FJsonObject>();
        LayerResult->SetNumberField(TEXT("max_delta"), Worst);
        LayerResult->SetNumberField(TEXT("mismatched"), Bad);
        LayerResult->SetNumberField(TEXT("painted"), Painted);
        Layers->SetObjectField(Name, LayerResult);
    }
    int32 Empty = 0;
    for (const int32 Weight : Totals)
    {
        Empty += Weight == 0;
    }
    UMaterial* Material = Cast<UMaterial>(Actor->LandscapeMaterial);
    if (auto* Blend = Material ? GetEstateColorLayers(*Material) : nullptr)
    {
        for (const FLayerBlendInput& Layer : Blend->Layers)
        {
            const auto* Multiply = Cast<UMaterialExpressionMultiply>(Layer.LayerInput.Expression);
            const auto* Tint = Multiply ? Cast<UMaterialExpressionVectorParameter>(Multiply->B.Expression) : nullptr;
            if (Tint)
            {
                if (Cast<UMaterialExpressionLinearInterpolate>(Multiply->A.Expression))
                {
                    FarDetailLayers.Add(MakeShared<FJsonValueString>(Layer.LayerName.ToString()));
                }
                const FLinearColor RGB = Tint->DefaultValue;
                Tints->SetArrayField(Layer.LayerName.ToString(), {
                    MakeShared<FJsonValueNumber>(RGB.R), MakeShared<FJsonValueNumber>(RGB.G), MakeShared<FJsonValueNumber>(RGB.B)});
            }
        }
    }
    Results->SetNumberField(TEXT("vertices_per_layer"), Area);
    Results->SetNumberField(TEXT("empty_vertices"), Empty);
    Results->SetObjectField(TEXT("layers"), Layers);
    Results->SetObjectField(TEXT("tints"), Tints);
    Results->SetArrayField(TEXT("far_detail_layers"), FarDetailLayers);
    FString Json;
    FJsonSerializer::Serialize(Results, TJsonWriterFactory<>::Create(&Json));
    if (!FFileHelper::SaveStringToFile(Json, *(FPaths::ProjectDir() / TEXT("AI/test_runs/estate_surface_latest.json"))))
    {
        UE_LOG(LogEstateTools, Error, TEXT("Could not save the surface audit."));
        return;
    }
    UE_LOG(LogEstateTools, Display, TEXT("ESTATE_SURFACE: %d paint vertices per layer, %d empty."), Area, Empty);
}

void CheckEstateGround()
{
    UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
    FEstateInput Input;
    if (!World || World->GetMapName() != StagingMap || !Input.Read())
    {
        UE_LOG(LogEstateTools, Error, TEXT("Load the staged estate and its grade file before checking the ground."));
        return;
    }
    ALandscape* Landscape = nullptr;
    FCollisionQueryParams TerrainOnly(SCENE_QUERY_STAT(EstateGround), false);
    for (TActorIterator<AActor> Actor(World); Actor; ++Actor)
    {
        if (ALandscape* Candidate = Cast<ALandscape>(*Actor))
        {
            if (Landscape)
            {
                UE_LOG(LogEstateTools, Error, TEXT("The estate has more than one Landscape."));
                return;
            }
            Landscape = Candidate;
        }
        else
        {
            TerrainOnly.AddIgnoredActor(*Actor);
        }
    }
    if (!Landscape)
    {
        UE_LOG(LogEstateTools, Error, TEXT("The estate needs one continuous Landscape."));
        return;
    }
    auto Ground = [&](FVector2D XY, FHitResult& Hit)
    {
        return World->LineTraceSingleByChannel(Hit, FVector(XY, 5000), FVector(XY, -2500), ECC_Visibility, TerrainOnly)
            && Hit.GetActor() == Landscape;
    };
    const auto XYAt = [&](int32 X, int32 Y)
    {
        return FVector2D(Input.Origin.X + Input.Spacing * X, Input.Origin.Y + Input.Spacing * Y);
    };
    TArray<TSharedPtr<FJsonValue>> Holes;
    TArray<TSharedPtr<FJsonValue>> HeightErrors;
    TArray<TSharedPtr<FJsonValue>> SeamErrors;
    TArray<TSharedPtr<FJsonValue>> Void;
    TArray<uint8> Openings;
    FFileHelper::LoadFileToArray(Openings, *(SourceDirectory() / TEXT("estate_visibility.r8")));
    const FCollisionQueryParams StructuralCoverage(SCENE_QUERY_STAT(EstateStructure), true);
    int32 OpeningCoverageProbes = 0;
    int32 GroundProbes = 0;
    int32 SeamProbes = 0;
    int32 EyePoints = 0;
    int32 EyeRays = 0;
    double MaximumDeviation = 0.0;
    auto CheckPoint = [&](int32 X, int32 Y, bool Seam)
    {
        const FVector2D XY = XYAt(X, Y);
        const double Expected = Input.GetHeightCm(X, Y);
        FHitResult Hit;
        if (Seam)
        {
            ++SeamProbes;
        }
        else
        {
            ++GroundProbes;
        }
        auto MakePoint = [&]()
        {
            auto Point = MakeShared<FJsonObject>();
            Point->SetNumberField(TEXT("x_cm"), XY.X);
            Point->SetNumberField(TEXT("y_cm"), XY.Y);
            Point->SetNumberField(TEXT("expected_z_cm"), Expected);
            return Point;
        };
        if (!Ground(XY, Hit))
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
        }
        const double Deviation = FMath::Abs(Hit.ImpactPoint.Z - Expected);
        MaximumDeviation = FMath::Max(MaximumDeviation, Deviation);
        if (Deviation > 1.0)
        {
            auto Error = MakePoint();
            Error->SetNumberField(TEXT("measured_z_cm"), Hit.ImpactPoint.Z);
            (Seam ? SeamErrors : HeightErrors).Add(MakeShared<FJsonValueObject>(Error));
        }
    };
    // The 1 m grid uses cell-centred vertices. Check the component joins separately.
    for (int32 Y = 1; Y < Vertices - 1; Y += 2)
    {
        for (int32 X = 1; X < Vertices - 1; X += 2)
        {
            CheckPoint(X, Y, false);
        }
    }
    const int32 ComponentQuads = SectionsPerSide * SectionQuads;
    for (int32 Join = ComponentQuads; Join < Vertices - 1; Join += ComponentQuads)
    {
        for (int32 Cross = 1; Cross < Vertices - 1; Cross += 2)
        {
            CheckPoint(Join, Cross, true);
            CheckPoint(Cross, Join, true);
        }
    }
    const auto& Paths = Input.Document->GetObjectField(TEXT("outdoor_audit_paths_m"));
    for (const auto& Path : Paths->Values)
    {
        TArray<FVector2D> Points;
        for (const auto& Value : Path.Value->AsArray())
        {
            const auto& XY = Value->AsArray();
            Points.Emplace(XY[0]->AsNumber() * 100, XY[1]->AsNumber() * 100);
        }
        if (Points.Num() < 2)
        {
            continue;
        }
        auto CheckView = [&](FVector2D XY)
        {
            ++EyePoints;
            FHitResult Hit;
            if (!Ground(XY, Hit))
            {
                auto Error = MakeShared<FJsonObject>();
                Error->SetStringField(TEXT("path"), Path.Key);
                Error->SetNumberField(TEXT("x_cm"), XY.X);
                Error->SetNumberField(TEXT("y_cm"), XY.Y);
                Error->SetStringField(TEXT("reason"), TEXT("No ground at a path eye point"));
                Void.Add(MakeShared<FJsonValueObject>(Error));
                return;
            }
            const FVector Eye = Hit.ImpactPoint + FVector(0, 0, 170);
            for (int32 Yaw = 0; Yaw < 360; Yaw += 5)
            {
                const double Elevations[] = {-0.5, -2, -5, -12, -25, -45, -80};
                for (const double Pitch : Elevations)
                {
                    ++EyeRays;
                    const FVector End = Eye + FRotator(Pitch, Yaw, 0).Vector() * 85000;
                    if (!World->LineTraceTestByChannel(Eye, End, ECC_Visibility, StructuralCoverage))
                    {
                        auto Error = MakeShared<FJsonObject>();
                        Error->SetStringField(TEXT("path"), Path.Key);
                        Error->SetNumberField(TEXT("x_cm"), XY.X);
                        Error->SetNumberField(TEXT("y_cm"), XY.Y);
                        Error->SetNumberField(TEXT("yaw_degrees"), Yaw);
                        Error->SetNumberField(TEXT("pitch_degrees"), Pitch);
                        Void.Add(MakeShared<FJsonValueObject>(Error));
                    }
                }
            }
        };
        CheckView(Points[0]);
        double Remaining = 500;
        for (int32 Index = 1; Index < Points.Num(); ++Index)
        {
            const FVector2D A = Points[Index - 1];
            const FVector2D B = Points[Index];
            const double Length = FVector2D::Distance(A, B);
            while (Remaining <= Length && Length > 0.0)
            {
                CheckView(FMath::Lerp(A, B, Remaining / Length));
                Remaining += 500;
            }
            Remaining -= Length;
        }
        if (!FMath::IsNearlyEqual(Remaining, 500.0))
        {
            CheckView(Points.Last());
        }
    }
    const auto Summary = MakeShared<FJsonObject>();
    Summary->SetNumberField(TEXT("ground_probes"), GroundProbes);
    Summary->SetNumberField(TEXT("component_join_probes"), SeamProbes);
    Summary->SetNumberField(TEXT("structural_opening_probes"), OpeningCoverageProbes);
    Summary->SetNumberField(TEXT("eye_points"), EyePoints);
    Summary->SetNumberField(TEXT("eye_rays"), EyeRays);
    Summary->SetNumberField(TEXT("max_height_deviation_cm"), MaximumDeviation);
    Summary->SetArrayField(TEXT("ground_holes"), Holes);
    Summary->SetArrayField(TEXT("height_errors"), HeightErrors);
    Summary->SetArrayField(TEXT("component_join_errors"), SeamErrors);
    Summary->SetArrayField(TEXT("below_horizon_void"), Void);
    FString Json;
    FJsonSerializer::Serialize(Summary, TJsonWriterFactory<>::Create(&Json));
    const FString Output = FPaths::ProjectDir() / TEXT("AI/test_runs/estate_ground_latest.json");
    if (!FFileHelper::SaveStringToFile(Json, *Output))
    {
        UE_LOG(LogEstateTools, Error, TEXT("Could not write the ground report."));
        return;
    }
    UE_LOG(LogEstateTools, Display, TEXT("ESTATE_CHECK: %d ground, %d joins, %d eye rays, %d issues."),
        GroundProbes, SeamProbes, EyeRays, Holes.Num() + HeightErrors.Num() + SeamErrors.Num() + Void.Num());
}
}

class FFaultlineEstateToolsModule final : public IModuleInterface
{
public:
    void StartupModule() override
    {
        ImportCommand = IConsoleManager::Get().RegisterConsoleCommand(
            TEXT("Faultline.EstateImport"), TEXT("Import the planned estate Landscape into its staging level."),
            FConsoleCommandDelegate::CreateStatic(&ImportEstateLandscape), ECVF_Default);
        CheckCommand = IConsoleManager::Get().RegisterConsoleCommand(
            TEXT("Faultline.EstateGroundCheck"), TEXT("Check the estate ground grid and below-horizon sight lines."),
            FConsoleCommandDelegate::CreateStatic(&CheckEstateGround), ECVF_Default);
        PaintCommand = IConsoleManager::Get().RegisterConsoleCommand(
            TEXT("Faultline.EstatePaint"), TEXT("Commit the editable estate paint with the Windows renderer active."),
            FConsoleCommandDelegate::CreateStatic(&SyncEstatePaint, false), ECVF_Default);
        SurfaceTintCommand = IConsoleManager::Get().RegisterConsoleCommand(
            TEXT("Faultline.EstateSurfaceTint"), TEXT("Fit approved ground texture color trims."),
            FConsoleCommandDelegate::CreateStatic(&ApplyEstateSurfaceTint), ECVF_Default);
        SurfaceAuditCommand = IConsoleManager::Get().RegisterConsoleCommand(
            TEXT("Faultline.EstateSurfaceAudit"), TEXT("Compare saved Landscape paint with the planned layer weights."),
            FConsoleCommandDelegate::CreateStatic(&AuditEstateSurface), ECVF_Default);
        RegradeCommand = IConsoleManager::Get().RegisterConsoleCommand(
            TEXT("Faultline.EstateRegrade"), TEXT("Apply the grade and paint to the existing estate Landscape."),
            FConsoleCommandDelegate::CreateStatic(&SyncEstatePaint, true), ECVF_Default);
    }

    void ShutdownModule() override
    {
        if (ImportCommand)
        {
            IConsoleManager::Get().UnregisterConsoleObject(ImportCommand);
        }
        if (CheckCommand)
        {
            IConsoleManager::Get().UnregisterConsoleObject(CheckCommand);
        }
        if (PaintCommand)
        {
            IConsoleManager::Get().UnregisterConsoleObject(PaintCommand);
        }
        if (SurfaceTintCommand)
        {
            IConsoleManager::Get().UnregisterConsoleObject(SurfaceTintCommand);
        }
        if (SurfaceAuditCommand)
        {
            IConsoleManager::Get().UnregisterConsoleObject(SurfaceAuditCommand);
        }
        if (RegradeCommand)
        {
            IConsoleManager::Get().UnregisterConsoleObject(RegradeCommand);
        }
    }

private:
    IConsoleCommand* ImportCommand = nullptr;
    IConsoleCommand* CheckCommand = nullptr;
    IConsoleCommand* PaintCommand = nullptr;
    IConsoleCommand* RegradeCommand = nullptr;
    IConsoleCommand* SurfaceTintCommand = nullptr;
    IConsoleCommand* SurfaceAuditCommand = nullptr;
};

IMPLEMENT_MODULE(FFaultlineEstateToolsModule, FaultlineEstateTools)
