#include "FaultlineSquad.h"

#include "AIController.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/Character.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "MissionDirector.h"
#include "Navigation/PathFollowingComponent.h"
#include "NavigationSystem.h"
#include "UObject/StructOnScope.h"
#include "UObject/UnrealType.h"

namespace
{
bool CanSee(const AActor& Observer, const AActor& Enemy)
{
    FVector Eye;
    FRotator View;
    Observer.GetActorEyesViewPoint(Eye, View);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(SquadSight), false, &Observer);
    FHitResult Hit;
    return !Observer.GetWorld()->LineTraceSingleByChannel(
        Hit, Eye, Enemy.GetActorLocation(), ECC_Visibility, Query) || Hit.GetActor() == &Enemy;
}

void StopFire(AActor& Ally)
{
    if (UFunction* Stop = Ally.FindFunction(TEXT("Stop Shooting")))
    {
        Ally.ProcessEvent(Stop, nullptr);
    }
}

bool StartFire(AActor& Ally, AActor& Target)
{
    UFunction* Start = Ally.FindFunction(TEXT("Start Shooting"));
    if (!Start)
    {
        return false;
    }
    FStructOnScope Args(Start);
    for (TFieldIterator<FObjectPropertyBase> It(Start); It; ++It)
    {
        if (It->HasAnyPropertyFlags(CPF_Parm) && Target.IsA(It->PropertyClass))
        {
            It->SetObjectPropertyValue_InContainer(Args.GetStructMemory(), &Target);
            Ally.ProcessEvent(Start, Args.GetStructMemory());
            return true;
        }
    }
    return false;
}

bool FindCover(const APawn& Ally, const AActor& Enemy, const FVector& Anchor,
    const TArray<TObjectPtr<AActor>>& Covers, const FVector& Reserved, FVector& Result)
{
    auto* Nav = UNavigationSystemV1::GetCurrent(Ally.GetWorld());
    if (!Nav)
    {
        return false;
    }
    double BestScore = TNumericLimits<double>::Max();
    for (const AActor* Cover : Covers)
    {
        if (!IsValid(Cover))
        {
            continue;
        }
        FVector Center, Extent;
        Cover->GetActorBounds(true, Center, Extent);
        const FVector Away = (Center - Enemy.GetActorLocation()).GetSafeNormal2D();
        const FVector Side = FVector::CrossProduct(FVector::UpVector, Away);
        const double Depth = FMath::Abs(Away.X) * Extent.X + FMath::Abs(Away.Y) * Extent.Y;
        for (const float Offset : {0.f, 80.f, -80.f})
        {
            FNavLocation Candidate;
            if (!Nav->ProjectPointToNavigation(Center + Away * (Depth + 65.) + Side * Offset,
                Candidate, FVector(70, 70, 200)))
            {
                continue;
            }
            if (FVector::DistSquared2D(Candidate.Location, Anchor) > FMath::Square(850.)
                || FVector::DistSquared2D(Candidate.Location, Reserved) < FMath::Square(150.))
            {
                continue;
            }
            FHitResult Hit;
            FCollisionQueryParams Query(SCENE_QUERY_STAT(SquadCover), false, &Enemy);
            Query.AddIgnoredActor(&Ally);
            if (!Ally.GetWorld()->LineTraceSingleByChannel(Hit, Enemy.GetActorLocation() + FVector(0,0,40),
                Candidate.Location + FVector(0,0,100), ECC_Visibility, Query) || Hit.GetActor() != Cover)
            {
                continue;
            }
            const double Score = FVector::DistSquared2D(Ally.GetActorLocation(), Candidate.Location);
            if (Score < BestScore)
            {
                BestScore = Score;
                Result = Candidate.Location;
            }
        }
    }
    return BestScore < TNumericLimits<double>::Max();
}
}

int32 FFaultlineSquad::AliveCount(const AMissionDirector& Mission) const
{
    int32 Count = 0;
    for (const AActor* Ally : Mission.Allies)
    {
        Count += AMissionDirector::IsCombatantAlive(Ally) ? 1 : 0;
    }
    return Count;
}

void FFaultlineSquad::Tick(AMissionDirector& Mission, APlayerController& Player, float DeltaSeconds)
{
    APawn* Leader = Player.GetPawn();
    if (AMissionDirector::IsCombatantAlive(Leader))
    {
        if (Player.WasInputKeyJustPressed(EKeys::H) && !bHold)
        {
            bHold = true;
            UpdateIn = 0.f;
            for (int32 I = 0; I < FMath::Min(Mission.Allies.Num(), 2); ++I)
            {
                if (IsValid(Mission.Allies[I]))
                {
                    Members[I].Anchor = Mission.Allies[I]->GetActorLocation();
                }
            }
            UE_LOG(LogTemp, Display, TEXT("[Squad] Hold position"));
        }
        if (Player.WasInputKeyJustPressed(EKeys::G) && bHold)
        {
            bHold = false;
            UpdateIn = 0.f;
            UE_LOG(LogTemp, Display, TEXT("[Squad] Regroup"));
        }
    }
    // Keep walking input continuous when a clear stretch has no navigation tile.
    for (int32 I = 0; I < FMath::Min(Mission.Allies.Num(), 2); ++I)
    {
        FMember& Member = Members[I];
        auto* Ally = Cast<ACharacter>(Mission.Allies[I]);
        if (!Member.bDirectMove || !AMissionDirector::IsCombatantAlive(Ally))
        {
            continue;
        }
        const FVector Location = Ally->GetActorLocation();
        const FVector Direction = (Member.Destination - Location).GetSafeNormal2D();
        FCollisionQueryParams Query(SCENE_QUERY_STAT(SquadGround), false, Ally);
        if (FVector::DistSquared2D(Location, Member.Destination) <= FMath::Square(125.)
            || !Ally->GetCharacterMovement()->IsMovingOnGround())
        {
            continue;
        }
        const float Radius = Ally->GetCapsuleComponent()->GetScaledCapsuleRadius();
        const float HalfHeight = Ally->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        const FCollisionShape Body = FCollisionShape::MakeCapsule(Radius, HalfHeight - 15.f);
        for (const float Angle : {0.f, 45.f, -45.f, 80.f, -80.f, 110.f, -110.f})
        {
            const FVector Step = Direction.RotateAngleAxis(Angle, FVector::UpVector);
            const FVector Probe = Location + Step * 95.;
            FHitResult Ground;
            if (!Ally->GetWorld()->SweepTestByChannel(Location + FVector(0,0,12), Probe + FVector(0,0,12),
                FQuat::Identity, ECC_Pawn, Body, Query)
                && Ally->GetWorld()->LineTraceSingleByChannel(Ground, Probe, Probe - FVector(0,0,170), ECC_WorldStatic, Query)
                && Ally->GetCharacterMovement()->IsWalkable(Ground))
            {
                Ally->AddMovementInput(Step, 1.f, true);
                break;
            }
        }
    }
    UpdateIn -= DeltaSeconds;
    if (UpdateIn > 0.f)
    {
        return;
    }
    UpdateIn = 0.2f;
    CombatTime += 0.2f;

    for (int32 I = 0; I < FMath::Min(Mission.Allies.Num(), 2); ++I)
    {
        auto* Ally = Cast<APawn>(Mission.Allies[I]);
        if (!AMissionDirector::IsCombatantAlive(Ally))
        {
            continue;
        }
        auto* Controller = Cast<AAIController>(Ally->GetController());
        if (!Controller)
        {
            continue;
        }
        FMember& Member = Members[I];
        AActor* Threat = nullptr;
        double ThreatDistance = FMath::Square(2600.);
        for (AActor* Enemy : Mission.Enemies)
        {
            if (AMissionDirector::IsCombatantAlive(Enemy))
            {
                const double Distance = FVector::DistSquared(Ally->GetActorLocation(), Enemy->GetActorLocation());
                if (Distance < ThreatDistance)
                {
                    Threat = Enemy;
                    ThreatDistance = Distance;
                }
            }
        }
        const FVector Formation = IsValid(Leader)
            ? Leader->GetActorLocation() - Leader->GetActorForwardVector() * 280.
                + Leader->GetActorRightVector() * (I == 0 ? -220. : 220.)
            : Ally->GetActorLocation();
        const FVector Anchor = bHold ? Member.Anchor : Formation;
        const bool bNearFormation = FVector::DistSquared2D(Ally->GetActorLocation(), Anchor) < FMath::Square(900.);
        const bool bEngage = Threat && (bHold || bNearFormation);
        const bool bCovering = (FMath::FloorToInt(CombatTime / 3.f) % 2 == I) || AliveCount(Mission) == 1;
        FVector Destination = Anchor;
        bool bCoverMove = false;
        if (bEngage && !bCovering)
        {
            const FMember& Other = Members[1 - I];
            const FVector Reserved = Other.bMoving ? Other.Destination
                : Mission.Allies.IsValidIndex(1 - I) && IsValid(Mission.Allies[1 - I]) ? Mission.Allies[1 - I]->GetActorLocation() : FVector(1.e6);
            bCoverMove = FindCover(*Ally, *Threat, Anchor, Mission.Covers, Reserved, Destination);
        }
        if (bEngage && bCovering && !bHold)
        {
            Destination = Ally->GetActorLocation();
            if (!CanSee(*Ally, *Threat))
            {
                const FVector Side = FVector::CrossProduct(FVector::UpVector,
                    (Threat->GetActorLocation() - Destination).GetSafeNormal2D());
                if (auto* Nav = UNavigationSystemV1::GetCurrent(Ally->GetWorld()))
            {
                FNavLocation Projected;
                if (Nav->ProjectPointToNavigation(Destination, Projected, FVector(350, 350, 400)))
                {
                    Destination = Projected.Location;
                }
            }
            if (!Member.bMoving || FVector::DistSquared2D(Member.Destination, Destination) < FMath::Square(125.))
                {
                    Destination += Side * (I == 0 ? -230. : 230.);
                }
                else
                {
                    Destination = Member.Destination;
                }
            }
        }
        if (FVector::DistSquared2D(Ally->GetActorLocation(), Destination) > FMath::Square(125.))
        {
            if (auto* Nav = UNavigationSystemV1::GetCurrent(Ally->GetWorld()))
            {
                FNavLocation Projected;
                if (Nav->ProjectPointToNavigation(Destination, Projected, FVector(350, 350, 400)))
                {
                    Destination = Projected.Location;
                }
            }
            if (!Member.bMoving || FVector::DistSquared2D(Member.Destination, Destination) > FMath::Square(100.)
                || Controller->GetMoveStatus() == EPathFollowingStatus::Idle)
            {
                Member.bMoving = Controller->MoveToLocation(Destination, 85.f, false, true, true) == EPathFollowingRequestResult::RequestSuccessful;
                Member.Destination = Destination;
                Member.bDirectMove = !Member.bMoving && !bEngage && !bHold;
                if (!bEngage && !bHold && FMath::IsNearlyZero(FMath::Fmod(CombatTime, 2.f), 0.15f))
                {
                    UE_LOG(LogTemp, Display, TEXT("[Squad] Follow path %d from %s to %s, accepted=%d"),
                        I + 1, *Ally->GetActorLocation().ToString(), *Destination.ToString(), Member.bMoving);
                }
                if (Member.bMoving && bCoverMove)
                {
                    ++CoverOrders;
                    UE_LOG(LogTemp, Display, TEXT("[Squad] Ally %d moving to cover"), I + 1);
                }
            }
        }
        else if (Member.bMoving || Member.bDirectMove)
        {
            Controller->StopMovement();
            Member.bMoving = false;
            Member.bDirectMove = false;
        }

        AActor* FireTarget = bEngage && bCovering && !Member.bMoving && CanSee(*Ally, *Threat) ? Threat : nullptr;
        if (Member.Target.Get() != FireTarget || (!FireTarget && Member.Target.IsStale()))
        {
            StopFire(*Ally);
            Controller->ClearFocus(EAIFocusPriority::Gameplay);
            Member.Target.Reset();
            if (FireTarget)
            {
                Controller->SetFocus(FireTarget);
                if (StartFire(*Ally, *FireTarget))
                {
                    Member.Target = FireTarget;
                    ++FireOrders;
                    RoleMask |= 1 << I;
                    UE_LOG(LogTemp, Display, TEXT("[Squad] Ally %d covering"), I + 1);
                }
            }
        }
    }
}






