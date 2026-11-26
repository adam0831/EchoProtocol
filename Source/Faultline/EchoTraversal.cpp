#include "EchoTraversal.h"
#include "EchoArms.h"
#include "EchoBriefing.h"
#include "EchoOperation.h"
#include "AIController.h"
#include "Navigation/PathFollowingComponent.h"
#include "Camera/CameraComponent.h"
#include "CollisionQueryParams.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Components/SpotLightComponent.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerStart.h"
#include "Materials/MaterialInterface.h"

AEchoLadder::AEchoLadder()
{
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("LadderAnchor"));
}

void AEchoLadder::BeginPlay()
{
    Super::BeginPlay();
    if (IsValid(UpperSafetyGate))
    {
        ClosedGateRotation = UpperSafetyGate->GetActorRotation();
    }
}

void AEchoLadder::SetUpperGateOpen(bool bOpen)
{
    if (bUpperGateOpen == bOpen || !IsValid(UpperSafetyGate))
    {
        return;
    }

    FRotator Rotation = ClosedGateRotation;
    Rotation.Yaw += bOpen ? -90.0f : 0.0f;
    UpperSafetyGate->SetActorRotation(Rotation, ETeleportType::TeleportPhysics);
    UpperSafetyGate->SetActorEnableCollision(!bOpen);
    bUpperGateOpen = bOpen;
}

AEchoTraversalCharacter::AEchoTraversalCharacter()
{
    PrimaryActorTick.bCanEverTick = true;
    MovementTuning = TSoftObjectPtr<UEchoMovementTuning>(FSoftObjectPath(TEXT("/Game/EchoProtocol/Game/DA_EchoMovement.DA_EchoMovement")));
    GetCapsuleComponent()->InitCapsuleSize(42.0f, 90.0f);
    GetCapsuleComponent()->SetCollisionProfileName(TEXT("Pawn"));
    UCharacterMovementComponent* Movement = GetCharacterMovement();
    NormalAcceleration = Movement->MaxAcceleration;
    Movement->GravityScale = 1.0f;
    Movement->DefaultLandMovementMode = MOVE_Walking;
    Movement->MaxStepHeight = 40.0f;
    Movement->JumpZVelocity = 297.0f;
    Movement->MaxWalkSpeed = WalkSpeed;
    Movement->MaxWalkSpeedCrouched = 235.0f;
    Movement->GetNavAgentPropertiesRef().bCanCrouch = true;
    Movement->SetCrouchedHalfHeight(58.0f);
    Movement->bOrientRotationToMovement = false;
    bUseControllerRotationYaw = true;
    BaseEyeHeight = 80.0f;
    CrouchedEyeHeight = 45.0f;
    View = CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPersonView"));
    View->SetupAttachment(GetCapsuleComponent());
    View->SetRelativeLocation(FVector(0, 0, BaseEyeHeight));
    View->bUsePawnControlRotation = true;
    EquipmentView = CreateDefaultSubobject<UEchoArmsComponent>(TEXT("EquipmentView"));
    EquipmentView->SetupAttachment(View);
    View->SetEnableFirstPersonScale(true);
    View->SetFirstPersonScale(.33f);
    NightAssist = CreateDefaultSubobject<USpotLightComponent>(TEXT("NightAssist"));
    NightAssist->SetupAttachment(View);
    NightAssist->SetRelativeLocation(FVector(30, 0, 0));
    NightAssist->SetInnerConeAngle(27.0f);
    NightAssist->SetOuterConeAngle(46.0f);
    NightAssist->SetVisibility(false);
}

void AEchoTraversalCharacter::BeginPlay()
{
    Super::BeginPlay();
    const UCharacterMovementComponent* Movement = GetCharacterMovement();
    NormalAcceleration = Movement->MaxAcceleration;
    NormalBrakingDeceleration = Movement->BrakingDecelerationWalking;
    NormalBrakingFriction = Movement->BrakingFriction;
    bNormalSeparateBrakingFriction = Movement->bUseSeparateBrakingFriction;
    ResolvedMovementTuning = MovementTuning.LoadSynchronous();
    EyeHeightFromFeet = GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + BaseEyeHeight;
    LastViewRotation = GetControlRotation();
    SetupBodycam();
}

void AEchoTraversalCharacter::SetupBodycam()
{
    const UEchoMovementTuning& Tuning = GetMovementTuning();
    FPostProcessSettings& Effects = View->PostProcessSettings;
    if (UMaterialInterface* Lens = Tuning.BodycamLens.LoadSynchronous())
    {
        View->AddOrUpdateBlendable(TScriptInterface<IBlendableInterface>(Lens), 1.0f);
    }
    if (Tuning.bEnableExposure)
    {
        Effects.bOverride_AutoExposureMethod = true;
        Effects.bOverride_AutoExposureMinBrightness = true;
        Effects.bOverride_AutoExposureMaxBrightness = true;
        Effects.bOverride_AutoExposureSpeedUp = true;
        Effects.bOverride_AutoExposureSpeedDown = true;
        Effects.AutoExposureMethod = AEM_Histogram;
        Effects.AutoExposureMinBrightness = Tuning.ExposureMinEV;
        Effects.AutoExposureMaxBrightness = Tuning.ExposureMaxEV;
        Effects.AutoExposureSpeedUp = Tuning.BrightAdaptSpeed;
        Effects.AutoExposureSpeedDown = Tuning.DarkAdaptSpeed;
    }
    if (Tuning.bEnableTurnBlur)
    {
        Effects.bOverride_MotionBlurAmount = true;
        Effects.bOverride_MotionBlurMax = true;
        Effects.bOverride_MotionBlurTargetFPS = true;
        Effects.MotionBlurAmount = 0.0f;
        Effects.MotionBlurMax = Tuning.TurnBlurMax;
        Effects.MotionBlurTargetFPS = 60;
    }
}

void AEchoTraversalCharacter::UpdateTurnBlur(float DeltaSeconds)
{
    const UEchoMovementTuning& Tuning = GetMovementTuning();
    if (!Tuning.bEnableTurnBlur || DeltaSeconds <= SMALL_NUMBER)
    {
        return;
    }
    const FRotator Rotation = GetControlRotation();
    const FRotator Delta = (Rotation - LastViewRotation).GetNormalized();
    LastViewRotation = Rotation;
    const float AngularSpeed = FVector2D(Delta.Yaw, Delta.Pitch).Size() / DeltaSeconds;
    const float Scale = FMath::GetMappedRangeValueClamped(FVector2D(Tuning.TurnBlurStart, Tuning.TurnBlurFull), FVector2D(0.0f, 1.0f), AngularSpeed);
    View->PostProcessSettings.MotionBlurAmount = Tuning.TurnBlurStrength * Scale;
}

void AEchoTraversalCharacter::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    Input->BindAxis(TEXT("EchoForward"), this, &AEchoTraversalCharacter::Forward);
    Input->BindAxis(TEXT("EchoRight"), this, &AEchoTraversalCharacter::Right);
    Input->BindAxis(TEXT("EchoLean"), this, &AEchoTraversalCharacter::Lean);
    Input->BindAxis(TEXT("EchoTurn"), this, &AEchoTraversalCharacter::AddControllerYawInput);
    Input->BindAxis(TEXT("EchoLook"), this, &AEchoTraversalCharacter::AddControllerPitchInput);
    Input->BindAction(TEXT("EchoSprint"), IE_Pressed, this, &AEchoTraversalCharacter::SprintPressed);
    Input->BindAction(TEXT("EchoSprint"), IE_Released, this, &AEchoTraversalCharacter::SprintReleased);
    Input->BindAction(TEXT("EchoJump"), IE_Pressed, this, &AEchoTraversalCharacter::TryJump);
    Input->BindAction(TEXT("EchoJump"), IE_Released, this, &AEchoTraversalCharacter::StopJumping);
    Input->BindAction(TEXT("EchoCrouch"), IE_Pressed, this, &AEchoTraversalCharacter::CrouchPressed);
    Input->BindAction(TEXT("EchoCrouch"), IE_Released, this, &AEchoTraversalCharacter::CrouchReleased);
    Input->BindKey(EKeys::R, IE_Pressed, this, &AEchoTraversalCharacter::ReloadEquipment);
    Input->BindKey(EKeys::LeftMouseButton, IE_Pressed, this, &AEchoTraversalCharacter::TapEquipmentFire);
    Input->BindKey(EKeys::RightMouseButton, IE_Pressed, this, &AEchoTraversalCharacter::StartAiming);
    Input->BindKey(EKeys::RightMouseButton, IE_Released, this, &AEchoTraversalCharacter::StopAiming);
}

void AEchoTraversalCharacter::TapEquipmentFire()
{
    if (Controller && !Controller->IsMoveInputIgnored())
    {
        if (EquipmentView->PlayFireFeedback())
        {
            if (UEchoOperationComponent* Operation = GetOperation())
            {
                Operation->RecordAcceptedShot(EquipmentView->GetTargetQueryDistance());
            }
        }
    }
}

void AEchoTraversalCharacter::ReloadEquipment()
{
    if (Controller && !Controller->IsMoveInputIgnored())
    {
        EquipmentView->StartReload();
    }
}

void AEchoTraversalCharacter::StartAiming() { EquipmentView->SetAim(true); }
void AEchoTraversalCharacter::StopAiming() { EquipmentView->SetAim(false); }

void AEchoTraversalCharacter::SprintPressed()
{
    if (!Controller || !Controller->IsMoveInputIgnored())
    {
        SetSprinting(true);
    }
}
void AEchoTraversalCharacter::SprintReleased() { SetSprinting(false); }
void AEchoTraversalCharacter::SetSprinting(bool bSprint)
{
    if (bSprint && !bWantsSprint)
    {
        bSprintNeedsRelease = SprintStamina < GetMovementTuning().RestartStamina;
    }
    else if (!bSprint)
    {
        bSprintNeedsRelease = false;
    }
    bWantsSprint = bSprint;
    UpdateMovementTuning();
}

const UEchoMovementTuning& AEchoTraversalCharacter::GetMovementTuning() const
{
    return ResolvedMovementTuning ? *ResolvedMovementTuning : *GetDefault<UEchoMovementTuning>();
}

bool AEchoTraversalCharacter::CanSprint() const
{
    const UEchoOperationComponent* Operation = GetOperation();
    return bWantsSprint && !bSprintNeedsRelease && !bIsCrouched && !ActiveLadder && (!Operation || !Operation->IsDown());
}

void AEchoTraversalCharacter::UpdateStamina(float DeltaSeconds)
{
    const UCharacterMovementComponent* Movement = GetCharacterMovement();
    const UEchoMovementTuning& Tuning = GetMovementTuning();
    const bool bRunning = CanSprint() && Movement->IsMovingOnGround() && !Movement->GetCurrentAcceleration().IsNearlyZero()
        && Movement->Velocity.SizeSquared2D() > FMath::Square(WalkSpeed + 1.0f);
    if (bRunning)
    {
        RecoveryDelayRemaining = Tuning.RecoveryPause;
        SprintStamina = FMath::Max(0.0f, SprintStamina - DeltaSeconds / FMath::Max(0.1f, Tuning.SprintSeconds));
        bSprintNeedsRelease = SprintStamina <= 0.0f;
    }
    else
    {
        const float RecoveryTime = FMath::Max(0.0f, DeltaSeconds - RecoveryDelayRemaining);
        RecoveryDelayRemaining = FMath::Max(0.0f, RecoveryDelayRemaining - DeltaSeconds);
        SprintStamina = FMath::Min(1.0f, SprintStamina + RecoveryTime / FMath::Max(0.1f, Tuning.RecoverySeconds));
    }
}

void AEchoTraversalCharacter::UpdateMovementTuning()
{
    UCharacterMovementComponent* Movement = GetCharacterMovement();
    const UEchoMovementTuning& Tuning = GetMovementTuning();
    const bool bSprinting = CanSprint();
    const bool bWeightedWalk = IsPlayerControlled() && Movement->IsMovingOnGround() && !bSprinting && !bIsCrouched;
    const bool bSoftStop = bWeightedWalk && Movement->Velocity.SizeSquared2D() <= FMath::Square(WalkSpeed + 1.0f);
    const UEchoOperationComponent* Operation = GetOperation();
    const float Mobility = Operation ? Operation->GetMovementScale() : 1.0f;
    Movement->MaxWalkSpeed = (bSprinting ? SprintSpeed : WalkSpeed) * Mobility;
    Movement->MaxWalkSpeedCrouched = 235.0f * Mobility;
    Movement->MaxAcceleration = bWeightedWalk ? WalkAcceleration : NormalAcceleration;
    Movement->BrakingDecelerationWalking = bSoftStop ? Tuning.WalkBraking : NormalBrakingDeceleration;
    Movement->bUseSeparateBrakingFriction = bSoftStop || bNormalSeparateBrakingFriction;
    Movement->BrakingFriction = bSoftStop ? Tuning.WalkBrakingFriction : NormalBrakingFriction;
}

void AEchoTraversalCharacter::UpdateView(float DeltaSeconds)
{
    const UEchoMovementTuning& Tuning = GetMovementTuning();
    UpdateTurnBlur(DeltaSeconds);
    const float HalfHeight = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const float TargetEye = HalfHeight + BaseEyeHeight;
    const float Blend = 1.0f - FMath::Exp(-Tuning.EyeBlendRate * DeltaSeconds);
    EyeHeightFromFeet = FMath::Lerp(EyeHeightFromFeet, TargetEye, Blend);
    const float GroundSpeed = GetVelocity().Size2D();
    if (Tuning.bEnableWalkSway)
    {
        const bool bStriding = GetCharacterMovement()->IsMovingOnGround() && GroundSpeed > 12.0f;
        const float TargetWeight = bStriding ? FMath::Clamp(GroundSpeed / FMath::Max(1.0f, WalkSpeed), 0.0f, 1.35f)
            * (bIsCrouched ? 0.45f : 1.0f) * FMath::Lerp(1.12f, 1.0f, SprintStamina) : 0.0f;
        SwayWeight = FMath::FInterpTo(SwayWeight, TargetWeight, DeltaSeconds, 9.0f);
        SwayPhase = FMath::Fmod(SwayPhase + DeltaSeconds * GroundSpeed * (UE_TWO_PI / Tuning.SwayStepCm), UE_TWO_PI * 2.0f);
    }
    SwayRoll = FMath::Sin(SwayPhase * 0.5f) * Tuning.WalkRollDegrees * SwayWeight;
    const FVector HeadOffset(0.0f, 0.0f, EyeHeightFromFeet - HalfHeight + FMath::Sin(SwayPhase) * Tuning.WalkSwayCm * SwayWeight);
    const FTransform& CapsuleTransform = GetCapsuleComponent()->GetComponentTransform();
    const FVector CapsuleCenter = CapsuleTransform.GetLocation();
    const FVector Target = CapsuleTransform.TransformPositionNoScale(HeadOffset);
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoViewClearance), false, this);
    const FCollisionShape Clearance = FCollisionShape::MakeSphere(Tuning.EyeClearanceRadius);
    const auto ClearFraction = [this, &Query, &Clearance](const FVector& Start, const FVector& End)
    {
        FHitResult Hit;
        return GetWorld()->SweepSingleByChannel(Hit, Start, End, FQuat::Identity, ECC_Camera, Clearance, Query)
            ? Hit.Time : 1.0f;
    };
    const FVector ClearHead = HeadOffset * ClearFraction(CapsuleCenter, Target);
    const FVector EyeCenter = CapsuleTransform.TransformPositionNoScale(ClearHead);
    const float LeanBlend = 1.0f - FMath::Exp(-Tuning.LeanBlendRate * DeltaSeconds);
    LeanAmount = FMath::Lerp(LeanAmount, ActiveLadder ? 0.0f : LeanInput, LeanBlend);
    const FVector SideOffset(0.0f, LeanAmount * Tuning.LeanDistance, 0.0f);
    const float SideClearance = SideOffset.IsNearlyZero() ? 1.0f
        : ClearFraction(EyeCenter, EyeCenter + CapsuleTransform.TransformVectorNoScale(SideOffset));
    LeanRoll = LeanAmount * SideClearance * Tuning.LeanAngle;
    View->SetRelativeLocation(ClearHead + SideClearance * SideOffset);
}

void AEchoTraversalCharacter::CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult)
{
    Super::CalcCamera(DeltaTime, OutResult);
    OutResult.Rotation.Roll += LeanRoll + SwayRoll;
    OutResult.FOV = EquipmentView->GetViewFov(OutResult.FOV);
    OutResult.Rotation.Pitch += EquipmentView->GetCameraKick();
    if (const UEchoOperationComponent* Operation = GetOperation())
    {
        OutResult.Rotation.Pitch += Operation->GetHitOffset();
        if (Operation->IsDown())
        {
            OutResult.Location.Z -= Operation->GetData()->DownViewDrop;
        }
        if (Operation->IsNightOn())
        {
            FPostProcessSettings& Effects = OutResult.PostProcessSettings;
            Effects.bOverride_SceneColorTint = true;
            Effects.SceneColorTint = FLinearColor(.64f, 1.0f, .72f);
            Effects.bOverride_AutoExposureBias = true;
            Effects.AutoExposureBias = Operation->GetData()->NightExposure;
            NightAssist->SetWorldRotation(OutResult.Rotation);
        }
    }
}

UEchoOperationComponent* AEchoTraversalCharacter::GetOperation() const
{
    const AEchoBriefingController* Briefing = Cast<AEchoBriefingController>(Controller);
    return Briefing ? Briefing->GetEchoOperation() : nullptr;
}

void AEchoTraversalCharacter::GetActorEyesViewPoint(FVector& Location, FRotator& Rotation) const
{
    Location = View->GetComponentLocation();
    Rotation = GetViewRotation();
}

float AEchoTraversalCharacter::TakeDamage(float DamageAmount, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
    UEchoOperationComponent* Operation = GetOperation();
    const float Applied = Super::TakeDamage(DamageAmount, DamageEvent, EventInstigator, DamageCauser);
    return Operation && Operation->IsActive() ? Operation->ReceiveHit(Applied) : Applied;
}

void AEchoTraversalCharacter::SetNightAssist(bool bOn, const UEchoOperationData* Data)
{
    if (bOn && Data)
    {
        NightAssist->SetIntensity(Data->NightLight);
        NightAssist->SetAttenuationRadius(Data->NightRange);
    }
    NightAssist->SetVisibility(bOn);
}

void AEchoTraversalCharacter::EndOperationMovement()
{
    if (ActiveLadder)
    {
        ActiveLadder->SetUpperGateOpen(false);
        ActiveLadder = nullptr;
    }
    bVaulting = false;
    StopJumping();
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->DisableMovement();
}

void AEchoTraversalCharacter::Forward(float Value) { ForwardInput = Value; }
void AEchoTraversalCharacter::Right(float Value) { RightInput = Value; }
void AEchoTraversalCharacter::Lean(float Value) { LeanInput = FMath::Clamp(Value, -1.0f, 1.0f); }
void AEchoTraversalCharacter::CrouchPressed()
{
    if (!Controller || !Controller->IsMoveInputIgnored())
    {
        SetCrouching(true);
    }
}
void AEchoTraversalCharacter::CrouchReleased() { SetCrouching(false); }

void AEchoTraversalCharacter::SetTraversalInput(float ForwardValue, float RightValue)
{
    ForwardInput = ForwardValue;
    RightInput = RightValue;
}

void AEchoTraversalCharacter::SetCrouching(bool bCrouch)
{
    if (bCrouch && !ActiveLadder && !bVaulting)
    {
        Crouch();
    }
    else
    {
        UnCrouch();
    }
}

bool AEchoTraversalCharacter::IsClimbing() const { return ActiveLadder != nullptr; }

bool AEchoTraversalCharacter::AttachLadder(AEchoLadder* Ladder)
{
    if (!Ladder || ActiveLadder || bIsCrouched || bWaitForLadderInputRelease)
    {
        return false;
    }
    const FVector Origin = Ladder->GetActorLocation();
    const FVector Feet = GetActorLocation() - FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    const bool bNearUpperLanding = FMath::Abs(Feet.Z - (Origin.Z + Ladder->Rise)) < 38.0f
        && FVector::Dist2D(Feet, Ladder->UpperLanding) < 95.0f;
    if ((!bNearUpperLanding && FVector::Dist2D(Feet, Origin) > 150.0f) || Feet.Z < Origin.Z - 38.0f ||
        Feet.Z > Origin.Z + Ladder->Rise + 38.0f ||
        FVector::DotProduct(GetActorForwardVector(), Ladder->Facing.GetSafeNormal2D()) < 0.45)
    {
        return false;
    }
    FVector Aligned(Origin.X, Origin.Y, GetActorLocation().Z);
    if (bNearUpperLanding)
    {
        Ladder->SetUpperGateOpen(true);
    }
    FHitResult Hit;
    SetActorLocation(Aligned, true, &Hit);
    if (Hit.bBlockingHit && FVector::Dist2D(GetActorLocation(), Aligned) > 5.0f)
    {
        Ladder->SetUpperGateOpen(false);
        return false;
    }
    ActiveLadder = Ladder;
    GetCharacterMovement()->StopMovementImmediately();
    // MOVE_None disables free flight while climbing; only the swept ladder axis below moves the capsule.
    GetCharacterMovement()->SetMovementMode(MOVE_None);
    return true;
}

bool AEchoTraversalCharacter::StepOff(const FVector& Target)
{
    const FVector Center = Target + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2.0f);
    FHitResult Hit;
    SetActorLocation(Center, true, &Hit);
    if (Hit.bBlockingHit && FVector::Dist(GetActorLocation(), Center) > 5.0f)
    {
        return false;
    }
    if (Target.Equals(ActiveLadder->LowerLanding) && bShaftDescending)
    {
        if (UEchoOperationComponent* Operation = GetOperation())
        {
            Operation->RecordShaft(ActiveLadder);
        }
    }
    ActiveLadder->SetUpperGateOpen(false);
    ActiveLadder = nullptr;
    GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    return true;
}

void AEchoTraversalCharacter::TryJump()
{
    const UEchoOperationComponent* Operation = GetOperation();
    if (bVaulting || (Controller && Controller->IsMoveInputIgnored()) || (Operation && (Operation->IsDown() || Operation->IsDead())))
    {
        return;
    }
    if (ActiveLadder)
    {
        const FVector Away = -ActiveLadder->Facing.GetSafeNormal2D();
        ActiveLadder->SetUpperGateOpen(false);
        ActiveLadder = nullptr;
        bWaitForLadderInputRelease = true;
        GetCharacterMovement()->SetMovementMode(MOVE_Falling);
        LaunchCharacter(Away * 180.0f + FVector(0, 0, 150.0f), true, true);
        return;
    }
    if (!TryVault())
    {
        Jump();
    }
}

bool AEchoTraversalCharacter::TryVault()
{
    UCharacterMovementComponent* Movement = GetCharacterMovement();
    if (bIsCrouched || ForwardInput < 0.25f || !Movement->IsMovingOnGround())
    {
        return false;
    }

    const UEchoMovementTuning& Tuning = GetMovementTuning();
    const UCapsuleComponent* Capsule = GetCapsuleComponent();
    const float Half = Capsule->GetScaledCapsuleHalfHeight();
    const float Radius = Capsule->GetScaledCapsuleRadius();
    const FVector Start = GetActorLocation();
    const FVector Foot = Start - FVector(0.0f, 0.0f, Half);
    const FVector ForwardDirection = GetActorForwardVector().GetSafeNormal2D();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoVault), false, this);
    const auto Trace = [this, &Query](FHitResult& Result, const FVector& A, const FVector& B)
    {
        return GetWorld()->LineTraceSingleByProfile(Result, A, B, TEXT("Pawn"), Query);
    };

    FHitResult Front;
    const FVector LowProbe = Foot + FVector(0.0f, 0.0f, Tuning.VaultMinHeight);
    const FVector HighProbe = LowProbe + FVector(0.0f, 0.0f, 27.0f);
    const FVector Reach = ForwardDirection * Tuning.VaultReach;
    if (!Trace(Front, LowProbe, LowProbe + Reach) && !Trace(Front, HighProbe, HighProbe + Reach))
    {
        return false;
    }

    float TopZ = Foot.Z;
    for (float Depth = 10.0f; Depth < Tuning.VaultAcross - Radius; Depth += 13.0f)
    {
        FVector Probe = Front.ImpactPoint + ForwardDirection * Depth;
        Probe.Z = Foot.Z + Tuning.VaultMaxHeight + 5.0f;
        FHitResult Top;
        if (Trace(Top, Probe, FVector(Probe.X, Probe.Y, Foot.Z)) && Top.GetComponent() == Front.GetComponent())
        {
            TopZ = FMath::Max(TopZ, Top.ImpactPoint.Z);
        }
    }
    if (TopZ - Foot.Z < Tuning.VaultMinHeight || TopZ - Foot.Z > Tuning.VaultMaxHeight)
    {
        return false;
    }

    FVector Far = Front.ImpactPoint + ForwardDirection * Tuning.VaultAcross;
    Far.Z = Foot.Z;
    FHitResult Ground;
    if (!Trace(Ground, Far + FVector(0.0f, 0.0f, 28.0f), Far - FVector(0.0f, 0.0f, 28.0f))
        || !Movement->IsWalkable(Ground) || Ground.GetComponent() == Front.GetComponent())
    {
        return false;
    }

    const float RaisedZ = TopZ + Half + 8.0f;
    const FVector AboveStart(Start.X, Start.Y, RaisedZ);
    const FVector AboveEnd(Far.X, Far.Y, RaisedZ);
    const FVector Landing(Far.X, Far.Y, Ground.ImpactPoint.Z + Half + 2.5f);
    const FCollisionShape Shape = FCollisionShape::MakeCapsule(Radius, Half);
    const auto Blocked = [this, &Query, &Shape](const FVector& A, const FVector& B)
    {
        return GetWorld()->SweepTestByProfile(A, B, FQuat::Identity, TEXT("Pawn"), Shape, Query);
    };
    if (Blocked(Start, AboveStart) || Blocked(AboveStart, AboveEnd) || Blocked(AboveEnd, Landing))
    {
        return false;
    }

    VaultPoints[0] = Start;
    VaultPoints[1] = AboveStart;
    VaultPoints[2] = AboveEnd;
    VaultPoints[3] = Landing;
    VaultTime = 0.0f;
    bVaulting = true;
    Movement->StopMovementImmediately();
    Movement->SetMovementMode(MOVE_None);
    return true;
}

void AEchoTraversalCharacter::UpdateVault(float DeltaSeconds)
{
    VaultTime += DeltaSeconds;
    const float Progress = FMath::Min(1.0f, VaultTime / FMath::Max(0.1f, GetMovementTuning().VaultDuration));
    const float Phase = Progress < 0.27f ? Progress / 0.27f
        : Progress < 0.76f ? 1.0f + (Progress - 0.27f) / 0.49f : 2.0f + (Progress - 0.76f) / 0.24f;
    const int32 Segment = FMath::Min(2, FMath::FloorToInt(Phase));
    const FVector Target = FMath::Lerp(VaultPoints[Segment], VaultPoints[Segment + 1],
        FMath::SmoothStep(0.0f, 1.0f, Phase - Segment));
    FHitResult Hit;
    SetActorLocation(Target, true, &Hit);
    if (Hit.bBlockingHit || Progress >= 1.0f)
    {
        bVaulting = false;
        GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    }
}

void AEchoTraversalCharacter::Tick(float DeltaSeconds)
{
    const UEchoOperationComponent* CurrentOperation = GetOperation();
    EquipmentView->Update(CurrentOperation && CurrentOperation->IsActive(),
        CurrentOperation && !CurrentOperation->IsDown() && !IsClimbing() && !IsVaulting(), DeltaSeconds);
    if (const UEchoOperationComponent* Operation = GetOperation(); Operation && Operation->IsDead())
    {
        Super::Tick(DeltaSeconds);
        return;
    }
    if (bVaulting)
    {
        UpdateVault(DeltaSeconds);
        Super::Tick(DeltaSeconds);
        UpdateView(DeltaSeconds);
        return;
    }
    if (FMath::IsNearlyZero(ForwardInput))
    {
        bWaitForLadderInputRelease = false;
    }
    if (ActiveLadder && !IsValid(ActiveLadder.Get()))
    {
        ActiveLadder = nullptr;
        GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    }

    if (!ActiveLadder && GetCharacterMovement()->MovementMode == MOVE_Flying)
    {
        GetCharacterMovement()->SetMovementMode(MOVE_Falling);
        GetCapsuleComponent()->SetCollisionProfileName(TEXT("Pawn"));
        SetActorEnableCollision(true);
    }

    if (ActiveLadder && !FMath::IsNearlyZero(ForwardInput))
    {
        const float HalfHeight = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        const float Base = ActiveLadder->GetActorLocation().Z;
        const float Upper = Base + ActiveLadder->Rise;
        FVector Next = GetActorLocation();
        Next.Z = FMath::Clamp(Next.Z + ForwardInput * 205.0f * DeltaSeconds,
                              Base + HalfHeight + 2.0f, Upper + HalfHeight + 2.0f);
        if (ForwardInput > 0.0f && Next.Z >= Upper + HalfHeight - 15.0f)
        {
            ActiveLadder->SetUpperGateOpen(true);
        }
        else if (ForwardInput < 0.0f && Next.Z < Upper - HalfHeight - 2.0f)
        {
            ActiveLadder->SetUpperGateOpen(false);
        }
        SetActorLocation(Next, true);
        if (ForwardInput > 0.0f && GetActorLocation().Z >= Upper + HalfHeight + 1.0f)
        {
            StepOff(ActiveLadder->UpperLanding);
        }
        else if (ForwardInput < 0.0f && GetActorLocation().Z <= Base + HalfHeight + 2.1f)
        {
            StepOff(ActiveLadder->LowerLanding);
        }
    }
    else if (!ActiveLadder && Controller)
    {
        if (!FMath::IsNearlyZero(ForwardInput))
        {
            for (TActorIterator<AEchoLadder> It(GetWorld()); It; ++It)
            {
                const float Feet = GetActorLocation().Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
                const float Top = It->GetActorLocation().Z + It->Rise;
                const bool bMovingIntoLadder = Feet < Top - 35.0f ? ForwardInput > 0.0f : ForwardInput < 0.0f;
                if (bMovingIntoLadder && (!Controller->IsMoveInputIgnored()) && AttachLadder(*It))
                {
                    bShaftDescending = ForwardInput < 0.0f;
                    break;
                }
            }
        }

        if (!ActiveLadder)
        {
            const FRotator Yaw(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
            AddMovementInput(Yaw.Vector(), ForwardInput);
            AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y), RightInput);
        }
    }
    UpdateStamina(DeltaSeconds);
    UpdateMovementTuning();
    Super::Tick(DeltaSeconds);
    UpdateView(DeltaSeconds);
}

void AEchoTraversalCharacter::FellOutOfWorld(const UDamageType& DamageType)
{
    AController* Previous = Controller;
    AGameModeBase* Mode = GetWorld()->GetAuthGameMode();
    Super::FellOutOfWorld(DamageType);
    if (IsValid(Previous) && Mode)
    {
        Mode->RestartPlayer(Previous);
    }
}

AEchoTraversalMode::AEchoTraversalMode()
{
    DefaultPawnClass = AEchoTraversalCharacter::StaticClass();
    PlayerControllerClass = AEchoBriefingController::StaticClass();
    HUDClass = AEchoBriefingHUD::StaticClass();
}

AActor* AEchoTraversalMode::ChoosePlayerStart_Implementation(AController* Player)
{
    for (TActorIterator<APlayerStart> It(GetWorld()); It; ++It)
    {
        if (It->PlayerStartTag == TEXT("Lobby"))
        {
            return *It;
        }
    }
    return Super::ChoosePlayerStart_Implementation(Player);
}

AEchoTraversalCharacter* AEchoTraversalMode::SpawnRoutePawn(FVector Location)
{
    AEchoTraversalCharacter* Pawn = GetWorld()->SpawnActor<AEchoTraversalCharacter>(
        AEchoTraversalCharacter::StaticClass(), Location, FRotator::ZeroRotator);
    if (Pawn)
    {
        Pawn->SpawnDefaultController();
    }
    return Pawn;
}

FName AEchoTraversalMode::RequestRouteMove(AEchoTraversalCharacter* Pawn, FVector Location)
{
    AAIController* AI = Pawn ? Cast<AAIController>(Pawn->GetController()) : nullptr;
    if (!AI)
    {
        return TEXT("NoController");
    }
    const EPathFollowingRequestResult::Type Result = AI->MoveToLocation(Location, 28, false, true, true, false, nullptr, false);
    if (Result == EPathFollowingRequestResult::RequestSuccessful)
    {
        return TEXT("Requested");
    }
    return Result == EPathFollowingRequestResult::AlreadyAtGoal ? TEXT("AlreadyAtGoal") : TEXT("Failed");
}
