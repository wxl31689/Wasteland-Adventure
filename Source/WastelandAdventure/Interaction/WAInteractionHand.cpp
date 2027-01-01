#include "Interaction/WAInteractionHand.h"
#include "Engine/SkeletalMesh.h"
#include "UObject/ConstructorHelpers.h"

UWAInteractionHand::UWAInteractionHand()
{
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Mesh(
        TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SK_FP08_Mercer.SK_FP08_Mercer"));
    SetSkeletalMesh(Mesh.Object);
    SetAbsolute(true, true, true);
    SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SetGenerateOverlapEvents(false);
    SetCanEverAffectNavigation(false);
    SetCastShadow(true);
    SetVisibility(false);
    VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
}

void UWAInteractionHand::Reach(FName Pose, FVector Contact, FRotator Rotation, FVector GripOffset,
                               float Approach, float Grip, float Retreat, FVector Withdrawal)
{
    const float Travel = (1.f - Approach) + Retreat;
    // A raised arc clears the table. With the grip closed, follow the moving prop exactly.
    const float Lead = FMath::Sin(PI*FMath::Clamp(Approach,0.f,1.f));
    const float Recover = FMath::Sin(PI*FMath::Clamp(Retreat,0.f,1.f));
    Rotation.Roll += 13.f * Travel + 8.f*Lead - 11.f*Recover;
    Rotation.Yaw += 9.f * Travel;
    const FVector Arc(.83*Lead-.7*Recover, .45*Recover, 5.0*Lead+3.2*Recover);
    const FVector Wrist = Contact - Rotation.RotateVector(GripOffset) + Withdrawal * Travel + Arc;
    SetWorldLocationAndRotation(Wrist, Rotation);
    SetMorphTarget(TEXT("Relax"), 1.f - Grip);
    SetMorphTarget(Pose, Grip);
    SetVisibility(true);
}

void UWAInteractionHand::Stow()
{
    SetVisibility(false);
    ClearMorphTargets();
}
