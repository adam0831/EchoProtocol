#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "EchoAmbientAdventurer.generated.h"

class UAnimationAsset;

// A peaceful resident. It only walks between nearby reachable points and rests.
UCLASS()
class FAULTLINE_API AEchoAmbientAdventurer : public ACharacter
{
    GENERATED_BODY()
public:
    AEchoAmbientAdventurer();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ambient resident")
    TObjectPtr<UAnimationAsset> IdleAnimation;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ambient resident")
    TObjectPtr<UAnimationAsset> WalkAnimation;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ambient resident")
    TArray<FVector> WanderPoints;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Ambient resident")
    int32 Arrivals = 0;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Ambient resident")
    bool bWalking = false;

private:
    void ChooseDestination();
    float NextChoice = 0.f;
    int32 LastDestination = INDEX_NONE;
    bool bHasDestination = false;
    FVector Destination;
};
