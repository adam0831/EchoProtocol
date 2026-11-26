#include "EchoAmbientAdventurer.h"
#include "AIController.h"
#include "Animation/AnimationAsset.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Navigation/PathFollowingComponent.h"

AEchoAmbientAdventurer::AEchoAmbientAdventurer()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(65.f, 75.f);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
    GetCapsuleComponent()->SetCanEverAffectNavigation(false);
    GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GetMesh()->SetRelativeLocation(FVector(0,0,-75));
    GetMesh()->SetRelativeRotation(FRotator(0,-90,0));
    bUseControllerRotationYaw = false;
    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->RotationRate = FRotator(0,150,0);
    GetCharacterMovement()->MaxWalkSpeed = 66.f;
    GetCharacterMovement()->MaxAcceleration = 180.f;
    GetCharacterMovement()->BrakingDecelerationWalking = 180.f;
    GetCharacterMovement()->GravityScale = 1.f;
    AIControllerClass = AAIController::StaticClass();
    AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
}

void AEchoAmbientAdventurer::BeginPlay()
{
    Super::BeginPlay();
    if (IdleAnimation) GetMesh()->PlayAnimation(IdleAnimation,true);
    NextChoice = GetWorld()->GetTimeSeconds() + 0.5f;
}

void AEchoAmbientAdventurer::ChooseDestination()
{
    AAIController* AI = Cast<AAIController>(GetController());
    if (!AI || WanderPoints.IsEmpty()) return;
    for (int32 Try = 0; Try < WanderPoints.Num(); ++Try)
    {
        const int32 Index = (FMath::RandRange(0,WanderPoints.Num()-1)+Try)%WanderPoints.Num();
        if (Index == LastDestination || FVector::Dist2D(GetActorLocation(),WanderPoints[Index]) < 100.f) continue;
        const auto Result = AI->MoveToLocation(WanderPoints[Index],25.f,false,true,false,false,nullptr,false);
        if (Result == EPathFollowingRequestResult::RequestSuccessful)
        {
            Destination = WanderPoints[Index];
            LastDestination = Index;
            bHasDestination = true;
            NextChoice = GetWorld()->GetTimeSeconds() + 15.f;
            return;
        }
    }
    NextChoice = GetWorld()->GetTimeSeconds() + 1.f;
}

void AEchoAmbientAdventurer::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    const float Now = GetWorld()->GetTimeSeconds();
    if (bHasDestination && FVector::Dist2D(GetActorLocation(),Destination) < 40.f)
    {
        ++Arrivals;
        bHasDestination = false;
        NextChoice = Now + FMath::FRandRange(0.8f,2.f);
    }
    if (Now >= NextChoice) ChooseDestination();
    const bool bMoving = GetVelocity().SizeSquared2D() > 25.f;
    if (bWalking != bMoving)
    {
        bWalking = bMoving;
        if (UAnimationAsset* Animation = bWalking ? WalkAnimation.Get() : IdleAnimation.Get()) GetMesh()->PlayAnimation(Animation,true);
    }
}
