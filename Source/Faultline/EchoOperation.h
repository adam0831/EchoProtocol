#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/DataAsset.h"
#include "EchoOperation.generated.h"

class AEchoLadder;
class AEchoTeammate;
class AEchoTraversalCharacter;
class ULightComponent;
class UPointLightComponent;

USTRUCT(BlueprintType)
struct FEchoCircuit
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, Category="Circuit") FName Panel;
    UPROPERTY(EditAnywhere, Category="Circuit") FName LightTag;
};

UCLASS(BlueprintType)
class FAULTLINE_API UEchoOperationData : public UDataAsset
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, Category="Operation") TArray<FName> Features;
    UPROPERTY(EditAnywhere, Category="Operation") TArray<FEchoCircuit> Circuits;
    UPROPERTY(EditAnywhere, Category="Operation") float InteractionReach = 200.0f;
    UPROPERTY(EditAnywhere, Category="Operation") float ExitRadius = 200.0f;
    UPROPERTY(EditAnywhere, Category="Kit") float MaximumHealth = 100.0f;
    UPROPERTY(EditAnywhere, Category="Kit") float LightDamageScale = .85f;
    UPROPERTY(EditAnywhere, Category="Kit") float LightMovement = 1.10f;
    UPROPERTY(EditAnywhere, Category="Kit") float HeavyDamageScale = .60f;
    UPROPERTY(EditAnywhere, Category="Kit") float HeavyMovement = .80f;
    UPROPERTY(EditAnywhere, Category="Kit") float DownMovement = .28f;
    UPROPERTY(EditAnywhere, Category="Kit") float DownViewDrop = 49.0f;
    UPROPERTY(EditAnywhere, Category="Kit") float BleedSeconds = 16.0f;
    UPROPERTY(EditAnywhere, Category="Camera") float HitKick = 1.6f;
    UPROPERTY(EditAnywhere, Category="Camera") float HitDuration = .36f;
    UPROPERTY(EditAnywhere, Category="Camera") float NightLight = 1150.0f;
    UPROPERTY(EditAnywhere, Category="Camera") float NightRange = 860.0f;
    UPROPERTY(EditAnywhere, Category="Camera") float NightExposure = 1.1f;
    UPROPERTY(EditAnywhere, Category="Flash", meta=(ClampMin="0.01", ClampMax="0.2")) float FlashSeconds = .075f;
    UPROPERTY(EditAnywhere, Category="Flash", meta=(ClampMin="0.0")) float FlashIntensity = 1800.0f;
    UPROPERTY(EditAnywhere, Category="Flash", meta=(ClampMin="0.0")) float FlashRange = 230.0f;
    UPROPERTY(EditAnywhere, Category="Flash") FColor FlashColor = FColor(255, 202, 147);
    UPROPERTY(EditAnywhere, Category="Director") float SampleSeconds = 5.0f;
    UPROPERTY(EditAnywhere, Category="Director") FName DirectorPowerPanel = TEXT("P0");
    UPROPERTY(EditAnywhere, Category="Director", meta=(ClampMin="1")) int32 DirectorPowerShotThreshold = 3;
    UPROPERTY(EditAnywhere, Category="Director", meta=(ClampMin="1")) int32 DirectorObjectiveHitThreshold = 2;
    UPROPERTY(EditAnywhere, Category="Director") TArray<FName> DirectorObjectiveChoices = {TEXT("O2"), TEXT("O3"), TEXT("O1")};
    UPROPERTY(EditAnywhere, Category="Director") float FootstepPeriod = .36f;
    UPROPERTY(EditAnywhere, Category="Director") float FootstepVolume = .72f;
    UPROPERTY(EditAnywhere, Category="Director") float UseVolume = .24f;
};

UCLASS(ClassGroup=(Echo))
class FAULTLINE_API UEchoOperationComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UEchoOperationComponent();

    enum class EPhase : uint8 { Free, Recover, Extract, Complete, Failed };
    UFUNCTION(BlueprintPure, Category="Echo") bool HasFeature(FName Name) const;
    UFUNCTION(BlueprintPure, Category="Echo") int32 GetPhaseCode() const { return static_cast<int32>(Phase); }
    UFUNCTION(BlueprintPure, Category="Echo") FName GetEntry() const { return Entry; }
    UFUNCTION(BlueprintPure, Category="Echo") FName GetExit() const { return Exit; }
    UFUNCTION(BlueprintPure, Category="Echo") FName GetObjectiveCode() const { return ObjectiveCode; }
    UFUNCTION(BlueprintPure, Category="Echo") AActor* GetObjective() const { return Objective.Get(); }
    UFUNCTION(BlueprintPure, Category="Echo") FVector GetExitLocation() const;
    UFUNCTION(BlueprintPure, Category="Echo") float GetHealth() const { return Health; }
    UFUNCTION(BlueprintPure, Category="Echo") int32 GetArmor() const { return Armor; }
    UFUNCTION(BlueprintPure, Category="Echo") bool IsDown() const { return bDown; }
    UFUNCTION(BlueprintPure, Category="Echo") bool IsNightOn() const { return bNight; }
    UFUNCTION(BlueprintPure, Category="Echo") bool IsShaftReached() const { return bShaftReached; }
    UFUNCTION(BlueprintPure, Category="Echo") bool IsCircuitOff(FName Code) const { return DisabledLights.Contains(Code); }
    UFUNCTION(BlueprintPure, Category="Echo") float GetHitOffset() const;
    UFUNCTION(BlueprintPure, Category="Echo") float GetMeanSpeed() const { return MeanSpeed; }
    UFUNCTION(BlueprintPure, Category="Echo") float GetLastNoise() const { return LastNoise; }
    UFUNCTION(BlueprintPure, Category="Echo") int32 GetToolUses() const { return ToolUses; }
    UFUNCTION(BlueprintPure, Category="Echo") int32 GetLastToolUses() const { return LastToolUses; }
    UFUNCTION(BlueprintPure, Category="Echo") int32 GetSamples() const { return Samples; }
    UFUNCTION(BlueprintPure, Category="Echo") float GetElapsed() const { return Elapsed; }
    float GetMovementScale() const;
    bool IsActive() const { return Phase == EPhase::Recover || Phase == EPhase::Extract; }
    bool IsDead() const { return Phase == EPhase::Failed; }
    bool HasResult() const { return Phase == EPhase::Failed || (Phase == EPhase::Complete && HasFeature(TEXT("result"))); }
    UFUNCTION(BlueprintPure, Category="Squad") int32 GetSquadCount() const;
    UFUNCTION(BlueprintPure, Category="Squad") bool IsSquadFollowing() const { return bSquadFollowing; }
    void ToggleSquadFollow();
    void OrderOneToWait(bool bWatchDirection = false);
    UFUNCTION(BlueprintPure, Category="Squad") AActor* GetWaitingTeammate() const;
    UFUNCTION(BlueprintPure, Category="Squad") FVector GetWaitLocation() const { return WaitLocation; }
    bool Start(FName InitialEntry, int32 InitialArmor, int32 InitialSquad = 0);
    void Reset();
    void Use();
    void ToggleNight();
    void CycleExit();
    void RecordShaft(const AEchoLadder* Ladder);
    float ReceiveHit(float Amount);
    void RecordAcceptedShot(float QueryDistance);
    UFUNCTION(BlueprintPure, Category="Director") int32 GetShotsRecorded() const { return ShotsRecorded; }
    UFUNCTION(BlueprintPure, Category="Director") int32 GetHitsRecorded() const { return HitsRecorded; }
    UFUNCTION(BlueprintPure, Category="Director") int32 GetLastShotCount() const { return LastShotCount; }
    UFUNCTION(BlueprintPure, Category="Director") float GetLastAccuracy() const { return LastAccuracy; }
    UFUNCTION(BlueprintPure, Category="Director") bool HasDirectorCutPower() const { return bDirectorCutPower; }
    UFUNCTION(BlueprintPure, Category="Director") bool HasDirectorMovedObjective() const { return bDirectorMovedObjective; }
    const UEchoOperationData* GetData() const { return Data; }

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Function) override;

private:
    AEchoTraversalCharacter* GetOperator() const;
    AActor* FindTagged(FName Tag) const;
    AActor* FindHook(FName Code) const;
    bool CanUse(const AActor* Target) const;
    bool ToggleCircuit(const FEchoCircuit& Circuit);
    void SetNight(bool bNewNight);
    void Finish(bool bSuccess);
    void UpdateDirector(float Delta);
    void UpdateDirectorPower();
    void UpdateDirectorObjective();
    void SetObjective(FName Code, AActor* Item);
    bool SpawnSquad(int32 Count, AEchoTraversalCharacter& Operator);
    void ClearSquad();
    bool bSquadFollowing = true;
    TWeakObjectPtr<AEchoTeammate> WaitingMate;
    FVector WaitLocation = FVector::ZeroVector;
    TArray<TWeakObjectPtr<AEchoTeammate>> Squad;
    void AddNoise(float Strength, FName Kind);
    void StartFlash(AEchoTraversalCharacter& Operator, const FVector& Eye, const FRotator& Aim);
    void StopFlash();
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> ShotLight;
    float FlashRemaining = 0.0f;

    UPROPERTY(Transient) TObjectPtr<UEchoOperationData> Data;
    TWeakObjectPtr<AActor> Objective;
    TWeakObjectPtr<AActor> ObjectiveContainer;
    TMap<FName, TArray<TWeakObjectPtr<ULightComponent>>> DisabledLights;
    EPhase Phase = EPhase::Free;
    FName Entry;
    FName Exit;
    FName ObjectiveCode;
    int32 Armor = 0;
    float Health = 100.0f;
    float Elapsed = 0.0f;
    float BleedRemaining = 0.0f;
    float HitRemaining = 0.0f;
    double SpeedIntegral = 0.0;
    float Window = 0.0f;
    float FootstepRemaining = 0.0f;
    float PeakNoise = 0.0f;
    float LastNoise = 0.0f;
    float MeanSpeed = 0.0f;
    int32 ToolUses = 0;
    int32 WindowTools = 0;
    int32 LastToolUses = 0;
    int32 Samples = 0;
    int32 ShotsRecorded = 0;
    int32 HitsRecorded = 0;
    int32 WindowShots = 0;
    int32 WindowHits = 0;
    int32 LastShotCount = 0;
    float LastAccuracy = 0.0f;
    bool bDown = false;
    bool bDirectorCutPower = false;
    bool bDirectorMovedObjective = false;
    bool bNight = false;
    bool bShaftReached = false;
    bool bItemHidden = false;
};
