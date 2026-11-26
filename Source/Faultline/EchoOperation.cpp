#include "EchoOperation.h"

#include "EchoGuard.h"
#include "EchoTeammate.h"
#include "EchoTraversal.h"
#include "Components/CapsuleComponent.h"
#include "Components/LightComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/Light.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "NavigationSystem.h"
#include "Perception/AISense_Hearing.h"

UEchoOperationComponent::UEchoOperationComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
}

void UEchoOperationComponent::BeginPlay()
{
    Super::BeginPlay();
    Data = LoadObject<UEchoOperationData>(nullptr, TEXT("/Game/EchoProtocol/Game/DA_EchoOperation.DA_EchoOperation"));
}

void UEchoOperationComponent::EndPlay(const EEndPlayReason::Type Reason)
{
    Reset();
    Super::EndPlay(Reason);
}

bool UEchoOperationComponent::HasFeature(FName Name) const
{
    return Data && Data->Features.Contains(Name);
}

AEchoTraversalCharacter* UEchoOperationComponent::GetOperator() const
{
    return Cast<AEchoTraversalCharacter>(CastChecked<APlayerController>(GetOwner())->GetPawn());
}

AActor* UEchoOperationComponent::FindHook(FName Code) const
{
    return FindTagged(FName(*FString::Printf(TEXT("MansionMissionPoint.%s"), *Code.ToString())));
}

AActor* UEchoOperationComponent::FindTagged(FName Tag) const
{
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (It->ActorHasTag(Tag))
        {
            return *It;
        }
    }
    return nullptr;
}

FVector UEchoOperationComponent::GetExitLocation() const
{
    if (Exit == TEXT("Lift"))
    {
        for (TActorIterator<AEchoLadder> It(GetWorld()); It; ++It)
        {
            if (It->ActorHasTag(TEXT("MansionLiftTraversal")))
            {
                return It->LowerLanding;
            }
        }
    }
    if (const AActor* Hook = FindHook(Exit))
    {
        return Hook->GetActorLocation();
    }
    return FVector::ZeroVector;
}

bool UEchoOperationComponent::Start(FName InitialEntry, int32 InitialArmor, int32 InitialSquad)
{
    if (!HasFeature(TEXT("attack")) || !GetOperator())
    {
        return false;
    }
    Reset();
    if (HasFeature(TEXT("squad")) && !SpawnSquad(FMath::Clamp(InitialSquad, 0, 3), *GetOperator()))
    {
        return false;
    }
    Entry = InitialEntry;
    Exit = TEXT("X1");
    const FName InitialObjective = Entry == TEXT("E3") ? FName(TEXT("O2")) : Entry == TEXT("E2") ? FName(TEXT("O3")) : FName(TEXT("O1"));
    SetObjective(InitialObjective, FindHook(InitialObjective));
    Armor = HasFeature(TEXT("armor")) ? FMath::Clamp(InitialArmor, 0, 2) : 0;
    Health = Data->MaximumHealth;
    Phase = EPhase::Recover;
    GetWorld()->GetSubsystem<UEchoEstateWatch>()->BeginWatch(GetOperator());
    return true;
}

int32 UEchoOperationComponent::GetSquadCount() const
{
    int32 Count = 0;
    for (const TWeakObjectPtr<AEchoTeammate>& Mate : Squad)
    {
        Count += Mate.IsValid();
    }
    return Count;
}

void UEchoOperationComponent::ToggleSquadFollow()
{
    if (!HasFeature(TEXT("follow")) || !IsActive() || GetSquadCount() == 0)
    {
        return;
    }
    bSquadFollowing = WaitingMate.IsValid() || !bSquadFollowing;
    WaitingMate.Reset();
    WaitLocation = FVector::ZeroVector;
    for (const TWeakObjectPtr<AEchoTeammate>& Mate : Squad)
    {
        if (Mate.IsValid())
        {
            Mate->SetFollowing(bSquadFollowing);
        }
    }
}

AActor* UEchoOperationComponent::GetWaitingTeammate() const
{
    return WaitingMate.Get();
}

void UEchoOperationComponent::OrderOneToWait(bool bWatchDirection)
{
    const AEchoTraversalCharacter* Operator = GetOperator();
    const AController* Controller = Operator ? Operator->GetController() : nullptr;
    const UNavigationSystemV1* Navigation = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
    if (!Controller || !Navigation || !IsActive() || !HasFeature(bWatchDirection ? TEXT("watch") : TEXT("wait")) || GetSquadCount() == 0)
    {
        return;
    }
    FVector Eye;
    FRotator View;
    Controller->GetPlayerViewPoint(Eye, View);
    FHitResult Floor;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoWaitOrder), true, Operator);
    if (!GetWorld()->LineTraceSingleByChannel(Floor, Eye, Eye + View.Vector() * 680.0, ECC_Visibility, Query) ||
        Floor.ImpactNormal.Z < .70)
    {
        return;
    }
    FNavLocation Point;
    if (!Navigation->ProjectPointToNavigation(Floor.ImpactPoint, Point, FVector(45.0, 45.0, 36.0)))
    {
        return;
    }
    const TOptional<float> WatchYaw = bWatchDirection ? TOptional<float>(static_cast<float>(View.Yaw)) : TOptional<float>();
    if (WaitingMate.IsValid() && WaitingMate->WaitAt(Point.Location, WatchYaw))
    {
        WaitLocation = Point.Location;
        return;
    }
    for (const TWeakObjectPtr<AEchoTeammate>& Mate : Squad)
    {
        if (Mate.IsValid() && Mate != WaitingMate && Mate->WaitAt(Point.Location, WatchYaw))
        {
            if (WaitingMate.IsValid())
            {
                WaitingMate->SetFollowing(bSquadFollowing);
            }
            WaitingMate = Mate;
            WaitLocation = Point.Location;
            return;
        }
    }
}

bool UEchoOperationComponent::SpawnSquad(int32 Count, AEchoTraversalCharacter& Operator)
{
    if (Count == 0)
    {
        return true;
    }
    UEchoGuardSettings* Assets = LoadObject<UEchoGuardSettings>(nullptr,
        TEXT("/Game/EchoProtocol/Game/DA_EchoGuardSettings.DA_EchoGuardSettings"));
    UMaterialInterface* Uniform = LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Assets/Sketchfab/EstateGuard/MI_EstateTeammate.MI_EstateTeammate"));
    if (!Assets || !Assets->Body.LoadSynchronous() || !Assets->Walk.LoadSynchronous() ||
        !Assets->Idle.LoadSynchronous() || !Uniform)
    {
        return false;
    }
    for (int32 Index = 0; Index < Count; ++Index)
    {
        AEchoTeammate* Mate = AEchoTeammate::Join(*GetWorld(), Operator, *Assets, *Uniform, Index);
        if (!Mate)
        {
            ClearSquad();
            return false;
        }
        Squad.Add(Mate);
    }
    return true;
}

void UEchoOperationComponent::ClearSquad()
{
    for (const TWeakObjectPtr<AEchoTeammate>& Mate : Squad)
    {
        if (Mate.IsValid())
        {
            Mate->Leave();
        }
    }
    Squad.Reset();
    WaitingMate.Reset();
    WaitLocation = FVector::ZeroVector;
    bSquadFollowing = true;
}

void UEchoOperationComponent::SetObjective(FName Code, AActor* Item)
{
    ObjectiveCode = Code;
    Objective = Item;
    ObjectiveContainer.Reset();
    if (ObjectiveCode == TEXT("O1"))
    {
        ObjectiveContainer = FindTagged(TEXT("MansionFitting.obj_study.Safe"));
    }
}

void UEchoOperationComponent::Reset()
{
    StopFlash();
    ClearSquad();
    GetWorld()->GetSubsystem<UEchoEstateWatch>()->EndWatch(GetOperator());
    if (bItemHidden && Objective.IsValid())
    {
        Objective->SetActorHiddenInGame(false);
        Objective->SetActorEnableCollision(true);
    }
    for (const auto& Pair : DisabledLights)
    {
        for (const TWeakObjectPtr<ULightComponent>& Light : Pair.Value)
        {
            if (Light.IsValid())
            {
                Light->SetVisibility(true);
            }
        }
    }
    if (IsDead())
    {
        if (AEchoTraversalCharacter* Operator = GetOperator())
        {
            Operator->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        }
    }
    SetNight(false);
    DisabledLights.Reset();
    Objective.Reset();
    ObjectiveContainer.Reset();
    Phase = EPhase::Free;
    Entry = Exit = ObjectiveCode = NAME_None;
    Armor = ToolUses = WindowTools = LastToolUses = Samples = 0;
    ShotsRecorded = HitsRecorded = WindowShots = WindowHits = LastShotCount = 0;
    LastAccuracy = 0.0f;
    bDirectorCutPower = bDirectorMovedObjective = false;
    Health = Data ? Data->MaximumHealth : 100.0f;
    Elapsed = BleedRemaining = HitRemaining = Window = FootstepRemaining = PeakNoise = LastNoise = MeanSpeed = 0.0f;
    SpeedIntegral = 0.0;
    bDown = bShaftReached = bItemHidden = false;
}

bool UEchoOperationComponent::CanUse(const AActor* Target) const
{
    const AEchoTraversalCharacter* Operator = GetOperator();
    if (!IsValid(Target) || !Operator)
    {
        return false;
    }
    FVector Point, Extent;
    Target->GetActorBounds(false, Point, Extent);
    FVector Eye;
    FRotator Heading;
    Operator->GetActorEyesViewPoint(Eye, Heading);
    const FVector Offset = Point - Eye;
    if (Offset.SizeSquared() > FMath::Square(Data->InteractionReach) || FVector::DotProduct(Heading.Vector(), Offset.GetSafeNormal()) < .85f)
    {
        return false;
    }
    FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoInteraction), true, Operator);
    FHitResult Hit;
    return !GetWorld()->LineTraceSingleByChannel(Hit, Eye, Point, ECC_Visibility, Query) || Hit.GetActor() == Target;
}

void UEchoOperationComponent::Use()
{
    AEchoTraversalCharacter* Operator = GetOperator();
    if (!IsActive() || bDown || !Operator)
    {
        return;
    }
    if (Phase == EPhase::Recover && HasFeature(TEXT("objective")) && Objective.IsValid()
        && (CanUse(Objective.Get()) || CanUse(ObjectiveContainer.Get())))
    {
        Objective->SetActorHiddenInGame(true);
        Objective->SetActorEnableCollision(false);
        bItemHidden = true;
        Phase = EPhase::Extract;
        AddNoise(Data->UseVolume, TEXT("Echo.Document"));
        return;
    }
    if (Phase == EPhase::Extract && HasFeature(TEXT("exit")))
    {
        const FVector Target = GetExitLocation();
        const FVector Foot = Operator->GetActorLocation() - FVector::UpVector * Operator->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        if (!Target.IsNearlyZero() && !Operator->IsClimbing() && FVector::Dist2D(Foot, Target) < Data->ExitRadius
            && FMath::Abs(Foot.Z - Target.Z) < Data->ExitRadius * .5f && (Exit != TEXT("Lift") || bShaftReached))
        {
            Finish(true);
            return;
        }
    }
    if (HasFeature(TEXT("power")))
    {
        for (const FEchoCircuit& Circuit : Data->Circuits)
        {
            if (CanUse(FindHook(Circuit.Panel)) && ToggleCircuit(Circuit))
            {
                AddNoise(Data->UseVolume, TEXT("Echo.Breaker"));
                return;
            }
        }
    }
}

bool UEchoOperationComponent::ToggleCircuit(const FEchoCircuit& Circuit)
{
    if (TArray<TWeakObjectPtr<ULightComponent>>* Off = DisabledLights.Find(Circuit.Panel))
    {
        for (const TWeakObjectPtr<ULightComponent>& Light : *Off)
        {
            if (Light.IsValid())
            {
                Light->SetVisibility(true);
            }
        }
        DisabledLights.Remove(Circuit.Panel);
        return true;
    }
    TArray<TWeakObjectPtr<ULightComponent>> Lights;
    for (TActorIterator<ALight> It(GetWorld()); It; ++It)
    {
        ULightComponent* Light = It->GetLightComponent();
        if (It->ActorHasTag(Circuit.LightTag) && Light && Light->IsVisible())
        {
            Lights.Add(Light);
            Light->SetVisibility(false);
        }
    }
    if (Lights.IsEmpty())
    {
        return false;
    }
    DisabledLights.Add(Circuit.Panel, MoveTemp(Lights));
    return true;
}

void UEchoOperationComponent::SetNight(bool bNewNight)
{
    if (bNight != bNewNight)
    {
        bNight = bNewNight;
        if (AEchoTraversalCharacter* Operator = GetOperator())
        {
            Operator->SetNightAssist(bNight, Data);
        }
    }
}

void UEchoOperationComponent::ToggleNight()
{
    if (!IsActive() || bDown || !HasFeature(TEXT("night")))
    {
        return;
    }
    SetNight(!bNight);
    if (bNight && HasFeature(TEXT("tool")))
    {
        ++ToolUses;
        ++WindowTools;
    }
}

void UEchoOperationComponent::CycleExit()
{
    if (IsActive() && !bDown && HasFeature(TEXT("backup")))
    {
        Exit = Exit == TEXT("X1") ? FName(TEXT("X5")) : Exit == TEXT("X5") && HasFeature(TEXT("shaft")) ? FName(TEXT("Lift")) : FName(TEXT("X1"));
    }
}

void UEchoOperationComponent::RecordShaft(const AEchoLadder* Ladder)
{
    if (IsActive() && HasFeature(TEXT("shaft")) && Ladder && Ladder->ActorHasTag(TEXT("MansionLiftTraversal")))
    {
        bShaftReached = true;
    }
}

float UEchoOperationComponent::GetMovementScale() const
{
    if (!IsActive())
    {
        return 1.0f;
    }
    if (bDown)
    {
        return Data->DownMovement;
    }
    if (Armor == 1 && HasFeature(TEXT("light")))
    {
        return Data->LightMovement;
    }
    return Armor == 2 && HasFeature(TEXT("heavy")) ? Data->HeavyMovement : 1.0f;
}

float UEchoOperationComponent::ReceiveHit(float Amount)
{
    if (!IsActive() || Amount <= 0.0f)
    {
        return 0.0f;
    }
    float Applied = Amount;
    if (Armor == 1 && HasFeature(TEXT("light")))
    {
        Applied *= Data->LightDamageScale;
    }
    else if (Armor == 2 && HasFeature(TEXT("heavy")))
    {
        Applied *= Data->HeavyDamageScale;
    }
    if (HasFeature(TEXT("shake")))
    {
        HitRemaining = Data->HitDuration;
    }
    if (bDown)
    {
        if (HasFeature(TEXT("death")))
        {
            Finish(false);
        }
        return Applied;
    }
    Health = FMath::Max(0.0f, Health - Applied);
    if (Health <= 0.0f)
    {
        if (HasFeature(TEXT("down")))
        {
            bDown = true;
            BleedRemaining = Data->BleedSeconds;
            SetNight(false);
        }
        else
        {
            Health = FMath::Min(1.0f, Data->MaximumHealth);
        }
    }
    return Applied;
}

void UEchoOperationComponent::Finish(bool bSuccess)
{
    StopFlash();
    ClearSquad();
    GetWorld()->GetSubsystem<UEchoEstateWatch>()->EndWatch(GetOperator());
    Phase = bSuccess ? EPhase::Complete : EPhase::Failed;
    bDown = false;
    SetNight(false);
    if (!bSuccess)
    {
        if (AEchoTraversalCharacter* Operator = GetOperator())
        {
            Operator->EndOperationMovement();
        }
    }
}

float UEchoOperationComponent::GetHitOffset() const
{
    if (!Data || HitRemaining <= 0.0f)
    {
        return 0.0f;
    }
    const float Remaining = HitRemaining / FMath::Max(Data->HitDuration, .01f);
    return Data->HitKick * Remaining * FMath::Sin((1.0f - Remaining) * PI * 4.0f);
}

void UEchoOperationComponent::AddNoise(float Strength, FName Kind)
{
    if (HasFeature(TEXT("noise")))
    {
        PeakNoise = FMath::Max(PeakNoise, Strength);
        if (AEchoTraversalCharacter* Operator = GetOperator())
        {
            UAISense_Hearing::ReportNoiseEvent(GetWorld(), Operator->GetActorLocation(), Strength, Operator, 0.0f, Kind);
        }
    }
}

void UEchoOperationComponent::RecordAcceptedShot(float QueryDistance)
{
    AEchoTraversalCharacter* Operator = GetOperator();
    const AController* Controller = Operator ? Operator->GetController() : nullptr;
    if (!Controller || !IsActive())
    {
        return;
    }

    FVector Start;
    FRotator Aim;
    Controller->GetPlayerViewPoint(Start, Aim);
    if (HasFeature(TEXT("flash")))
    {
        StartFlash(*Operator, Start, Aim);
    }
    if (!HasFeature(TEXT("accuracy")) || QueryDistance <= 0.0f)
    {
        return;
    }
    FHitResult Hit;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoVirtualShot), true, Operator);
    GetWorld()->LineTraceSingleByChannel(Hit, Start, Start + Aim.Vector() * QueryDistance, ECC_Visibility, Query);
    ++ShotsRecorded;
    ++WindowShots;
    if (AEchoEstateGuard* Guard = Cast<AEchoEstateGuard>(Hit.GetActor()))
    {
        ++HitsRecorded;
        ++WindowHits;
        Guard->ReceiveOperatorHit();
    }
}

void UEchoOperationComponent::StartFlash(AEchoTraversalCharacter& Operator, const FVector& Eye, const FRotator& Aim)
{
    if (!ShotLight)
    {
        ShotLight = NewObject<UPointLightComponent>(&Operator, TEXT("EchoShotLight"), RF_Transient);
        ShotLight->SetMobility(EComponentMobility::Movable);
        ShotLight->SetIntensityUnits(ELightUnits::Lumens);
        ShotLight->SetUseInverseSquaredFalloff(true);
        ShotLight->SetCastShadows(true);
        ShotLight->SetSpecularScale(.30f);
        ShotLight->SetLightColor(FLinearColor(Data->FlashColor));
        ShotLight->SetAttenuationRadius(Data->FlashRange);
        ShotLight->SetVisibility(false);
        ShotLight->RegisterComponent();
    }
    const FVector AimPoint = Eye + Aim.RotateVector(FVector(52.0, 10.0, -19.0));
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoShotLight), true, &Operator);
    FHitResult Border;
    const bool bBlocked = GetWorld()->LineTraceSingleByChannel(Border, Eye, AimPoint, ECC_Visibility, Query);
    ShotLight->SetWorldLocation(bBlocked ? Border.ImpactPoint + Border.ImpactNormal * 4.0 : AimPoint);
    FlashRemaining = Data->FlashSeconds;
    ShotLight->SetIntensity(Data->FlashIntensity);
    ShotLight->SetVisibility(true);
}

void UEchoOperationComponent::StopFlash()
{
    FlashRemaining = 0.0f;
    if (ShotLight)
    {
        ShotLight->SetVisibility(false);
    }
}

void UEchoOperationComponent::UpdateDirector(float Delta)
{
    const AEchoTraversalCharacter* Operator = GetOperator();
    if (!Operator || !HasFeature(TEXT("speed")))
    {
        return;
    }
    const float Speed = Operator->GetVelocity().Size2D();
    if (HasFeature(TEXT("noise")))
    {
        FootstepRemaining -= Delta;
        if (FootstepRemaining <= 0.0f && Speed > 5.0f && Operator->GetCharacterMovement()->IsMovingOnGround())
        {
            const float SpeedRatio = FMath::Clamp(Speed / FMath::Max(Operator->SprintSpeed, 1.0f), 0.0f, 1.0f);
            float Volume = Data->FootstepVolume * SpeedRatio * (Operator->bIsCrouched ? .45f : 1.0f);
            const FName Surface = GetWorld()->GetSubsystem<UEchoEstateWatch>()->StepName(Operator, Volume);
            AddNoise(Volume, Surface);
            FootstepRemaining = Data->FootstepPeriod;
        }
    }
    Window += Delta;
    SpeedIntegral += Speed * Delta;
    if (Window >= Data->SampleSeconds)
    {
        MeanSpeed = static_cast<float>(SpeedIntegral / Window) / 100.0f;
        LastNoise = PeakNoise;
        LastToolUses = WindowTools;
        LastShotCount = WindowShots;
        LastAccuracy = WindowShots > 0 ? static_cast<float>(WindowHits) / WindowShots : 0.0f;
        UpdateDirectorPower();
        UpdateDirectorObjective();
        WindowShots = WindowHits = 0;
        ++Samples;
        Window = PeakNoise = 0.0f;
        SpeedIntegral = 0.0;
        WindowTools = 0;
    }
}

void UEchoOperationComponent::UpdateDirectorPower()
{
    if (bDirectorCutPower || !HasFeature(TEXT("blackout")) || !HasFeature(TEXT("power")) ||
        LastShotCount < FMath::Max(1, Data->DirectorPowerShotThreshold))
    {
        return;
    }

    const FName Panel = Data->DirectorPowerPanel;
    if (!IsCircuitOff(Panel))
    {
        for (const FEchoCircuit& Circuit : Data->Circuits)
        {
            if (Circuit.Panel == Panel && ToggleCircuit(Circuit))
            {
                bDirectorCutPower = true;
                return;
            }
        }
    }
}

void UEchoOperationComponent::UpdateDirectorObjective()
{
    if (Phase != EPhase::Recover || bDirectorMovedObjective || !HasFeature(TEXT("relocate")) ||
        WindowHits < FMath::Max(1, Data->DirectorObjectiveHitThreshold))
    {
        return;
    }
    for (const FName Code : Data->DirectorObjectiveChoices)
    {
        if (Code == ObjectiveCode)
        {
            continue;
        }
        if (AActor* Item = FindHook(Code))
        {
            SetObjective(Code, Item);
            bDirectorMovedObjective = true;
            return;
        }
    }
}

void UEchoOperationComponent::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Function)
{
    Super::TickComponent(Delta, TickType, Function);
    HitRemaining = FMath::Max(0.0f, HitRemaining - Delta);
    if (FlashRemaining > 0.0f)
    {
        FlashRemaining -= Delta;
        if (FlashRemaining <= 0.0f)
        {
            StopFlash();
        }
        else
        {
            const float Blend = FlashRemaining / Data->FlashSeconds;
            ShotLight->SetIntensity(Data->FlashIntensity * FMath::Min(1.0f, 2.0f * Blend));
        }
    }
    if (!IsActive())
    {
        return;
    }
    Elapsed += Delta;
    if (bDown && HasFeature(TEXT("death")))
    {
        BleedRemaining -= Delta;
        if (BleedRemaining <= 0.0f)
        {
            Finish(false);
            return;
        }
    }
    UpdateDirector(Delta);
}
