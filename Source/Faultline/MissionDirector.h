#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/HUD.h"
#include "FaultlineSquad.h"
#include "MissionDirector.generated.h"

UCLASS()
class FAULTLINE_API AMissionDirector : public AActor
{
    GENERATED_BODY()

public:
    AMissionDirector();
    void Tick(float DeltaSeconds) override;
    void DrawMission(AHUD& HUD) const;

    UFUNCTION(BlueprintCallable, CallInEditor, Category = "Squad")
    void RebuildMissionNavigation();

    UPROPERTY(EditInstanceOnly, Category = "Mission")
    TArray<TObjectPtr<AActor>> Enemies;

    static bool IsCombatantAlive(const AActor* Actor);
    FFaultlineSquad Squad;

    UPROPERTY(EditInstanceOnly, Category = "Squad")
    TArray<TObjectPtr<AActor>> Allies;

    UPROPERTY(EditInstanceOnly, Category = "Squad")
    TArray<TObjectPtr<AActor>> Covers;


    UPROPERTY(EditInstanceOnly, Category = "Mission")
    TObjectPtr<AActor> RadioPoint;

    UPROPERTY(EditInstanceOnly, Category = "Mission")
    TObjectPtr<AActor> ExtractionPoint;

    UFUNCTION(BlueprintPure, Category = "Mission")
    int32 GetMissionStage() const { return Stage; }

private:
    int32 Stage = 0;
    int32 Remaining = 0;
    float HoldTime = 0.f;
    bool bConfigured = false;
    TWeakObjectPtr<APawn> PreviousPawn;
    void BeginPlay() override;
};

UCLASS()
class AFaultlineMissionHUD : public AHUD
{
    GENERATED_BODY()
public:
    void DrawHUD() override;
};


