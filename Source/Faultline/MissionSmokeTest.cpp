#include "MissionSmokeTest.h"

#if WITH_EDITOR
#include "MissionDirector.h"
#include "Engine/World.h"
#include "GameFramework/DamageType.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void RunMissionSmokeTest(AMissionDirector& Mission, APlayerController& Player)
{
    static const bool bEnabled = FParse::Param(FCommandLine::Get(), TEXT("FaultlineMissionQA"));
    if (!bEnabled)
    {
        return;
    }

    static int32 Step = 0;
    const float Time = Mission.GetWorld()->GetTimeSeconds();
    if (Time > 110.f)
    {
        UE_LOG(LogTemp, Error, TEXT("[MissionQA] Timed out at step %d, stage %d"), Step, Mission.GetMissionStage());
        for (const AActor* Ally : Mission.Allies)
        {
            if (IsValid(Ally))
            {
                UE_LOG(LogTemp, Display, TEXT("[MissionQA] Ally location: %s"), *Ally->GetActorLocation().ToString());
            }
        }
        FPlatformMisc::RequestExitWithStatus(false, 1);
        return;
    }

    if (Step == 0)
    {
        for (AActor* Ally : Mission.Allies)
        {
            if (IsValid(Ally)) { Ally->SetCanBeDamaged(false); }
        }
    }
    APawn* Pawn = Player.GetPawn();
    if (!Pawn || Time < 1.f)
    {
        return;
    }

    static FVector HeldPositions[2];
    static float HoldStarted = 0.f;
    if (Mission.Allies.Num() == 2 && Step == 0)
    {
        if (Time < 7.f)
        {
            return;
        }
        if (Mission.Squad.CoverOrders == 0 || Mission.Squad.RoleMask != 3 || Mission.Squad.AliveCount(Mission) != 2)
        {
            UE_LOG(LogTemp, Error, TEXT("[MissionQA] Squad combat failed: covers %d, firing %d, roles %d, alive %d"),
                Mission.Squad.CoverOrders, Mission.Squad.FireOrders, Mission.Squad.RoleMask, Mission.Squad.AliveCount(Mission));
            for (const AActor* Ally : Mission.Allies)
        {
            if (IsValid(Ally))
            {
                UE_LOG(LogTemp, Display, TEXT("[MissionQA] Ally location: %s"), *Ally->GetActorLocation().ToString());
            }
        }
        FPlatformMisc::RequestExitWithStatus(false, 1);
            return;
        }
        UE_LOG(LogTemp, Display, TEXT("[MissionQA] Both allies fired in rotation and accepted cover movement"));
    }

    if (Step == 0 && Mission.GetMissionStage() == 0 && Mission.Enemies.Num() == 3)
    {
        for (AActor* Enemy : Mission.Enemies)
        {
            if (!IsValid(Enemy)) { continue; }
            UGameplayStatics::ApplyDamage(Enemy, 1000.f, &Player, Pawn, UDamageType::StaticClass());
        }
        Step = 1;
    }
    else if (Step == 1 && Mission.GetMissionStage() == 1)
    {
        if (Mission.Allies.Num() == 2 && HoldStarted == 0.f)
        {
            for (int32 Index = 0; Index < 2; ++Index)
            {
                HeldPositions[Index] = Mission.Allies[Index]->GetActorLocation();
            }
            HoldStarted = Time;
            Player.InputKey(FInputKeyParams(EKeys::H, IE_Pressed, 1.0));
            Pawn->SetActorLocation(Pawn->GetActorLocation() + FVector(950, 0, 0), false);
            return;
        }
        if (Mission.Allies.Num() == 2 && Time < HoldStarted + 1.f)
        {
            return;
        }
        if (Mission.Allies.Num() == 2)
        {
            if (!Mission.Squad.IsHolding()
                || FVector::Dist2D(HeldPositions[0], Mission.Allies[0]->GetActorLocation()) > 150.
                || FVector::Dist2D(HeldPositions[1], Mission.Allies[1]->GetActorLocation()) > 150.)
            {
                UE_LOG(LogTemp, Error, TEXT("[MissionQA] Hold did not retain squad positions"));
                for (const AActor* Ally : Mission.Allies)
        {
            if (IsValid(Ally))
            {
                UE_LOG(LogTemp, Display, TEXT("[MissionQA] Ally location: %s"), *Ally->GetActorLocation().ToString());
            }
        }
        FPlatformMisc::RequestExitWithStatus(false, 1);
                return;
            }
            UE_LOG(LogTemp, Display, TEXT("[MissionQA] Both allies held while player moved away"));
            Player.InputKey(FInputKeyParams(EKeys::H, IE_Released, 0.0));
            Player.InputKey(FInputKeyParams(EKeys::G, IE_Pressed, 1.0));
        }
        Pawn->SetActorLocation(Mission.RadioPoint->GetActorLocation(), false, nullptr, ETeleportType::TeleportPhysics);
        Player.InputKey(FInputKeyParams(EKeys::E, IE_Pressed, 1.0));
        Step = 2;
    }
    else if (Step == 2 && Mission.GetMissionStage() == 2)
    {
        if (Mission.Allies.Num() == 2)
        {
            if (Mission.Squad.IsHolding()
                || FVector::Dist2D(Pawn->GetActorLocation(), Mission.Allies[0]->GetActorLocation()) > 650.
                || FVector::Dist2D(Pawn->GetActorLocation(), Mission.Allies[1]->GetActorLocation()) > 650.)
            {
                return;
            }
            UE_LOG(LogTemp, Display, TEXT("[MissionQA] Both allies followed to the radio after regroup"));
            Player.InputKey(FInputKeyParams(EKeys::G, IE_Released, 0.0));
        }
        Player.InputKey(FInputKeyParams(EKeys::E, IE_Released, 0.0));
        Pawn->SetActorLocation(Mission.ExtractionPoint->GetActorLocation(), false, nullptr, ETeleportType::TeleportPhysics);
        Step = 3;
    }
    else if (Step == 3 && Mission.GetMissionStage() == 3)
    {
        for (const AActor* Ally : Mission.Allies)
        {
            if (FVector::Dist2D(Pawn->GetActorLocation(), Ally->GetActorLocation()) > 650.) { return; }
        }
        UE_LOG(LogTemp, Display, TEXT("[MissionQA] Squad reached extraction"));
        UE_LOG(LogTemp, Display, TEXT("[MissionQA] PASS: three hostiles cleared, radio key held and extraction reached"));
        Step = 4;
        FPlatformMisc::RequestExitWithStatus(false, 0);
    }
}
#endif




