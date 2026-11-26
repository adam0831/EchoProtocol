#include "EchoArms.h"

#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

UEchoArmsComponent::UEchoArmsComponent()
{
    SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SetCanEverAffectNavigation(false);
    SetOnlyOwnerSee(true);
    SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::FirstPerson);
    SetVisibility(false);
    VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPose;
}

const FEchoWeaponRow* UEchoArmsComponent::GetEquipment() const
{
    static const FName Slot(TEXT("Sidearm"));
    return Weapons ? Weapons->FindRow<FEchoWeaponRow>(Slot, TEXT("Echo player equipment"), false) : nullptr;
}

bool UEchoArmsComponent::LoadEquipment()
{
    bTriedEquipment = true;
    const TCHAR* Table = TEXT("/Game/EchoProtocol/Game/DT_Weapons.DT_Weapons");
#if WITH_EDITOR
    FString TestName;
    if (GetWorld()->WorldType == EWorldType::PIE
        && FParse::Value(FCommandLine::Get(), TEXT("EchoGameCheck="), TestName)
        && TestName.StartsWith(TEXT("arms_")) && !TestName.EndsWith(TEXT("_release")))
    {
        Table = TEXT("/Game/_AutoTest/DT_WeaponsTest.DT_WeaponsTest");
    }
#endif
    Weapons = LoadObject<UDataTable>(nullptr, Table, nullptr, LOAD_NoWarn);
    const FEchoWeaponRow* Row = GetEquipment();
    if (!Row)
    {
        return false;
    }
    USkeletalMesh* Body = Row->ViewMesh.LoadSynchronous();
    UAnimSequence* Pose = Row->Idle.LoadSynchronous();
    if (!Body || !Pose || !Body->GetSkeleton() || Pose->GetSkeleton() != Body->GetSkeleton())
    {
        return false;
    }
    SetSkeletalMeshAsset(Body);
    SetRelativeLocationAndRotation(Row->ReadyLocation, Row->ReadyRotation);
    IdlePose = Pose;
    PlayAnimation(IdlePose, true);
    return true;
}

void UEchoArmsComponent::Update(bool bOperationActive, bool bCanShowEquipment, float DeltaSeconds)
{
    const APawn* Pawn = Cast<APawn>(GetOwner());
    const bool bLoaded = bOperationActive && Pawn && Pawn->IsLocallyControlled()
        && (bTriedEquipment ? GetSkeletalMeshAsset() != nullptr : LoadEquipment());
    if (bLoaded && !bOperationOpen)
    {
        const FEchoWeaponRow& Row = *GetEquipment();
        Rounds = FMath::Max(0, Row.MagazineCapacity);
        Reserve = FMath::Max(0, Row.ReserveCapacity);
        CompletedReloads = FeedbackCount = 0;
    }
    bOperationOpen = bLoaded;
    const bool bEquipped = bLoaded && bCanShowEquipment;
    if (bEquipped != IsVisible())
    {
        SetVisibility(bEquipped);
    }
    if (!bEquipped)
    {
        EndReload(false);
        AimFraction = FeedbackTime = FeedbackWeight = 0.0f;
        bWantsAim = false;
        return;
    }
    const FEchoWeaponRow& Row = *GetEquipment();
    if (ReloadState != 0)
    {
        ReloadRemaining -= DeltaSeconds;
        if (ReloadRemaining <= 0.0f)
        {
            EndReload(true);
        }
    }
    const float Target = bWantsAim && Row.bEnableAim && ReloadState == 0 ? 1.0f : 0.0f;
    AimFraction = FMath::FInterpTo(AimFraction, Target, DeltaSeconds, Row.AimBlendRate);
    const float Blend = FMath::SmoothStep(0.0f, 1.0f, AimFraction);
    FeedbackTime = FMath::Max(0.0f, FeedbackTime - DeltaSeconds);
    const float Remaining = FeedbackTime / FMath::Max(.02f, Row.FeedbackSeconds);
    FeedbackWeight = FMath::Square(Remaining);
    const FQuat Rotation = FQuat::Slerp(Row.ReadyRotation.Quaternion(), Row.AimRotation.Quaternion(), Blend);
    const FQuat Kick = FRotator(Row.ModelKickDegrees * FeedbackWeight, 0.0f, 0.0f).Quaternion();
    const FVector Position = FMath::Lerp(Row.ReadyLocation, Row.AimLocation, Blend);
    SetRelativeLocationAndRotation(Position - FVector(Row.ModelKickCm * FeedbackWeight, 0.0f, 0.0f), Kick * Rotation);
}

bool UEchoArmsComponent::PlayFireFeedback()
{
    const FEchoWeaponRow* Row = GetEquipment();
    if (Row && Row->bEnableFireFeedback && IsVisible() && FeedbackTime <= 0.0f && ReloadState == 0)
    {
        if (Row->bEnableReloadWithRounds || Row->bEnableReloadEmpty)
        {
            if (Rounds <= 0)
            {
                return false;
            }
            --Rounds;
        }
        FeedbackTime = Row->FeedbackSeconds;
        ++FeedbackCount;
        return true;
    }
    return false;
}

float UEchoArmsComponent::GetTargetQueryDistance() const
{
    const FEchoWeaponRow* Row = GetEquipment();
    return Row ? Row->TargetQueryDistance : 0.0f;
}

void UEchoArmsComponent::StartReload()
{
    const FEchoWeaponRow* Row = GetEquipment();
    if (!Row || !IsVisible() || ReloadState != 0 || Rounds >= Row->MagazineCapacity || Reserve <= 0)
    {
        return;
    }
    const bool bEmpty = Rounds == 0;
    if (bEmpty ? !Row->bEnableReloadEmpty : !Row->bEnableReloadWithRounds)
    {
        return;
    }
    UAnimSequence* Clip = (bEmpty ? Row->ReloadEmpty : Row->ReloadWithRounds).LoadSynchronous();
    if (!Clip || Clip->GetPlayLength() <= 0.0f || Clip->GetSkeleton() != GetSkeletalMeshAsset()->GetSkeleton())
    {
        return;
    }
    ReloadState = bEmpty ? 2 : 1;
    ReloadRemaining = Clip->GetPlayLength();
    FeedbackTime = FeedbackWeight = 0.0f;
    PlayAnimation(Clip, false);
}

void UEchoArmsComponent::EndReload(bool bTransfer)
{
    if (ReloadState == 0)
    {
        return;
    }
    if (bTransfer)
    {
        const int32 Needed = FMath::Max(0, GetEquipment()->MagazineCapacity - Rounds);
        const int32 Transfer = FMath::Min(Needed, Reserve);
        Rounds += Transfer;
        Reserve -= Transfer;
        ++CompletedReloads;
    }
    ReloadState = 0;
    ReloadRemaining = 0.0f;
    PlayAnimation(IdlePose, true);
}

float UEchoArmsComponent::GetCameraKick() const
{
    const FEchoWeaponRow* Row = GetEquipment();
    return Row ? Row->ViewKickDegrees * FeedbackWeight : 0.0f;
}

float UEchoArmsComponent::GetViewFov(float BaseFov) const
{
    const FEchoWeaponRow* Row = GetEquipment();
    return Row ? FMath::Lerp(BaseFov, Row->AimViewFov, AimFraction) : BaseFov;
}
