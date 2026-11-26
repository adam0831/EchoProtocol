#pragma once

#include "EchoGuard.h"
#include "EchoTeammate.generated.h"

class UMaterialInterface;

UCLASS()
class FAULTLINE_API AEchoTeammate : public AEchoEstateGuard
{
    GENERATED_BODY()

public:
    AEchoTeammate();
    static AEchoTeammate* Join(UWorld& World, ACharacter& Leader, UEchoGuardSettings& Assets,
        UMaterialInterface& Uniform, int32 Slot);
    void Leave();
    void SetFollowing(bool bFollow);
    bool WaitAt(const FVector& FloorPoint, TOptional<float> LookYaw);
    virtual void Tick(float DeltaSeconds) override;

private:
    int32 FormationSlot = 0;
    float FollowDelay = 0.0f;
    bool bFollowing = true;
    TOptional<float> WatchYaw;
};
