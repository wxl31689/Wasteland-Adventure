#include "Interaction/WAInteractionHand.h"
#include "Engine/SkeletalMesh.h"
#include "UObject/ConstructorHelpers.h"

UWAInteractionHand::UWAInteractionHand()
{
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Mesh(
        TEXT("/Game/BenRenZaiChang/CedarHollow/Prologue/Hands08/SK_FP08_Mercer.SK_FP08_Mercer"));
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
    Rotation.Roll += 13.f * Travel;
    Rotation.Yaw += 9.f * Travel;
    const FVector Arc(0, 0, 5.0 * FMath::Sin(PI * Travel));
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
