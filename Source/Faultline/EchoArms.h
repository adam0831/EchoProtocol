#pragma once

#include "CoreMinimal.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/DataTable.h"
#include "EchoArms.generated.h"

class UAnimSequence;

USTRUCT(BlueprintType)
struct FEchoWeaponRow : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, Category="Equipment") FText DisplayName;
    UPROPERTY(EditAnywhere, Category="Equipment") TSoftObjectPtr<USkeletalMesh> ViewMesh;
    UPROPERTY(EditAnywhere, Category="Equipment") TSoftObjectPtr<UAnimSequence> Idle;
    UPROPERTY(EditAnywhere, Category="Equipment") FVector ReadyLocation = FVector(25.0, 16.0, -24.0);
    UPROPERTY(EditAnywhere, Category="Equipment") FRotator ReadyRotation = FRotator::ZeroRotator;
    UPROPERTY(EditAnywhere, Category="Aiming") bool bEnableAim = false;
    UPROPERTY(EditAnywhere, Category="Aiming") FVector AimLocation = FVector(25.0, 0.0, -12.0);
    UPROPERTY(EditAnywhere, Category="Aiming") FRotator AimRotation = FRotator::ZeroRotator;
    UPROPERTY(EditAnywhere, Category="Aiming") float AimBlendRate = 14.0f;
    UPROPERTY(EditAnywhere, Category="Aiming") float AimViewFov = 74.0f;
    UPROPERTY(EditAnywhere, Category="Feedback") bool bEnableFireFeedback = false;
    UPROPERTY(EditAnywhere, Category="Feedback") float FeedbackSeconds = .24f;
    UPROPERTY(EditAnywhere, Category="Feedback") float ViewKickDegrees = 1.1f;
    UPROPERTY(EditAnywhere, Category="Feedback") float ModelKickDegrees = 3.3f;
    UPROPERTY(EditAnywhere, Category="Feedback") float ModelKickCm = 2.6f;
    UPROPERTY(EditAnywhere, Category="Game Query") float TargetQueryDistance = 4800.0f;
    UPROPERTY(EditAnywhere, Category="Reload") int32 MagazineCapacity = 8;
    UPROPERTY(EditAnywhere, Category="Reload") int32 ReserveCapacity = 24;
    UPROPERTY(EditAnywhere, Category="Reload") bool bEnableReloadWithRounds = false;
    UPROPERTY(EditAnywhere, Category="Reload") bool bEnableReloadEmpty = false;
    UPROPERTY(EditAnywhere, Category="Reload") TSoftObjectPtr<UAnimSequence> ReloadWithRounds;
    UPROPERTY(EditAnywhere, Category="Reload") TSoftObjectPtr<UAnimSequence> ReloadEmpty;
};

UCLASS()
class FAULTLINE_API UEchoArmsComponent : public USkeletalMeshComponent
{
    GENERATED_BODY()

public:
    UEchoArmsComponent();
    void Update(bool bOperationActive, bool bCanShowEquipment, float DeltaSeconds);
    void StartReload();
    UFUNCTION(BlueprintPure, Category="Echo Equipment") int32 GetRounds() const { return Rounds; }
    UFUNCTION(BlueprintPure, Category="Echo Equipment") int32 GetReserve() const { return Reserve; }
    UFUNCTION(BlueprintPure, Category="Echo Equipment") int32 GetReloadState() const { return ReloadState; }
    UFUNCTION(BlueprintPure, Category="Echo Equipment") int32 GetCompletedReloads() const { return CompletedReloads; }
    void SetAim(bool bHeld) { bWantsAim = bHeld; }
    float GetViewFov(float BaseFov) const;
    bool PlayFireFeedback();
    float GetTargetQueryDistance() const;
    UFUNCTION(BlueprintPure, Category="Echo Equipment") float GetCameraKick() const;
    UFUNCTION(BlueprintPure, Category="Echo Equipment") int32 GetFeedbackCount() const { return FeedbackCount; }

    UFUNCTION(BlueprintPure, Category="Echo Equipment") float GetAimFraction() const { return AimFraction; }

private:
    bool LoadEquipment();
    const FEchoWeaponRow* GetEquipment() const;
    void EndReload(bool bTransfer);

    UPROPERTY(Transient) TObjectPtr<UAnimSequence> IdlePose;
    bool bOperationOpen = false;
    int32 Rounds = 0;
    int32 Reserve = 0;
    int32 ReloadState = 0;
    int32 CompletedReloads = 0;
    float ReloadRemaining = 0.0f;

    UPROPERTY(Transient) TObjectPtr<UDataTable> Weapons;
    bool bTriedEquipment = false;
    bool bWantsAim = false;
    float AimFraction = 0.0f;
    float FeedbackTime = 0.0f;
    float FeedbackWeight = 0.0f;
    int32 FeedbackCount = 0;
};
