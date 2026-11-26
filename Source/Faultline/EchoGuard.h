#pragma once

#include "CoreMinimal.h"
#include "AIController.h"
#include "Engine/DataAsset.h"
#include "GameFramework/Character.h"
#include "Perception/AIPerceptionTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "EchoGuard.generated.h"

class UAIPerceptionComponent;
class UAnimationAsset;
class UPointLightComponent;
class USkeletalMesh;

USTRUCT(BlueprintType)
struct FEchoGuardRoute
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, Category="Route") FName Name;
    UPROPERTY(EditAnywhere, Category="Route") TArray<FVector> Points;
    UPROPERTY(EditAnywhere, Category="Route") float InitialHeading = 0.0f;
    UPROPERTY(EditAnywhere, Category="Route") bool bPost = false;
};

UCLASS(BlueprintType)
class FAULTLINE_API UEchoGuardSettings : public UDataAsset
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, Category="Guard") TArray<FName> Features;
    UPROPERTY(EditAnywhere, Category="Route") TArray<FEchoGuardRoute> Routes;
    UPROPERTY(EditAnywhere, Category="Character") TSoftObjectPtr<USkeletalMesh> Body;
    UPROPERTY(EditAnywhere, Category="Character") TSoftObjectPtr<UAnimationAsset> Walk;
    UPROPERTY(EditAnywhere, Category="Character") TSoftObjectPtr<UAnimationAsset> Idle;
    UPROPERTY(EditAnywhere, Category="Character") FVector BodyOffset = FVector(0.0, 0.0, -86.0);
    UPROPERTY(EditAnywhere, Category="Character") float BodyHeading = -90.0f;
    UPROPERTY(EditAnywhere, Category="Character") float WalkClipSpeed = 116.5f;
    UPROPERTY(EditAnywhere, Category="Response") float NoticeSeconds = .9f;
    UPROPERTY(EditAnywhere, Category="Response") float ResponseInterval = 2.2f;
    UPROPERTY(EditAnywhere, Category="Response") float GuardGameDamage = 12.0f;
    UPROPERTY(EditAnywhere, Category="Response", meta=(ClampMin="1")) int32 HitsToDefeat = 3;
    UPROPERTY(EditAnywhere, Category="Response") TSoftObjectPtr<UAnimationAsset> AlertAnimation =
        TSoftObjectPtr<UAnimationAsset>(FSoftObjectPath(TEXT("/Game/Assets/Sketchfab/EstateGuard/Response/AN_EstateGuard_AlertPose.AN_EstateGuard_AlertPose")));
    UPROPERTY(EditAnywhere, Category="Response") TSoftObjectPtr<USkeletalMesh> HeldModel =
        TSoftObjectPtr<USkeletalMesh>(FSoftObjectPath(TEXT("/Game/Assets/Sketchfab/EstateGuard/Response/SK_EstateGuardHeldProp.SK_EstateGuardHeldProp")));
    UPROPERTY(EditAnywhere, Category="Route") float WalkSpeed = 150.0f;
    UPROPERTY(EditAnywhere, Category="Route") float AcceptanceRadius = 25.0f;
    UPROPERTY(EditAnywhere, Category="Route") float WaypointPause = .20f;
    UPROPERTY(EditAnywhere, Category="Awareness") float SightCm = 1000.0f;
    UPROPERTY(EditAnywhere, Category="Awareness") float SightAngle = 54.0f;
    UPROPERTY(EditAnywhere, Category="Awareness") float HearingCm = 1550.0f;
    UPROPERTY(EditAnywhere, Category="Awareness") float HearThreshold = .18f;
    UPROPERTY(EditAnywhere, Category="Awareness") float InvestigateSeconds = 4.0f;
    UPROPERTY(EditAnywhere, Category="Awareness") float SearchSeconds = 7.0f;
    UPROPERTY(EditAnywhere, Category="Awareness") TArray<FVector> SearchOffsets;
    UPROPERTY(EditAnywhere, Category="Hearing") TArray<FName> WoodFloorTags;
    UPROPERTY(EditAnywhere, Category="Hearing") float WoodStepFactor = 1.22f;
    bool Has(FName Feature) const { return Features.Contains(Feature); }
};

UCLASS()
class FAULTLINE_API AEchoEstateGuard : public ACharacter
{
    GENERATED_BODY()

public:
    AEchoEstateGuard();
    void Configure(UEchoGuardSettings* Settings, const FEchoGuardRoute& WatchRoute, APawn* WatchPlayer);
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    const UEchoGuardSettings* GetSettings() const { return Data; }
    const FEchoGuardRoute& GetRoute() const { return Route; }
    APawn* GetPlayerWatched() const { return PlayerWatched.Get(); }
    UFUNCTION(BlueprintPure, Category="Guard") FName GetGuardRoute() const { return Route.Name; }
    UFUNCTION(BlueprintPure, Category="Guard") int32 GetGuardMode() const;
    UFUNCTION(BlueprintPure, Category="Guard") int32 GetPatrolStops() const;
    UFUNCTION(BlueprintPure, Category="Guard") int32 GetSearchStops() const;
    UFUNCTION(BlueprintPure, Category="Guard") int32 GetHeardSteps() const;
    UFUNCTION(BlueprintPure, Category="Guard") bool HasSeenPlayer() const;
    UFUNCTION(BlueprintPure, Category="Guard") bool SeesPlayer() const;
    UFUNCTION(BlueprintPure, Category="Guard") FVector GetLastSignal() const;
    UFUNCTION(BlueprintPure, Category="Guard") FName GetLastHeardStep() const;
    UFUNCTION(BlueprintPure, Category="Guard") bool HasRaisedProp() const { return bResponsePose; }
    UFUNCTION(BlueprintPure, Category="Guard") int32 GetResponseCount() const { return ResponseCount; }
    bool IsResponseReady() const;
    void SetResponsePose(bool bRaised);
    void PulseResponse();
    UFUNCTION(BlueprintPure, Category="Guard") bool IsDefeated() const { return bDefeated; }
    UFUNCTION(BlueprintPure, Category="Guard") int32 GetAcceptedHits() const { return AcceptedHits; }
    UFUNCTION(BlueprintPure, Category="Guard") double GetFallenContactGap() const { return FallenContactGap; }
    void ReceiveOperatorHit();
    int32 ResponseCount = 0;

private:
    UPROPERTY(Transient) TObjectPtr<UEchoGuardSettings> Data;
    UPROPERTY(Transient) TObjectPtr<UAnimationAsset> WalkCycle;
    UPROPERTY(Transient) TObjectPtr<UAnimationAsset> IdleCycle;
    TWeakObjectPtr<APawn> PlayerWatched;
    FEchoGuardRoute Route;
    UPROPERTY(Transient) TObjectPtr<UAnimationAsset> AlertCycle;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USkeletalMeshComponent> HeldView;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> ResponseLight;
    float PulseRemaining = 0.0f;
    bool bResponsePose = false;
    int32 AcceptedHits = 0;
    bool bDefeated = false;
    float FallProgress = 0.0f;
    double FloorZ = 0.0;
    double FallenContactGap = -1.0;
    double FallPitch = 88.0;
    FVector StandingMeshLocation;
    FQuat StandingMeshRotation;
    bool bWasWalking = false;
};

UCLASS()
class FAULTLINE_API AEchoGuardController : public AAIController
{
    GENERATED_BODY()

public:
    AEchoGuardController();
    enum class EMode : uint8 { Post, Patrol, Alert, Investigate, Search };
    virtual void OnPossess(APawn* InPawn) override;
    virtual void Tick(float DeltaSeconds) override;
    EMode ReadMode() const { return Mode; }
    int32 PatrolStops = 0;
    int32 SearchStops = 0;
    int32 HeardSteps = 0;
    bool bSawPlayer = false;
    bool bSeesPlayer = false;
    FVector LastSignal = FVector::ZeroVector;
    FName LastHeardStep;

private:
    UFUNCTION() void SenseChanged(AActor* Actor, FAIStimulus Stimulus);
    void ManageRoute(float Now);
    void ReturnToPost(float Now);
    void ManageResponse(float Now);
    void UpdateFight(float Now, float DeltaSeconds);
    float NextResponse = 0.0f;
    void ResumeRoutine();
    void BeginResponse(EMode Response, const FVector& Around, float Duration);
    bool MoveToPoint(const FVector& Goal);
    bool Arrived() const;

    UPROPERTY(VisibleAnywhere) TObjectPtr<UAIPerceptionComponent> Senses;
    TWeakObjectPtr<AEchoEstateGuard> Guard;
    EMode Mode = EMode::Post;
    int32 RouteIndex = 0;
    int32 ResponseIndex = 0;
    float NextAction = 0.0f;
    float ResponseEnd = 0.0f;
    FVector ActiveTarget = FVector::ZeroVector;
    TArray<FVector> ResponsePoints;
    bool bHasTarget = false;
};

UCLASS()
class FAULTLINE_API UEchoEstateWatch : public UWorldSubsystem
{
    GENERATED_BODY()

public:
    void BeginWatch(APawn* Player);
    void EndWatch(const APawn* Player);
    FName StepName(const APawn* Player, float& Volume);
    virtual void Deinitialize() override;

private:
    UEchoGuardSettings* Resolve();
    void ClearGuards();

    UPROPERTY(Transient) TObjectPtr<UEchoGuardSettings> Settings;
    TWeakObjectPtr<APawn> Operator;
    TArray<TWeakObjectPtr<AEchoEstateGuard>> Guards;
};
