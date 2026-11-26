#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "EchoTraversal.generated.h"

class UCameraComponent;
class UEchoArmsComponent;
class UMaterialInterface;
class USpotLightComponent;
class UEchoOperationComponent;
class UEchoOperationData;
struct FMinimalViewInfo;

UCLASS(BlueprintType)
class FAULTLINE_API UEchoMovementTuning : public UDataAsset
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, Category="Stopping", meta=(ClampMin="1")) float WalkBraking = 850.0f;
    UPROPERTY(EditAnywhere, Category="Stopping", meta=(ClampMin="0")) float WalkBrakingFriction = 0.9f;
    UPROPERTY(EditAnywhere, Category="Stamina", meta=(ClampMin="0.1")) float SprintSeconds = 6.0f;
    UPROPERTY(EditAnywhere, Category="Stamina", meta=(ClampMin="0.1")) float RecoverySeconds = 5.0f;
    UPROPERTY(EditAnywhere, Category="Stamina", meta=(ClampMin="0")) float RecoveryPause = 0.85f;
    UPROPERTY(EditAnywhere, Category="Stamina", meta=(ClampMin="0", ClampMax="1")) float RestartStamina = 0.25f;
    UPROPERTY(EditAnywhere, Category="Camera", meta=(ClampMin="1")) float EyeBlendRate = 14.0f;
    UPROPERTY(EditAnywhere, Category="Camera", meta=(ClampMin="1")) float EyeClearanceRadius = 4.0f;
    UPROPERTY(EditAnywhere, Category="Camera", meta=(ClampMin="0")) float LeanDistance = 48.0f;
    UPROPERTY(EditAnywhere, Category="Camera", meta=(ClampMin="0")) float LeanAngle = 8.0f;
    UPROPERTY(EditAnywhere, Category="Camera", meta=(ClampMin="1")) float LeanBlendRate = 12.0f;
    UPROPERTY(EditAnywhere, Category="Vault", meta=(ClampMin="1")) float VaultMinHeight = 32.0f;
    UPROPERTY(EditAnywhere, Category="Vault", meta=(ClampMin="1")) float VaultMaxHeight = 100.0f;
    UPROPERTY(EditAnywhere, Category="Vault", meta=(ClampMin="1")) float VaultReach = 100.0f;
    UPROPERTY(EditAnywhere, Category="Vault", meta=(ClampMin="80")) float VaultAcross = 152.0f;
    UPROPERTY(EditAnywhere, Category="Vault", meta=(ClampMin="0.1")) float VaultDuration = 0.58f;
    UPROPERTY(EditAnywhere, Category="Bodycam") TSoftObjectPtr<UMaterialInterface> BodycamLens;
    UPROPERTY(EditAnywhere, Category="Bodycam") bool bEnableWalkSway = false;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="0")) float WalkSwayCm = 1.35f;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="0")) float WalkRollDegrees = 0.75f;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="10")) float SwayStepCm = 128.0f;
    UPROPERTY(EditAnywhere, Category="Bodycam") bool bEnableExposure = false;
    UPROPERTY(EditAnywhere, Category="Bodycam") float ExposureMinEV = -3.0f;
    UPROPERTY(EditAnywhere, Category="Bodycam") float ExposureMaxEV = 9.0f;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="0.02")) float BrightAdaptSpeed = 2.5f;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="0.02")) float DarkAdaptSpeed = 1.25f;
    UPROPERTY(EditAnywhere, Category="Bodycam") bool bEnableTurnBlur = false;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="0")) float TurnBlurStart = 100.0f;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="1")) float TurnBlurFull = 420.0f;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="0", ClampMax="1")) float TurnBlurStrength = 0.16f;
    UPROPERTY(EditAnywhere, Category="Bodycam", meta=(ClampMin="0")) float TurnBlurMax = 1.0f;
};

UCLASS()
class FAULTLINE_API AEchoLadder : public AActor
{
    GENERATED_BODY()

public:
    AEchoLadder();
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Traversal") FVector LowerLanding;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Traversal") FVector UpperLanding;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Traversal") float Rise = 400.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Traversal") FVector Facing = FVector::ForwardVector;
    UPROPERTY(EditInstanceOnly, Category="Traversal") TObjectPtr<AActor> UpperSafetyGate;
    void SetUpperGateOpen(bool bOpen);

protected:
    virtual void BeginPlay() override;

private:
    FRotator ClosedGateRotation = FRotator::ZeroRotator;
    bool bUpperGateOpen = false;
};

UCLASS()
class FAULTLINE_API AEchoTraversalCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    AEchoTraversalCharacter();
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Movement") float WalkSpeed = 270.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Movement", meta=(ClampMin="1.0")) float WalkAcceleration = 720.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Movement") float SprintSpeed = 750.0f;
    UPROPERTY(EditDefaultsOnly, Category="Movement") TSoftObjectPtr<UEchoMovementTuning> MovementTuning;
    UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category="Movement") float SprintStamina = 1.0f;
    UFUNCTION(BlueprintCallable, Category="Movement") void SetSprinting(bool bSprint);
    virtual void Tick(float DeltaSeconds) override;
    virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult) override;
    virtual void FellOutOfWorld(const UDamageType& DamageType) override;
    virtual float TakeDamage(float DamageAmount, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;
    virtual void GetActorEyesViewPoint(FVector& Location, FRotator& Rotation) const override;
    void SetNightAssist(bool bOn, const UEchoOperationData* Data);
    void EndOperationMovement();
    UFUNCTION(BlueprintCallable, Category="Traversal") void SetTraversalInput(float Forward, float Right);
    UFUNCTION(BlueprintCallable, Category="Traversal") bool AttachLadder(AEchoLadder* Ladder);
    UFUNCTION(BlueprintPure, Category="Traversal") bool IsClimbing() const;
    UFUNCTION(BlueprintPure, Category="Traversal") bool IsVaulting() const { return bVaulting; }
    UFUNCTION(BlueprintCallable, Category="Traversal") void TryJump();
    UFUNCTION(BlueprintCallable, Category="Traversal") void SetCrouching(bool bCrouch);

protected:
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;

private:
    UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> View;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UEchoArmsComponent> EquipmentView;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USpotLightComponent> NightAssist;
    UPROPERTY(Transient) TObjectPtr<AEchoLadder> ActiveLadder;
    UPROPERTY(Transient) TObjectPtr<UEchoMovementTuning> ResolvedMovementTuning;
    float ForwardInput = 0.0f;
    float RightInput = 0.0f;
    float EyeHeightFromFeet = 0.0f;
    float LeanInput = 0.0f;
    float LeanAmount = 0.0f;
    float LeanRoll = 0.0f;
    float SwayPhase = 0.0f;
    float SwayWeight = 0.0f;
    float SwayRoll = 0.0f;
    FRotator LastViewRotation = FRotator::ZeroRotator;
    FVector VaultPoints[4] = {};
    float VaultTime = 0.0f;
    bool bVaulting = false;
    float NormalAcceleration = 0.0f;
    float NormalBrakingDeceleration = 0.0f;
    float NormalBrakingFriction = 0.0f;
    bool bNormalSeparateBrakingFriction = false;
    void Forward(float Value);
    void Right(float Value);
    void Lean(float Value);
    bool bWantsSprint = false;
    bool bSprintNeedsRelease = false;
    float RecoveryDelayRemaining = 0.0f;
    bool bWaitForLadderInputRelease = false;
    bool bShaftDescending = false;
    void TapEquipmentFire();
    void ReloadEquipment();
    void StartAiming();
    void StopAiming();
    void SprintPressed();
    void SprintReleased();
    void CrouchPressed();
    void CrouchReleased();
    void UpdateMovementTuning();
    void UpdateStamina(float DeltaSeconds);
    void UpdateView(float DeltaSeconds);
    void SetupBodycam();
    void UpdateTurnBlur(float DeltaSeconds);
    bool TryVault();
    void UpdateVault(float DeltaSeconds);
    bool CanSprint() const;
    const UEchoMovementTuning& GetMovementTuning() const;
    bool StepOff(const FVector& Target);
    UEchoOperationComponent* GetOperation() const;
};

UCLASS()
class FAULTLINE_API AEchoTraversalMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AEchoTraversalMode();
    UFUNCTION(BlueprintCallable, Category="Traversal QA") AEchoTraversalCharacter* SpawnRoutePawn(FVector Location);
    UFUNCTION(BlueprintCallable, Category="Traversal QA") FName RequestRouteMove(AEchoTraversalCharacter* Pawn, FVector Location);
    virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;
};
