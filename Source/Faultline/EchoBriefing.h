#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "EchoBriefing.generated.h"

class UTexture2D;
class UInputMappingContext;
class UEchoOperationComponent;

USTRUCT(BlueprintType)
struct FEchoBriefingPage
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, Category="Plan") FText Title;
    UPROPERTY(EditAnywhere, Category="Plan") TSoftObjectPtr<UTexture2D> Image;
};

UCLASS(BlueprintType)
class FAULTLINE_API UEchoBriefingData : public UDataAsset
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, Category="Plan") TArray<FEchoBriefingPage> Pages;
    UPROPERTY(EditAnywhere, Category="Plan") int32 GroundPage = 1;
    UPROPERTY(EditAnywhere, Category="Entry") bool bEnableFrontEntry = false;
    UPROPERTY(EditAnywhere, Category="Entry") FVector FrontApproach = FVector(940.0, -620.0, 0.0);
    UPROPERTY(EditAnywhere, Category="Entry") float FrontYaw = 90.0f;
};

UCLASS()
class FAULTLINE_API AEchoBriefingHUD : public AHUD
{
    GENERATED_BODY()

public:
    virtual void DrawHUD() override;
};

UCLASS()
class FAULTLINE_API AEchoBriefingController : public APlayerController
{
    GENERATED_BODY()

public:
    AEchoBriefingController();
    UFUNCTION(BlueprintPure, Category="Briefing") bool IsBriefingOpen() const { return bBriefingOpen; }
    UFUNCTION(BlueprintPure, Category="Briefing") bool IsFrontEntrySelected() const { return SelectedEntry == TEXT("E1"); }
    UFUNCTION(BlueprintPure, Category="Briefing") bool IsFrontEntryAvailable() const;
    UFUNCTION(BlueprintPure, Category="Briefing") int32 GetBriefingPage() const { return Page; }
    UFUNCTION(BlueprintPure, Category="Briefing") UEchoOperationComponent* GetEchoOperation() const { return Operation; }
    UFUNCTION(BlueprintPure, Category="Briefing") FName GetSelectedEntry() const { return SelectedEntry; }
    UFUNCTION(BlueprintPure, Category="Briefing") bool IsAttackSelected() const { return bAttackSelected; }
    UFUNCTION(BlueprintPure, Category="Briefing") int32 GetSelectedArmor() const { return SelectedArmor; }

    UFUNCTION(BlueprintPure, Category="Briefing") int32 GetSelectedSquad() const { return SelectedSquad; }

    const UEchoBriefingData* GetBriefingData() const { return Data; }
    UTexture2D* GetPlanImage() const { return PlanImage; }
    bool DidEntryFail() const { return bEntryFailed; }

protected:
    virtual void BeginPlay() override;
    virtual void PlayerTick(float DeltaTime) override;
    virtual void SetupInputComponent() override;

private:
    void ToggleBriefing();
    void CloseBriefing();
    void NextPage();
    void PreviousPage();
    void SetPage(int32 Index);
    void SelectFront();
    void SelectService();
    void SelectDrain();
    void SelectEntry(FName Key, int32 Floor);
    void SelectAttack();
    void CycleArmor();
    void CycleSquad();
    void ToggleSquadFollow();
    void OrderOneToWait();
    void OrderOneToWatch();
    void UseOperation();
    void CycleExtraction();
    void ToggleNight();
    void BeginVisit();
    bool TryPlace(const FVector& GroundPoint, float Yaw, float Probe);
    bool PlaceAtStart(FName Tag);

    UPROPERTY(Transient) TObjectPtr<UEchoBriefingData> Data;
    UPROPERTY(Transient) TObjectPtr<UTexture2D> PlanImage;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UEchoOperationComponent> Operation;
    UPROPERTY(Transient) TObjectPtr<UInputMappingContext> OperationKeys;
    FName SelectedEntry;
    int32 Page = 0;
    int32 SelectedArmor = 0;
    int32 SelectedSquad = 0;
    int32 BootSquad = 0;
    bool bBriefingOpen = false;
    bool bAttackSelected = false;
    bool bEntryFailed = false;
    bool bResultLocked = false;
    bool bStartInAttack = false;
};
