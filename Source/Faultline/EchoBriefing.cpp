#include "EchoBriefing.h"
#include "EchoOperation.h"

#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerStart.h"
#include "InputAction.h"
#include "InputCoreTypes.h"
#include "InputMappingContext.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

AEchoBriefingController::AEchoBriefingController()
{
    Operation = CreateDefaultSubobject<UEchoOperationComponent>(TEXT("EstateOperation"));
}

void AEchoBriefingController::BeginPlay()
{
    Super::BeginPlay();
    if (IsLocalController())
    {
        Data = LoadObject<UEchoBriefingData>(nullptr, TEXT("/Game/EchoProtocol/Game/DA_EchoBriefing.DA_EchoBriefing"));
        bStartInAttack = FParse::Param(FCommandLine::Get(), TEXT("EchoStartAttack"));
        FParse::Value(FCommandLine::Get(), TEXT("EchoSquad="), BootSquad);
        if (UEnhancedInputLocalPlayerSubsystem* Input = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
        {
            if (OperationKeys)
            {
                Input->AddMappingContext(OperationKeys, 10);
            }
        }
    }
}

void AEchoBriefingController::PlayerTick(float DeltaTime)
{
    Super::PlayerTick(DeltaTime);
    const ACharacter* PlayerCharacter = GetCharacter();
    if (!bStartInAttack || !PlayerCharacter || !PlayerCharacter->GetCharacterMovement()->IsMovingOnGround())
    {
        return;
    }
    bStartInAttack = false;
    if (IsFrontEntryAvailable() && Operation->HasFeature(TEXT("attack")) &&
        TryPlace(Data->FrontApproach, Data->FrontYaw, 190.0f) && Operation->Start(TEXT("E1"), 0, BootSquad))
    {
        UE_LOG(LogTemp, Display, TEXT("Echo Attack ready at the front entrance."));
        UE_LOG(LogTemp, Display, TEXT("Echo teammates deployed: %d"), Operation->GetSquadCount());
    }
    else
    {
        UE_LOG(LogTemp, Warning, TEXT("Echo Attack could not start at the front entrance."));
    }
}

void AEchoBriefingController::SetupInputComponent()
{
    Super::SetupInputComponent();
    InputComponent->BindKey(EKeys::M, IE_Pressed, this, &AEchoBriefingController::ToggleBriefing);
    InputComponent->BindKey(EKeys::Left, IE_Pressed, this, &AEchoBriefingController::PreviousPage);
    InputComponent->BindKey(EKeys::Right, IE_Pressed, this, &AEchoBriefingController::NextPage);
    InputComponent->BindKey(EKeys::One, IE_Pressed, this, &AEchoBriefingController::SelectFront);
    InputComponent->BindKey(EKeys::Enter, IE_Pressed, this, &AEchoBriefingController::BeginVisit);
    if (UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(InputComponent))
    {
        OperationKeys = NewObject<UInputMappingContext>(this);
        const auto Bind = [this, Input](FKey Key, void (AEchoBriefingController::*Method)())
        {
            UInputAction* Action = NewObject<UInputAction>(OperationKeys);
            Action->ValueType = EInputActionValueType::Boolean;
            OperationKeys->MapKey(Action, Key);
            Input->BindAction(Action, ETriggerEvent::Started, this, Method);
        };
        Bind(EKeys::A, &AEchoBriefingController::SelectAttack);
        Bind(EKeys::Two, &AEchoBriefingController::SelectService);
        Bind(EKeys::Three, &AEchoBriefingController::SelectDrain);
        Bind(EKeys::K, &AEchoBriefingController::CycleArmor);
        Bind(EKeys::J, &AEchoBriefingController::CycleSquad);
        Bind(EKeys::H, &AEchoBriefingController::ToggleSquadFollow);
        Bind(EKeys::G, &AEchoBriefingController::OrderOneToWait);
        Bind(EKeys::Y, &AEchoBriefingController::OrderOneToWatch);
        Bind(EKeys::F, &AEchoBriefingController::UseOperation);
        Bind(EKeys::B, &AEchoBriefingController::CycleExtraction);
        Bind(EKeys::N, &AEchoBriefingController::ToggleNight);
    }
}

bool AEchoBriefingController::IsFrontEntryAvailable() const
{
    return Data && Data->bEnableFrontEntry;
}

void AEchoBriefingController::ToggleBriefing()
{
    if (Operation->HasResult())
    {
        return;
    }
    if (bBriefingOpen)
    {
        CloseBriefing();
        return;
    }
    ACharacter* PlayerCharacter = GetCharacter();
    if (!Data || Data->Pages.IsEmpty() || !PlayerCharacter || !PlayerCharacter->GetCharacterMovement()->IsMovingOnGround())
    {
        return;
    }
    bBriefingOpen = true;
    SelectedEntry = NAME_None;
    SelectedArmor = 0;
    SelectedSquad = 0;
    bAttackSelected = false;
    bEntryFailed = false;
    SetIgnoreMoveInput(true);
    SetIgnoreLookInput(true);
    PlayerCharacter->GetCharacterMovement()->StopMovementImmediately();
    SetPage(FMath::Clamp(Data->GroundPage, 0, Data->Pages.Num() - 1));
}

void AEchoBriefingController::CloseBriefing()
{
    bBriefingOpen = false;
    SelectedEntry = NAME_None;
    bAttackSelected = false;
    SetIgnoreMoveInput(false);
    SetIgnoreLookInput(false);
}

void AEchoBriefingController::SetPage(int32 Index)
{
    Page = Index;
    PlanImage = Data->Pages[Page].Image.LoadSynchronous();
}

void AEchoBriefingController::NextPage()
{
    if (bBriefingOpen)
    {
        SetPage((Page + 1) % Data->Pages.Num());
    }
}

void AEchoBriefingController::PreviousPage()
{
    if (bBriefingOpen)
    {
        SetPage((Page + Data->Pages.Num() - 1) % Data->Pages.Num());
    }
}

void AEchoBriefingController::SelectFront()
{
    if (IsFrontEntryAvailable())
    {
        SelectEntry(TEXT("E1"), Data->GroundPage);
    }
}

void AEchoBriefingController::SelectService()
{
    if (Operation->HasFeature(TEXT("service")) && Data)
    {
        SelectEntry(TEXT("E2"), Data->GroundPage);
    }
}

void AEchoBriefingController::SelectDrain()
{
    if (Operation->HasFeature(TEXT("drain")))
    {
        SelectEntry(TEXT("E3"), 0);
    }
}

void AEchoBriefingController::SelectEntry(FName Key, int32 Floor)
{
    if (bBriefingOpen && !Operation->IsActive())
    {
        SetPage(FMath::Clamp(Floor, 0, Data->Pages.Num() - 1));
        SelectedEntry = Key;
        bEntryFailed = false;
    }
}

void AEchoBriefingController::SelectAttack()
{
    if (bBriefingOpen && !Operation->IsActive() && Operation->HasFeature(TEXT("attack")))
    {
        bAttackSelected = true;
    }
}

void AEchoBriefingController::CycleArmor()
{
    if (bBriefingOpen && !Operation->IsActive() && Operation->HasFeature(TEXT("armor")))
    {
        SelectedArmor = (SelectedArmor + 1) % 3;
    }
}

void AEchoBriefingController::CycleSquad()
{
    if (bBriefingOpen && !Operation->IsActive() && Operation->HasFeature(TEXT("squad")))
    {
        SelectedSquad = (SelectedSquad + 1) % 4;
    }
}

void AEchoBriefingController::UseOperation()
{
    if (!bBriefingOpen)
    {
        Operation->Use();
        if (Operation->HasResult() && !bResultLocked)
        {
            bResultLocked = true;
            SetIgnoreMoveInput(true);
            SetIgnoreLookInput(true);
        }
    }
}

void AEchoBriefingController::ToggleSquadFollow()
{
    if (!bBriefingOpen)
    {
        Operation->ToggleSquadFollow();
    }
}

void AEchoBriefingController::OrderOneToWait()
{
    if (!bBriefingOpen)
    {
        Operation->OrderOneToWait();
    }
}

void AEchoBriefingController::OrderOneToWatch()
{
    if (!bBriefingOpen)
    {
        Operation->OrderOneToWait(true);
    }
}

void AEchoBriefingController::CycleExtraction()
{
    Operation->CycleExit();
}

void AEchoBriefingController::ToggleNight()
{
    if (!bBriefingOpen)
    {
        Operation->ToggleNight();
    }
}

bool AEchoBriefingController::TryPlace(const FVector& GroundPoint, float Yaw, float Probe)
{
    ACharacter* PlayerCharacter = GetCharacter();
    if (!PlayerCharacter)
    {
        return false;
    }
    const FRotator Heading(0.0, Yaw, 0.0);
    const FVector Up = FVector::UpVector;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(EchoFrontApproach), false, PlayerCharacter);
    FHitResult Ground;
    const bool bHasGround = GetWorld()->LineTraceSingleByProfile(Ground,
        GroundPoint + Up * Probe, GroundPoint - Up * Probe, TEXT("Pawn"), Query);
    UCapsuleComponent* Capsule = PlayerCharacter->GetCapsuleComponent();
    const FVector StandAt = Ground.ImpactPoint + Up * (Capsule->GetScaledCapsuleHalfHeight() + 3.0);
    const bool bBlocked = !bHasGround || Ground.ImpactNormal.Z < .72 ||
        GetWorld()->OverlapBlockingTestByProfile(StandAt, FQuat::Identity, TEXT("Pawn"),
            FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(), Capsule->GetScaledCapsuleHalfHeight()), Query);
    if (bBlocked || !PlayerCharacter->TeleportTo(StandAt, Heading))
    {
        return false;
    }

    PlayerCharacter->GetCharacterMovement()->StopMovementImmediately();
    SetControlRotation(Heading);
    return true;
}

bool AEchoBriefingController::PlaceAtStart(FName Tag)
{
    for (TActorIterator<APlayerStart> It(GetWorld()); It; ++It)
    {
        if (It->PlayerStartTag == Tag)
        {
            return TryPlace(It->GetActorLocation() - FVector::UpVector * 90.0, It->GetActorRotation().Yaw, 43.0f);
        }
    }
    return false;
}

void AEchoBriefingController::BeginVisit()
{
    if (Operation->HasResult())
    {
        Operation->Reset();
        PlaceAtStart(TEXT("Lobby"));
        if (bResultLocked)
        {
            bResultLocked = false;
            SetIgnoreMoveInput(false);
            SetIgnoreLookInput(false);
        }
        return;
    }
    if (!bBriefingOpen || SelectedEntry.IsNone() || Operation->IsActive())
    {
        return;
    }
    const bool bPlaced = SelectedEntry == TEXT("E1") ? TryPlace(Data->FrontApproach, Data->FrontYaw, 190.0f) : PlaceAtStart(SelectedEntry);
    if (!bPlaced)
    {
        bEntryFailed = true;
        return;
    }
    if (bAttackSelected)
    {
        if (!Operation->Start(SelectedEntry, SelectedArmor, SelectedSquad))
        {
            bEntryFailed = true;
            return;
        }
    }
    else
    {
        Operation->Reset();
    }
    CloseBriefing();
}

void AEchoBriefingHUD::DrawHUD()
{
    Super::DrawHUD();
    const AEchoBriefingController* Controller = Cast<AEchoBriefingController>(GetOwningPlayerController());
    if (!Canvas || !Controller)
    {
        return;
    }
    const UEchoOperationComponent* Operation = Controller->GetEchoOperation();
    if (!Controller->IsBriefingOpen() && !Operation->HasResult())
    {
        return;
    }

    const float Width = Canvas->ClipX;
    const float Height = Canvas->ClipY;
    const float Scale = FMath::Min(Width / 1440.0f, Height / 810.0f);
    const float Left = (Width - 1440.0f * Scale) * .5f;
    const float Top = (Height - 810.0f * Scale) * .5f;
    const FLinearColor Text(.89f, .92f, .90f);
    const FLinearColor Muted(.65f, .73f, .70f);
    const FLinearColor Accent(.54f, .86f, .72f);
    UFont* Font = GEngine->GetLargeFont();
    const auto Label = [&](const FString& String, float X, float Y, float Size, FLinearColor Color)
    {
        DrawText(String, Color, Left + X * Scale, Top + Y * Scale, Font, Size * Scale);
    };

    DrawRect(FLinearColor(.022f, .035f, .033f, 1.0f), 0.0f, 0.0f, Width, Height);
    Label(TEXT("ECHO PROTOCOL"), 42, 33, .88f, Accent);
    const auto EntryName = [](FName Code) -> FString
    {
        if (Code == TEXT("E2")) return TEXT("Service entrance");
        if (Code == TEXT("E3")) return TEXT("Storm drain");
        return TEXT("Front entrance");
    };
    const auto ExitName = [](FName Code) -> FString
    {
        if (Code == TEXT("X5")) return TEXT("Storm drain");
        if (Code == TEXT("Lift")) return TEXT("Lift shaft lower landing");
        return TEXT("Lawn helipad");
    };
    if (Operation->HasResult())
    {
        Label(Operation->IsDead() ? TEXT("Operation failed") : TEXT("Operation complete"), 40, 56, 1.9f, Text);
        Label(TEXT("Entry"), 42, 190, 1.15f, Muted);
        Label(EntryName(Operation->GetEntry()), 275, 190, 1.25f, Text);
        Label(Operation->IsDead() ? TEXT("Planned exit") : TEXT("Exit reached"), 42, 237, 1.15f, Muted);
        Label(ExitName(Operation->GetExit()), 275, 237, 1.25f, Text);
        Label(TEXT("Time"), 42, 284, 1.15f, Muted);
        Label(FString::Printf(TEXT("%.1f seconds"), Operation->GetElapsed()), 275, 284, 1.25f, Text);
        Label(TEXT("Enter  Back to the front hall"), 42, 383, 1.15f, Accent);
        return;
    }
    Label(TEXT("Estate briefing"), 40, 56, 1.9f, Text);
    Label(TEXT("M  Close"), 1301, 39, .96f, Muted);
    DrawRect(FLinearColor(.16f, .24f, .21f, 1.0f), Left + 40 * Scale, Top + 115 * Scale, 1360 * Scale, Scale);

    const UEchoBriefingData* Data = Controller->GetBriefingData();
    const int32 Page = Controller->GetBriefingPage();
    if (UTexture2D* Image = Controller->GetPlanImage())
    {
        constexpr float PanelWidth = 1000.0f;
        constexpr float PanelHeight = 608.0f;
        const float Fit = FMath::Min(PanelWidth / Image->GetSizeX(), PanelHeight / Image->GetSizeY());
        const float ImageWidth = Image->GetSizeX() * Fit;
        const float ImageHeight = Image->GetSizeY() * Fit;
        DrawTexture(Image, Left + (40 + (PanelWidth - ImageWidth) * .5f) * Scale,
            Top + (139 + (PanelHeight - ImageHeight) * .5f) * Scale,
            ImageWidth * Scale, ImageHeight * Scale, 0, 0, 1, 1, FLinearColor::White, BLEND_Opaque);
    }
    else
    {
        Label(TEXT("Plan unavailable"), 420, 368, 1.35f, Text);
    }
    Label(FString::Printf(TEXT("%s  /  %d of %d"), *Data->Pages[Page].Title.ToString(), Page + 1, Data->Pages.Num()),
        1060, 142, 1.18f, Text);
    Label(TEXT("Left / Right  Change floor"), 1060, 176, .98f, Muted);

    if (Operation->IsActive())
    {
        const bool bHasItem = Operation->GetPhaseCode() == 2;
        Label(bHasItem ? TEXT("Document recovered") : TEXT("Recover the document"), 1060, 245, 1.10f, Text);
        const FName Item = Operation->GetObjectiveCode();
        Label(Item == TEXT("O3") ? TEXT("Upper floor safe room") : Item == TEXT("O2") ? TEXT("Basement monitoring room") : TEXT("Ground floor study safe"), 1060, 279, .98f, Accent);
        Label(FString::Printf(TEXT("Exit   %s"), *ExitName(Operation->GetExit())), 1060, 346, .98f, Text);
        Label(TEXT("F  Use item or confirm exit"), 1060, 389, .95f, Muted);
        if (Operation->HasFeature(TEXT("backup"))) Label(TEXT("B  Change exit outside the plan"), 1060, 426, .91f, Muted);
        if (Operation->HasFeature(TEXT("night"))) Label(TEXT("N  Night vision"), 1060, 462, .91f, Muted);
        if (Operation->HasFeature(TEXT("squad")))
            Label(FString::Printf(TEXT("Teammates   %d"), Operation->GetSquadCount()), 1060, 501, .98f, Text);
        if (Operation->HasFeature(TEXT("follow")) && Operation->GetSquadCount() > 0)
            Label(Operation->GetWaitingTeammate() || !Operation->IsSquadFollowing() ? TEXT("H  Follow me") : TEXT("H  Hold here"),
                1060, 539, .96f, Muted);
        if (Operation->HasFeature(TEXT("wait")) && Operation->GetSquadCount() > 0)
            Label(TEXT("G  Send one where you point"), 1060, 575, .96f, Muted);
        if (Operation->HasFeature(TEXT("watch")) && Operation->GetSquadCount() > 0)
            Label(TEXT("Y  Send one to watch this way"), 1060, 610, .96f, Muted);
        return;
    }
    const FName Selected = Controller->GetSelectedEntry();
    if (Operation->HasFeature(TEXT("attack")))
    {
        Label(Controller->IsAttackSelected() ? TEXT("A  Attack [Selected]") : TEXT("A  Select Attack"), 1060, 226, 1.1f, Accent);
    }
    Label(TEXT("Entry point"), 1060, 278, 1.15f, Text);
    const auto EntryRow = [&](FName Code, const TCHAR* Key, float Y)
    {
        const bool bSelected = Selected == Code;
        Label(FString::Printf(TEXT("%s  %s%s"), Key, *EntryName(Code), bSelected ? TEXT(" [Selected]") : TEXT("")), 1060, Y, 1.02f, bSelected ? Accent : Text);
    };
    if (Controller->IsFrontEntryAvailable()) EntryRow(TEXT("E1"), TEXT("1"), 312);
    if (Operation->HasFeature(TEXT("service"))) EntryRow(TEXT("E2"), TEXT("2"), 344);
    if (Operation->HasFeature(TEXT("drain"))) EntryRow(TEXT("E3"), TEXT("3"), 376);
    if (Operation->HasFeature(TEXT("armor")))
    {
        const int32 Kit = Controller->GetSelectedArmor();
        Label(FString::Printf(TEXT("K  Armor   %s"), Kit == 1 ? TEXT("Light") : Kit == 2 ? TEXT("Heavy") : TEXT("Standard")), 1060, 443, 1.06f, Text);
    }
    if (Operation->HasFeature(TEXT("squad")))
    {
        const int32 Count = Controller->GetSelectedSquad();
        Label(Count ? FString::Printf(TEXT("J  Teammates   %d"), Count) : TEXT("J  Teammates   Solo"),
            1060, 474, 1.06f, Text);
    }
    if (!Selected.IsNone())
    {
        Label(Controller->IsAttackSelected() ? TEXT("Enter  Deploy") : TEXT("Enter  Begin walkthrough"), 1060, 510, 1.05f, Accent);
    }
    if (Controller->DidEntryFail())
    {
        Label(TEXT("Could not deploy here. Try fewer teammates or a different entry."), 1060, 554, .82f, Text);
    }
}
