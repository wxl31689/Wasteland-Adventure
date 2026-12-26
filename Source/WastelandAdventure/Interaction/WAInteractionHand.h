#pragma once

#include "CoreMinimal.h"
#include "Components/SkeletalMeshComponent.h"
#include "WAInteractionHand.generated.h"

// The wrist is the mesh origin. All contacts are authored relative to the prop, in cm.
UCLASS()
class UWAInteractionHand : public USkeletalMeshComponent
{
    GENERATED_BODY()
public:
    UWAInteractionHand();
    void Reach(FName Pose, FVector Contact, FRotator Rotation, FVector GripOffset,
               float Approach, float Grip, float Retreat, FVector Withdrawal = FVector(-36, 28, 2));
    void Stow();
};
