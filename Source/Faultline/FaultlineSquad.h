#pragma once

#include "CoreMinimal.h"

class AActor;
class AMissionDirector;
class APlayerController;

struct FFaultlineSquad
{
    void Tick(AMissionDirector& Mission, APlayerController& Player, float DeltaSeconds);
    bool IsHolding() const { return bHold; }
    int32 AliveCount(const AMissionDirector& Mission) const;
    int32 CoverOrders = 0;
    int32 FireOrders = 0;
    int32 RoleMask = 0;

private:
    struct FMember
    {
        FVector Anchor = FVector::ZeroVector;
        FVector Destination = FVector::ZeroVector;
        TWeakObjectPtr<AActor> Target;
        bool bMoving = false;
        bool bDirectMove = false;
    };

    FMember Members[2];
    bool bHold = false;
    float UpdateIn = 0.f;
    float CombatTime = 0.f;
};

