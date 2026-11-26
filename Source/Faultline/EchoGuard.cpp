#include "EchoGuard.h"
#include "EchoBriefing.h"
#include "EchoOperation.h"

#include "Animation/AnimSingleNodeInstance.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "NavigationSystem.h"
#include "Navigation/PathFollowingComponent.h"
#include "Perception/AIPerceptionComponent.h"
#include "Perception/AIPerceptionSystem.h"
#include "Perception/AISense_Hearing.h"
#include "Perception/AISense_Sight.h"
#include "Perception/AISenseConfig_Hearing.h"
#include "Perception/AISenseConfig_Sight.h"
#include "Rendering/SkeletalMeshRenderData.h"

AEchoEstateGuard::AEchoEstateGuard()
{
    PrimaryActorTick.bCanEverTick = true;
    AIControllerClass = AEchoGuardController::StaticClass();
    AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
    Tags.Add(TEXT("EchoEstateGuard"));
    GetCapsuleComponent()->InitCapsuleSize(32.0f, 86.0f);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
    GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GetMesh()->bReceivesDecals = false;
    GetMesh()->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPose;
    bUseControllerRotationYaw = false;
    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->RotationRate = FRotator(0.0f, 440.0f, 0.0f);
    GetCharacterMovement()->SetWalkableFloorAngle(46.0f);
    HeldView = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("GuardHeldView"));
    HeldView->SetupAttachment(GetMesh());
    HeldView->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    HeldView->SetCanEverAffectNavigation(false);
    HeldView->SetVisibility(false);
    ResponseLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("GuardResponseLight"));
    ResponseLight->SetupAttachment(GetRootComponent());
    ResponseLight->SetRelativeLocation(FVector(57.0, -7.0, 55.0));
    ResponseLight->SetMobility(EComponentMobility::Movable);
    ResponseLight->SetAttenuationRadius(190.0f);
    ResponseLight->SetIntensityUnits(ELightUnits::Lumens);
    ResponseLight->SetIntensity(1250.0f);
    ResponseLight->SetSpecularScale(.3f);
    ResponseLight->SetLightColor(FLinearColor(1.0f, .65f, .38f));
    ResponseLight->SetVisibility(false);
}

void AEchoEstateGuard::Configure(UEchoGuardSettings* Settings, const FEchoGuardRoute& WatchRoute, APawn* WatchPlayer)
{
    Data = Settings;
    Route = WatchRoute;
    PlayerWatched = WatchPlayer;
    WalkCycle = Data->Walk.Get();
    IdleCycle = Data->Idle.Get();
    GetMesh()->SetSkeletalMeshAsset(Data->Body.Get());
    GetMesh()->SetRelativeLocation(Data->BodyOffset);
    GetMesh()->SetRelativeRotation(FRotator(0.0f, Data->BodyHeading, 0.0f));
    GetCharacterMovement()->MaxWalkSpeed = Data->WalkSpeed;
    if (AIControllerClass == AEchoGuardController::StaticClass() && Data->Has(TEXT("fight")))
    {
        AlertCycle = Data->AlertAnimation.LoadSynchronous();
        HeldView->SetSkeletalMeshAsset(Data->HeldModel.LoadSynchronous());
        HeldView->SetLeaderPoseComponent(GetMesh());
    }
}

void AEchoEstateGuard::BeginPlay()
{
    Super::BeginPlay();
    if (IdleCycle)
    {
        GetMesh()->PlayAnimation(IdleCycle, true);
    }
}

void AEchoEstateGuard::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bDefeated)
    {
        if (FallProgress < 1.0f)
        {
            FallProgress = FMath::Min(1.0f, FallProgress + DeltaSeconds / .68f);
            const float Weight = FMath::SmoothStep(0.0f, 1.0f, FallProgress);
            USkeletalMeshComponent* Body = GetMesh();
            const FQuat Tip = FRotator(FallPitch * Weight, 0.0, 0.0).Quaternion();
            Body->SetRelativeLocationAndRotation(StandingMeshLocation, Tip * StandingMeshRotation);
            Body->UpdateBounds();
            const double FootOfMesh = Body->Bounds.Origin.Z - Body->Bounds.BoxExtent.Z;
            Body->AddWorldOffset(FVector::UpVector * Weight * (FloorZ - FootOfMesh));
            if (FallProgress >= 1.0f)
            {
                const FSkeletalMeshRenderData* Render = Body->GetSkeletalMeshRenderData();
                const FSkinWeightVertexBuffer* Weights = Body->GetSkinWeightBuffer(0);
                if (Render && !Render->LODRenderData.IsEmpty() && Weights && Weights->GetNeedsCPUAccess())
                {
                    const FSkeletalMeshLODRenderData& Lod = Render->LODRenderData[0];
                    if (Lod.GetNumVertices() > 0 && Lod.StaticVertexBuffers.PositionVertexBuffer.GetVertexData())
                    {
                        TArray<FMatrix44f> Matrices;
                        Body->CacheRefToLocalMatrices(Matrices);
                        TArray<FVector3f> Positions;
                        USkinnedMeshComponent::ComputeSkinnedPositions(Body, Positions, Matrices, Lod, *Weights);
                        double Lowest = TNumericLimits<double>::Max();
                        const FTransform ToWorld = Body->GetComponentTransform();
                        for (const FVector3f& Position : Positions)
                        {
                            Lowest = FMath::Min(Lowest, ToWorld.TransformPosition(FVector(Position)).Z);
                        }
                        if (!Positions.IsEmpty())
                        {
                            const double Adjust = FloorZ + .3 - Lowest;
                            Body->AddWorldOffset(FVector::UpVector * Adjust);
                            FallenContactGap = Lowest + Adjust - FloorZ;
                        }
                    }
                }
            }
        }
        return;
    }
    if (PulseRemaining > 0.0f)
    {
        PulseRemaining -= DeltaSeconds;
        if (PulseRemaining <= 0.0f)
        {
            ResponseLight->SetVisibility(false);
        }
    }
    if (bResponsePose)
    {
        return;
    }
    const bool bWalking = GetVelocity().SizeSquared2D() > FMath::Square(12.0f);
    if (bWalking == bWasWalking)
    {
        return;
    }
    bWasWalking = bWalking;
    if (UAnimationAsset* Clip = bWalking ? WalkCycle.Get() : IdleCycle.Get())
    {
        GetMesh()->PlayAnimation(Clip, true);
        if (bWalking && GetMesh()->GetSingleNodeInstance())
        {
            GetMesh()->GetSingleNodeInstance()->SetPlayRate(Data->WalkSpeed / FMath::Max(Data->WalkClipSpeed, 1.0f));
        }
    }
}

void AEchoEstateGuard::SetResponsePose(bool bRaised)
{
    if (bResponsePose != bRaised)
    {
        bResponsePose = bRaised;
        bWasWalking = false;
        HeldView->SetVisibility(bRaised);
        GetMesh()->PlayAnimation(bRaised ? AlertCycle.Get() : IdleCycle.Get(), true);
        if (!bRaised)
        {
            PulseRemaining = 0.0f;
            ResponseLight->SetVisibility(false);
        }
    }
}

void AEchoEstateGuard::ReceiveOperatorHit()
{
    if (bDefeated || !Data || !Data->Has(TEXT("defeat")))
    {
        return;
    }
    ++AcceptedHits;
    if (AcceptedHits >= FMath::Max(1, Data->HitsToDefeat))
    {
        const FVector Center = GetActorLocation();
        const FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoGuardFallFloor), false, this);
        FHitResult Floor;
        if (GetWorld()->LineTraceSingleByProfile(Floor, Center, Center - FVector::UpVector * 110.0, TEXT("Pawn"), Query))
        {
            FloorZ = Floor.ImpactPoint.Z;
        }
        else
        {
            FloorZ = Center.Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        }
        const FVector Chest = FVector(Center.X, Center.Y, FloorZ + 42.0);
        if (GetWorld()->LineTraceTestByProfile(Chest, Chest - GetActorForwardVector() * 165.0, TEXT("Pawn"), Query))
        {
            FallPitch = -FallPitch;
        }
        StandingMeshLocation = GetMesh()->GetRelativeLocation();
        StandingMeshRotation = GetMesh()->GetRelativeRotation().Quaternion();
        bDefeated = true;
        SetResponsePose(false);
        GetCharacterMovement()->DisableMovement();
        if (AAIController* GuardAI = GetController<AAIController>())
        {
            GuardAI->StopMovement();
            GuardAI->UnPossess();
            GuardAI->Destroy();
        }
        GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        GetMesh()->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    }
}

void AEchoEstateGuard::PulseResponse()
{
    ++ResponseCount;
    PulseRemaining = .075f;
    ResponseLight->SetVisibility(true);
}

bool AEchoEstateGuard::IsResponseReady() const
{
    return AlertCycle && HeldView && HeldView->GetSkeletalMeshAsset();
}

int32 AEchoEstateGuard::GetGuardMode() const
{
    const AEchoGuardController* AI = GetController<AEchoGuardController>();
    return AI ? static_cast<int32>(AI->ReadMode()) : -1;
}

int32 AEchoEstateGuard::GetPatrolStops() const
{
    const AEchoGuardController* AI = GetController<AEchoGuardController>();
    return AI ? AI->PatrolStops : 0;
}

int32 AEchoEstateGuard::GetSearchStops() const
{
    const AEchoGuardController* AI = GetController<AEchoGuardController>();
    return AI ? AI->SearchStops : 0;
}

int32 AEchoEstateGuard::GetHeardSteps() const
{
    const AEchoGuardController* AI = GetController<AEchoGuardController>();
    return AI ? AI->HeardSteps : 0;
}

bool AEchoEstateGuard::HasSeenPlayer() const
{
    const AEchoGuardController* AI = GetController<AEchoGuardController>();
    return AI && AI->bSawPlayer;
}

bool AEchoEstateGuard::SeesPlayer() const
{
    const AEchoGuardController* AI = GetController<AEchoGuardController>();
    return AI && AI->bSeesPlayer;
}

FVector AEchoEstateGuard::GetLastSignal() const
{
    const AEchoGuardController* AI = GetController<AEchoGuardController>();
    return AI ? AI->LastSignal : FVector::ZeroVector;
}

FName AEchoEstateGuard::GetLastHeardStep() const
{
    const AEchoGuardController* AI = GetController<AEchoGuardController>();
    return AI ? AI->LastHeardStep : NAME_None;
}

AEchoGuardController::AEchoGuardController()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickInterval = .10f;
    Senses = CreateDefaultSubobject<UAIPerceptionComponent>(TEXT("GuardSenses"));
    SetPerceptionComponent(*Senses);
}

void AEchoGuardController::OnPossess(APawn* InPawn)
{
    Super::OnPossess(InPawn);
    Guard = Cast<AEchoEstateGuard>(InPawn);
    if (!Guard.IsValid() || !Guard->GetSettings())
    {
        return;
    }
    const UEchoGuardSettings& Data = *Guard->GetSettings();
    if (Data.Has(TEXT("sight")))
    {
        UAISenseConfig_Sight* Sight = NewObject<UAISenseConfig_Sight>(this);
        Sight->SightRadius = Data.SightCm;
        Sight->LoseSightRadius = Data.SightCm + 75.0f;
        Sight->PeripheralVisionAngleDegrees = Data.SightAngle;
        Sight->DetectionByAffiliation.bDetectNeutrals = true;
        Sight->DetectionByAffiliation.bDetectEnemies = true;
        Sight->DetectionByAffiliation.bDetectFriendlies = true;
        Senses->ConfigureSense(*Sight);
        Senses->SetDominantSense(Sight->GetSenseImplementation());
    }
    if (Data.Has(TEXT("hearing")))
    {
        UAISenseConfig_Hearing* Hearing = NewObject<UAISenseConfig_Hearing>(this);
        Hearing->HearingRange = Data.HearingCm;
        Hearing->DetectionByAffiliation.bDetectNeutrals = true;
        Hearing->DetectionByAffiliation.bDetectEnemies = true;
        Hearing->DetectionByAffiliation.bDetectFriendlies = true;
        Senses->ConfigureSense(*Hearing);
    }
    Senses->OnTargetPerceptionUpdated.AddUniqueDynamic(this, &AEchoGuardController::SenseChanged);
    Senses->RequestStimuliListenerUpdate();
    if (Data.Has(TEXT("sight")) && Guard->GetPlayerWatched())
    {
        if (UAIPerceptionSystem* Perception = UAIPerceptionSystem::GetCurrent(GetWorld()))
        {
            Perception->RegisterSourceForSenseClass(UAISense_Sight::StaticClass(), *Guard->GetPlayerWatched());
        }
    }
    ResumeRoutine();
}

void AEchoGuardController::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Guard.IsValid())
    {
        return;
    }
    const float Now = GetWorld()->GetTimeSeconds();
    UpdateFight(Now, DeltaSeconds);
    if (!Guard.IsValid())
    {
        return;
    }
    if (Mode == EMode::Patrol)
    {
        ManageRoute(Now);
    }
    else if (Mode == EMode::Post)
    {
        ReturnToPost(Now);
    }
    else if (Mode == EMode::Investigate || Mode == EMode::Search)
    {
        ManageResponse(Now);
    }
}

void AEchoGuardController::UpdateFight(float Now, float DeltaSeconds)
{
    if (!Guard->IsResponseReady())
    {
        return;
    }
    APawn* Player = Guard->GetPlayerWatched();
    const AEchoBriefingController* Controller = Player ? Player->GetController<AEchoBriefingController>() : nullptr;
    const UEchoOperationComponent* Operation = Controller ? Controller->GetEchoOperation() : nullptr;
    if (!Operation || !Operation->IsActive())
    {
        Guard->SetResponsePose(false);
        return;
    }
    const UEchoGuardSettings& Settings = *Guard->GetSettings();
    const FVector From = Guard->GetActorLocation() + FVector::UpVector * 63.0;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoGuardResponse), true, Guard.Get());
    Query.AddIgnoredActor(Player);
    if (!bSeesPlayer || GetWorld()->LineTraceTestByChannel(From, Player->GetActorLocation(), ECC_Visibility, Query))
    {
        Guard->SetResponsePose(false);
        NextResponse = 0.0f;
        return;
    }
    FRotator Facing = (Player->GetActorLocation() - Guard->GetActorLocation()).Rotation();
    Facing.Pitch = Facing.Roll = 0.0f;
    Guard->SetActorRotation(FMath::RInterpTo(Guard->GetActorRotation(), Facing, DeltaSeconds, 10.0f));
    if (!Guard->HasRaisedProp())
    {
        Guard->SetResponsePose(true);
        NextResponse = Now + Settings.NoticeSeconds;
    }
    if (Now >= NextResponse)
    {
        Guard->PulseResponse();
        NextResponse = Now + Settings.ResponseInterval;
        UGameplayStatics::ApplyDamage(Player, Settings.GuardGameDamage, this, Guard.Get(), nullptr);
    }
}

void AEchoGuardController::SenseChanged(AActor* Actor, FAIStimulus Stimulus)
{
    if (!Guard.IsValid() || !IsValid(Actor) || Actor != Guard->GetPlayerWatched())
    {
        return;
    }
    const UEchoGuardSettings& Data = *Guard->GetSettings();
    if (Stimulus.Type == UAISense::GetSenseID<UAISense_Sight>())
    {
        const bool bPreviouslySeen = bSeesPlayer;
        bSeesPlayer = Stimulus.WasSuccessfullySensed();
        if (bSeesPlayer)
        {
            bSawPlayer = true;
            LastSignal = Stimulus.StimulusLocation;
            StopMovement();
            SetFocus(Actor, EAIFocusPriority::Gameplay);
            Mode = EMode::Alert;
        }
        else if (bPreviouslySeen)
        {
            ClearFocus(EAIFocusPriority::Gameplay);
            if (Data.Has(TEXT("search")))
            {
                const FVector LastSeen = FAISystem::IsValidLocation(Stimulus.StimulusLocation) ? Stimulus.StimulusLocation : LastSignal;
                BeginResponse(EMode::Search, LastSeen, Data.SearchSeconds);
            }
            else
            {
                ResumeRoutine();
            }
        }
    }
    else if (Stimulus.Type == UAISense::GetSenseID<UAISense_Hearing>()
        && Stimulus.WasSuccessfullySensed() && Stimulus.Strength >= Data.HearThreshold
        && (Stimulus.Tag == TEXT("Echo.Step") || Stimulus.Tag == TEXT("Echo.Step.Wood")))
    {
        ++HeardSteps;
        LastHeardStep = Stimulus.Tag;
        if (!bSeesPlayer && Mode != EMode::Search)
        {
            LastSignal = Stimulus.StimulusLocation;
            if (Data.Has(TEXT("curious")))
            {
                BeginResponse(EMode::Investigate, LastSignal, Data.InvestigateSeconds);
            }
        }
    }
}

void AEchoGuardController::ManageRoute(float Now)
{
    const FEchoGuardRoute& Route = Guard->GetRoute();
    if (bHasTarget && Arrived())
    {
        ++PatrolStops;
        RouteIndex = (RouteIndex + 1) % Route.Points.Num();
        bHasTarget = false;
        NextAction = Now + Guard->GetSettings()->WaypointPause;
    }
    if (Now >= NextAction && (!bHasTarget || GetMoveStatus() == EPathFollowingStatus::Idle))
    {
        bHasTarget = MoveToPoint(Route.Points[RouteIndex]);
        NextAction = Now + .35f;
    }
}

void AEchoGuardController::ReturnToPost(float Now)
{
    const FVector& Post = Guard->GetRoute().Points[0];
    if (FVector::DistSquaredXY(Post, Guard->GetActorLocation()) <= FMath::Square(Guard->GetSettings()->AcceptanceRadius))
    {
        if (bHasTarget)
        {
            StopMovement();
            bHasTarget = false;
            Guard->SetActorRotation(FRotator(0.0, Guard->GetRoute().InitialHeading, 0.0));
        }
        return;
    }
    if (Now >= NextAction && (!bHasTarget || GetMoveStatus() == EPathFollowingStatus::Idle))
    {
        bHasTarget = MoveToPoint(Post);
        NextAction = Now + .35f;
    }
}

void AEchoGuardController::ManageResponse(float Now)
{
    if (Now >= ResponseEnd)
    {
        ResumeRoutine();
        return;
    }
    if (bHasTarget && Arrived())
    {
        if (Mode == EMode::Search)
        {
            ++SearchStops;
        }
        ++ResponseIndex;
        bHasTarget = false;
        NextAction = Now + Guard->GetSettings()->WaypointPause;
    }
    if (ResponsePoints.IsValidIndex(ResponseIndex) && Now >= NextAction
        && (!bHasTarget || GetMoveStatus() == EPathFollowingStatus::Idle))
    {
        bHasTarget = MoveToPoint(ResponsePoints[ResponseIndex]);
        if (!bHasTarget)
        {
            ++ResponseIndex;
        }
        NextAction = Now + .35f;
    }
}

void AEchoGuardController::ResumeRoutine()
{
    StopMovement();
    ClearFocus(EAIFocusPriority::Gameplay);
    Mode = Guard->GetRoute().bPost ? EMode::Post : EMode::Patrol;
    RouteIndex = 1;
    bHasTarget = false;
    NextAction = GetWorld()->GetTimeSeconds();
}

void AEchoGuardController::BeginResponse(EMode Response, const FVector& Around, float Duration)
{
    StopMovement();
    Mode = Response;
    LastSignal = Around;
    NextAction = GetWorld()->GetTimeSeconds();
    ResponseEnd = NextAction + Duration;
    ResponseIndex = 0;
    bHasTarget = false;
    ResponsePoints.Reset();
    ResponsePoints.Add(Around);
    if (Response == EMode::Search)
    {
        for (const FVector& Offset : Guard->GetSettings()->SearchOffsets)
        {
            ResponsePoints.Add(Around + Offset);
        }
    }
}

bool AEchoGuardController::MoveToPoint(const FVector& Goal)
{
    const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
    FNavLocation Projected;
    if (!Nav || !Nav->ProjectPointToNavigation(Goal, Projected, FVector(90.0f, 90.0f, 155.0f)))
    {
        return false;
    }
    ActiveTarget = Projected.Location;
    const bool bAllowPartial = Mode == EMode::Investigate;
    return MoveToLocation(ActiveTarget, Guard->GetSettings()->AcceptanceRadius, false, true, false, false, nullptr, bAllowPartial)
        != EPathFollowingRequestResult::Failed;
}

bool AEchoGuardController::Arrived() const
{
    return FVector::DistSquaredXY(ActiveTarget, Guard->GetActorLocation())
        <= FMath::Square(Guard->GetSettings()->AcceptanceRadius + 5.0f);
}

UEchoGuardSettings* UEchoEstateWatch::Resolve()
{
    if (!Settings)
    {
#if WITH_EDITOR
        if (GetWorld()->WorldType == EWorldType::PIE && FParse::Param(FCommandLine::Get(), TEXT("EchoGuardRouteTest")))
        {
            Settings = LoadObject<UEchoGuardSettings>(nullptr,
                TEXT("/Game/_AutoTest/DA_EchoGuardRouteTest.DA_EchoGuardRouteTest"), nullptr, LOAD_NoWarn);
            return Settings;
        }
#endif
        Settings = LoadObject<UEchoGuardSettings>(nullptr,
            TEXT("/Game/EchoProtocol/Game/DA_EchoGuardSettings.DA_EchoGuardSettings"), nullptr, LOAD_NoWarn);
    }
    return Settings;
}

void UEchoEstateWatch::BeginWatch(APawn* Player)
{
    ClearGuards();
    Operator = Player;
    UEchoGuardSettings* Data = Resolve();
    if (!Data || !Player || !Data->Has(TEXT("patrol")))
    {
        return;
    }
    bool bRouteTest = false;
#if WITH_EDITOR
    bRouteTest = Data->GetOutermost()->GetName() == TEXT("/Game/_AutoTest/DA_EchoGuardRouteTest")
        && GetWorld()->WorldType == EWorldType::PIE && FParse::Param(FCommandLine::Get(), TEXT("EchoGuardRouteTest"));
#endif
    if (!bRouteTest && (!Data->Body.LoadSynchronous() || !Data->Walk.LoadSynchronous() || !Data->Idle.LoadSynchronous()))
    {
        return;
    }
    for (const FEchoGuardRoute& Route : Data->Routes)
    {
        if (Route.Points.Num() < (Route.bPost ? 1 : 2) || (Route.bPost && !Data->Has(TEXT("post"))))
        {
            continue;
        }
        const FTransform Start(FRotator(0.0, Route.InitialHeading, 0.0), Route.Points[0] + FVector(0.0, 0.0, 89.0));
        AEchoEstateGuard* Guard = GetWorld()->SpawnActorDeferred<AEchoEstateGuard>(
            AEchoEstateGuard::StaticClass(), Start, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::DontSpawnIfColliding);
        if (Guard)
        {
            Guard->Configure(Data, Route, Player);
            Guard->FinishSpawning(Start);
            Guards.Add(Guard);
        }
    }
}

void UEchoEstateWatch::EndWatch(const APawn* Player)
{
    if (Operator.Get() == Player)
    {
        ClearGuards();
    }
}

FName UEchoEstateWatch::StepName(const APawn* Player, float& Volume)
{
    if (Operator.Get() == Player && Resolve() && Settings->Has(TEXT("hearing")))
    {
        const FVector Start = Player->GetActorLocation();
        FHitResult Hit;
        FCollisionQueryParams Params(SCENE_QUERY_STAT(EchoFootstepSurface), false, Player);
        if (GetWorld()->LineTraceSingleByChannel(Hit, Start, Start - FVector(0.0, 0.0, 130.0), ECC_Visibility, Params))
        {
            const AActor* Surface = Hit.GetActor();
            for (FName WoodTag : Settings->WoodFloorTags)
            {
                if (Surface && Surface->ActorHasTag(WoodTag))
                {
                    Volume *= Settings->WoodStepFactor;
                    return TEXT("Echo.Step.Wood");
                }
            }
        }
    }
    return TEXT("Echo.Step");
}

void UEchoEstateWatch::Deinitialize()
{
    ClearGuards();
    Super::Deinitialize();
}

void UEchoEstateWatch::ClearGuards()
{
    for (const TWeakObjectPtr<AEchoEstateGuard>& Guard : Guards)
    {
        if (Guard.IsValid())
        {
            if (AController* AI = Guard->GetController())
            {
                AI->Destroy();
            }
            Guard->Destroy();
        }
    }
    Guards.Reset();
    Operator.Reset();
}
