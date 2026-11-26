#include "MissionDirector.h"

#include "Engine/Canvas.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/UnrealType.h"
#include "MissionSmokeTest.h"
#include "NavigationSystem.h"
#include "NavigationData.h"
#include "NavMesh/NavMeshBoundsVolume.h"

namespace
{
constexpr float RadioSeconds = 2.f;
constexpr float ObjectiveRadius = 300.f;

const FNumericProperty* HealthProperty(const AActor& Actor)
{
    return FindFProperty<FNumericProperty>(Actor.GetClass(), TEXT("Current HP"));
}

}

bool AMissionDirector::IsCombatantAlive(const AActor* Actor)
{
    if (!IsValid(Actor) || Actor->IsActorBeingDestroyed())
    {
        return false;
    }
    const FNumericProperty* Health = HealthProperty(*Actor);
    if (!Health)
    {
        return true;
    }
    const void* Value = Health->ContainerPtrToValuePtr<void>(Actor);
    return Health->IsFloatingPoint()
        ? Health->GetFloatingPointPropertyValue(Value) > 0.0
        : Health->GetSignedIntPropertyValue(Value) > 0;
}

AMissionDirector::AMissionDirector()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickInterval = 0.f;
}

void AMissionDirector::BeginPlay()
{
    Super::BeginPlay();
    bConfigured = !Enemies.IsEmpty() && IsValid(RadioPoint) && IsValid(ExtractionPoint);
    Remaining = Enemies.Num();
    if (!bConfigured)
    {
        UE_LOG(LogTemp, Error, TEXT("Faultline mission requires enemies, a radio point and extraction point."));
    }
}

void AMissionDirector::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    APlayerController* Player = GetWorld()->GetFirstPlayerController();
    if (!Player || !Player->IsLocalController())
    {
        return;
    }
    if (!Cast<AFaultlineMissionHUD>(Player->GetHUD()))
    {
        Player->ClientSetHUD(AFaultlineMissionHUD::StaticClass());
    }
    if (!bConfigured)
    {
        return;
    }

#if WITH_EDITOR
    RunMissionSmokeTest(*this, *Player);
#endif
    Squad.Tick(*this, *Player, DeltaSeconds);
    APawn* Pawn = Player->GetPawn();
    if (PreviousPawn.Get() != Pawn || !IsCombatantAlive(Pawn))
    {
        HoldTime = 0.f;
        PreviousPawn = Pawn;
    }

    if (Stage == 0)
    {
        Remaining = 0;
        for (const AActor* Enemy : Enemies)
        {
            Remaining += IsCombatantAlive(Enemy) ? 1 : 0;
        }
        if (Remaining == 0)
        {
            Stage = 1;
            UE_LOG(LogTemp, Display, TEXT("Faultline mission: hostiles cleared."));
        }
        return;
    }
    if (Stage == 3)
    {
        if (Player->WasInputKeyJustPressed(EKeys::R))
        {
            UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this, true)));
        }
        return;
    }
    if (!IsCombatantAlive(Pawn))
    {
        return;
    }
    if (Stage == 1)
    {
        const bool bInRange = FVector::DistSquared(Pawn->GetActorLocation(), RadioPoint->GetActorLocation())
            <= FMath::Square(ObjectiveRadius);
        HoldTime = bInRange && Player->IsInputKeyDown(EKeys::E) ? HoldTime + DeltaSeconds : 0.f;
        if (HoldTime >= RadioSeconds)
        {
            Stage = 2;
            UE_LOG(LogTemp, Display, TEXT("Faultline mission: radio transmitted."));
        }
        return;
    }
    if (FVector::DistSquared(Pawn->GetActorLocation(), ExtractionPoint->GetActorLocation())
        <= FMath::Square(ObjectiveRadius))
    {
        Stage = 3;
        UE_LOG(LogTemp, Display, TEXT("Faultline mission: extraction complete."));
    }
}

void AMissionDirector::DrawMission(AHUD& HUD) const
{
    FString Line = TEXT("Mission setup incomplete");
    const AActor* Marker = nullptr;
    if (bConfigured)
    {
        switch (Stage)
        {
        case 0: Line = FString::Printf(TEXT("Secure the street  |  %d remaining"), Remaining); break;
        case 1:
            Line = HoldTime > 0.f
                ? FString::Printf(TEXT("Transmitting  |  %d%%"), FMath::FloorToInt(100.f * HoldTime / RadioSeconds))
                : TEXT("Reach the radio  |  Hold E nearby");
            Marker = RadioPoint;
            break;
        case 2: Line = TEXT("Reach extraction"); Marker = ExtractionPoint; break;
        case 3: Line = TEXT("MISSION COMPLETE  |  Press R to replay"); break;
        }
    }
    const APlayerController* Player = HUD.GetOwningPlayerController();
    if (Marker && Player && Player->GetPawn())
    {
        const int32 Meters = FMath::RoundToInt(FVector::Dist(Player->GetPawn()->GetActorLocation(),
            Marker->GetActorLocation()) / 100.0);
        Line += FString::Printf(TEXT("  |  %d m"), Meters);
        FVector2D Screen;
        if (Player->ProjectWorldLocationToScreen(Marker->GetActorLocation() + FVector(0, 0, 180), Screen))
        {
            HUD.DrawText(Stage == 1 ? TEXT("RADIO") : TEXT("EXTRACTION"), FLinearColor(0.35f, 0.95f, 1.f), Screen.X, Screen.Y);
        }
    }
    HUD.DrawRect(FLinearColor(0.02f, 0.03f, 0.04f, 0.85f), 22, 68, 445, 77);
    HUD.DrawText(TEXT("FAULTLINE  /  RAIN AFTERMATH"), FLinearColor(0.35f, 0.95f, 1.f), 34, 75);
    HUD.DrawText(Line, FLinearColor::White, 34, 97);
    HUD.DrawText(FString::Printf(TEXT("Squad %d/2  |  %s  |  H Hold  /  G Regroup"),
        Squad.AliveCount(*this), Squad.IsHolding() ? TEXT("Holding") : TEXT("Following")),
        FLinearColor(0.65f, 0.88f, 1.f), 34, 119);
}

void AFaultlineMissionHUD::DrawHUD()
{
    Super::DrawHUD();
    for (TActorIterator<AMissionDirector> It(GetWorld()); It; ++It)
    {
        It->DrawMission(*this);
        break;
    }
}




void AMissionDirector::RebuildMissionNavigation()
{
#if WITH_EDITOR
    if (GetWorld()->IsGameWorld()) { return; }
    if (auto* Nav = UNavigationSystemV1::GetCurrent(GetWorld()))
    {
        for (TActorIterator<ANavMeshBoundsVolume> It(GetWorld()); It; ++It)
        {
            Nav->OnNavigationBoundsUpdated(*It);
        }
        Nav->Build();
        if (auto* Data = Nav->GetDefaultNavDataInstance(FNavigationSystem::DontCreate))
        {
            Data->EnsureBuildCompletion();
            Data->MarkPackageDirty();
            UE_LOG(LogTemp, Display, TEXT("[Squad] Built navigation data %s"), *Data->GetName());
        }
    }
#endif
}
