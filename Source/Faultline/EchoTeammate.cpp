#include "EchoTeammate.h"

#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Navigation/PathFollowingComponent.h"
#include "NavigationSystem.h"

AEchoTeammate::AEchoTeammate()
{
    Tags.Remove(TEXT("EchoEstateGuard"));
    Tags.Add(TEXT("EchoTeammate"));
    AIControllerClass = AAIController::StaticClass();
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
}

AEchoTeammate* AEchoTeammate::Join(UWorld& World, ACharacter& Leader, UEchoGuardSettings& Assets,
    UMaterialInterface& Uniform, int32 Slot)
{
    struct FOffset { float Forward; float Right; };
    static constexpr FOffset Offsets[] = {
        {-150.0f, -98.0f}, {-150.0f, 98.0f}, {-256.0f, 0.0f},
        {0.0f, -128.0f}, {0.0f, 128.0f}, {156.0f, 0.0f},
        {-120.0f, 0.0f}, {-200.0f, 0.0f}, {-325.0f, 0.0f}, {238.0f, 0.0f},
    };
    const FRotator Direction(0.0, Leader.GetActorRotation().Yaw, 0.0);
    const FVector Center = Leader.GetActorLocation();
    const FVector Feet = Center - FVector::UpVector * Leader.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const auto* Capsule = GetDefault<AEchoTeammate>()->GetCapsuleComponent();
    const FCollisionShape Shape = FCollisionShape::MakeCapsule(Capsule->GetUnscaledCapsuleRadius(), Capsule->GetUnscaledCapsuleHalfHeight());
    for (int32 Try = 0; Try < UE_ARRAY_COUNT(Offsets); ++Try)
    {
        const FOffset& Offset = Offsets[(Try + Slot) % UE_ARRAY_COUNT(Offsets)];
        const FVector Base = Feet + Direction.RotateVector(FVector(Offset.Forward, Offset.Right, 0.0));
        FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoTeammateStart), false, &Leader);
        FHitResult Floor;
        if (!World.LineTraceSingleByProfile(Floor, Base + FVector::UpVector * 50.0,
                Base - FVector::UpVector * 80.0, TEXT("Pawn"), Query) || Floor.ImpactNormal.Z < .70)
        {
            continue;
        }
        const FVector Start = Floor.ImpactPoint + FVector::UpVector * (Capsule->GetUnscaledCapsuleHalfHeight() + 3.0);
        if (World.OverlapBlockingTestByProfile(Start, FQuat::Identity, TEXT("Pawn"), Shape, Query) ||
            World.LineTraceTestByProfile(Center, Start, TEXT("Pawn"), Query))
        {
            continue;
        }
        bool bCrowded = false;
        for (TActorIterator<AEchoTeammate> It(&World); It; ++It)
        {
            if (FVector::DistSquared(It->GetActorLocation(), Start) < FMath::Square(78.0))
            {
                bCrowded = true;
                break;
            }
        }
        if (bCrowded)
        {
            continue;
        }
        const FTransform Pose(Direction, Start);
        AEchoTeammate* Mate = World.SpawnActorDeferred<AEchoTeammate>(StaticClass(), Pose,
            &Leader, nullptr, ESpawnActorCollisionHandlingMethod::DontSpawnIfColliding);
        if (Mate)
        {
            Mate->FormationSlot = Slot;
            Mate->Configure(&Assets, FEchoGuardRoute(), &Leader);
            Mate->GetMesh()->SetMaterial(0, &Uniform);
            Mate->FinishSpawning(Pose);
            return Mate;
        }
    }
    return nullptr;
}

void AEchoTeammate::Leave()
{
    if (AController* AI = GetController())
    {
        AI->Destroy();
    }
    Destroy();
}

void AEchoTeammate::SetFollowing(bool bFollow)
{
    bFollowing = bFollow;
    WatchYaw.Reset();
    FollowDelay = 0.0f;
    if (!bFollowing)
    {
        if (AAIController* AI = GetController<AAIController>())
        {
            AI->StopMovement();
        }
    }
}

bool AEchoTeammate::WaitAt(const FVector& FloorPoint, TOptional<float> LookYaw)
{
    AAIController* AI = GetController<AAIController>();
    if (!AI || AI->MoveToLocation(FloorPoint, 45.0f, false, true, false, false, nullptr, false) == EPathFollowingRequestResult::Failed)
    {
        return false;
    }
    bFollowing = false;
    WatchYaw = LookYaw;
    return true;
}

void AEchoTeammate::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!bFollowing)
    {
        const AAIController* AI = GetController<AAIController>();
        if (WatchYaw.IsSet() && AI && AI->GetMoveStatus() == EPathFollowingStatus::Idle)
        {
            const FRotator Facing(0.0, WatchYaw.GetValue(), 0.0);
            SetActorRotation(FMath::RInterpTo(GetActorRotation(), Facing, DeltaSeconds, 7.0f));
        }
        return;
    }
    FollowDelay -= DeltaSeconds;
    if (FollowDelay > 0.0f)
    {
        return;
    }
    FollowDelay = .35f;
    const APawn* Leader = GetPlayerWatched();
    AAIController* AI = GetController<AAIController>();
    const UNavigationSystemV1* Navigation = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
    if (!Leader || !AI || !Navigation)
    {
        return;
    }
    const float Side = FormationSlot == 0 ? -95.0f : FormationSlot == 1 ? 95.0f : 0.0f;
    const float Depth = FormationSlot == 2 ? -250.0f : -155.0f;
    const FRotator Direction(0.0, Leader->GetActorRotation().Yaw, 0.0);
    const FVector Target = Leader->GetActorLocation() + Direction.RotateVector(FVector(Depth, Side, -80.0));
    FNavLocation Goal;
    if (FVector::DistSquared(GetActorLocation(), Target) <= FMath::Square(125.0f))
    {
        return;
    }
    if (Navigation->ProjectPointToNavigation(Target, Goal, FVector(115.0, 115.0, 105.0)) &&
        AI->MoveToLocation(Goal.Location, 48.0f, false, true, false, false, nullptr, false) != EPathFollowingRequestResult::Failed)
    {
        return;
    }

    // The approach paths extend beyond the indoor navigation mesh. Travel
    // short, level sections only after checking that they are clear and walkable.
    const FVector Start = GetActorLocation();
    if (FMath::Abs(Target.Z - (Start.Z - 80.0)) > 45.0)
    {
        return;
    }
    const FVector Forward = (Target - Start).GetSafeNormal2D();
    const double Length = FMath::Min(180.0, FVector::Dist2D(Start, Target));
    const UCapsuleComponent* Capsule = GetCapsuleComponent();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoTeammateApproach), false, this);
    Query.AddIgnoredActor(Leader);
    UWorld* World = GetWorld();
    const FVector End = Start + Forward * Length;
    for (const double Fraction : {0.25, 0.5, 0.75, 1.0})
    {
        const FVector Probe = FMath::Lerp(Start, End, Fraction);
        const FVector ExpectedFloor = Probe - FVector::UpVector * Capsule->GetScaledCapsuleHalfHeight();
        FHitResult Floor;
        if (!World->LineTraceSingleByProfile(Floor, ExpectedFloor + FVector::UpVector * 22.0,
                ExpectedFloor - FVector::UpVector * 30.0, TEXT("Pawn"), Query) || Floor.ImpactNormal.Z < .70)
        {
            return;
        }
    }
    FHitResult Blocker;
    const FCollisionShape Shape = FCollisionShape::MakeCapsule(
        Capsule->GetScaledCapsuleRadius() - 2.0, Capsule->GetScaledCapsuleHalfHeight() - 4.0);
    if (!World->SweepSingleByProfile(Blocker, Start, End, FQuat::Identity, TEXT("Pawn"), Shape, Query))
    {
        AI->MoveToLocation(End, 36.0f, false, false, false, false, nullptr, false);
    }
}
