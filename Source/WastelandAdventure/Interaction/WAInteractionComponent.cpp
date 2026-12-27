#include "Interaction/WAInteractionComponent.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

namespace
{
    using EFocus = EWAInteractionStatus;

    int32 FocusRank(EFocus Status)
    {
        switch (Status)
        {
        case EFocus::Ready:       return 5;
        case EFocus::Unavailable: return 4;
        case EFocus::Obstructed:  return 3;
        case EFocus::OutOfRange:  return 2;
        case EFocus::NotFacing:   return 1;
        default:                  return 0;
        }
    }
}

void UWAInteractionComponent::ClearFocus(EWAInteractionStatus Status)
{
    Focus = {};
    Focus.Status = Status;
    FocusActor.Reset();
    bModal = false;
}

void UWAInteractionComponent::ResolveWorldFocus()
{
    const APawn* Pawn = Cast<APawn>(GetOwner());
    const auto* PC = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
    if (!PC || !PC->IsLocalController()) return;

    FVector View;
    FRotator Look;
    PC->GetPlayerViewPoint(View, Look);
    const FVector Forward = Look.Vector();
    const FVector Eyes = Pawn->GetPawnViewLocation();
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(WAInteraction), false, Pawn);
    int32 BestPriority = 0;
    double BestDot = -1.;
    double BestDistance = 0.;

    for (const FWAInteractionTarget& Target : Targets)
    {
        const AActor* Actor = Target.Actor.Get();
        if (!IsValid(Actor) || Actor->GetWorld() != GetWorld() || Actor->IsHidden() ||
            Target.Id.IsNone() || Target.Range <= 0.f || Target.Prompt.IsEmpty()) continue;

        const FVector Point = Actor->GetActorTransform().TransformPosition(Target.LocalPoint);
        // A camera boom must not increase reach or allow interactions around a corner.
        const double Distance = FVector::Dist(Pawn->GetActorLocation(), Point);
        const double Dot = FVector::DotProduct(Forward, (Point - View).GetSafeNormal());
        const double Limit = FMath::Cos(FMath::DegreesToRadians(FMath::Clamp(double(Target.HalfAngle), 1., 89.)));
        EFocus Status = EFocus::NotFacing;
        AActor* Obstacle = nullptr;
        if (Dot >= Limit)
        {
            if (Distance > Target.Range) Status = EFocus::OutOfRange;
            else
            {
                auto Blocked = [&](const FVector& From)
                {
                    FHitResult Hit;
                    if (!GetWorld()->LineTraceSingleByChannel(Hit, From, Point, ECC_Visibility, Query) ||
                        Hit.GetActor() == Actor) return false;
                    Obstacle = Hit.GetActor();
                    return true;
                };
                if (Blocked(View) || (!Eyes.Equals(View, 1.) && Blocked(Eyes))) Status = EFocus::Obstructed;
                else Status = Target.bAvailable ? EFocus::Ready : EFocus::Unavailable;
            }
        }

        // Prefer a usable target. Resolve overlapping prompts by priority, aim, distance, stable ID.
        if (FocusRank(Status) < FocusRank(Focus.Status)) continue;
        if (Status == Focus.Status)
        {
            if (Target.Priority != BestPriority)
            {
                if (Target.Priority < BestPriority) continue;
            }
            else if (Dot != BestDot)
            {
                if (Dot < BestDot) continue;
            }
            else if (Distance != BestDistance)
            {
                if (Distance > BestDistance) continue;
            }
            else if (!Target.Id.LexicalLess(Focus.Id)) continue;
        }
        Focus.Status = Status;
        Focus.Distance = float(Distance);
        Focus.Alignment = float(Dot);
        Focus.Id = Target.Id;
        Focus.Obstacle = Obstacle;
        Focus.Prompt = Status == EFocus::Ready ? Target.Prompt : FText::GetEmpty();
        FocusActor = Target.Actor.Get();
        BestPriority = Target.Priority;
        BestDistance = Distance;
        BestDot = Dot;
    }
}

void UWAInteractionComponent::Refresh(bool bBusy, FName ModalAction, FText ModalPrompt)
{
    ClearFocus(EFocus::None);
    if (bBusy) Focus.Status = EFocus::Busy;
    else if (bHeld) Focus.Status = EFocus::Held;
    else if (GetWorld()->GetTimeSeconds() < NextPress) Focus.Status = EFocus::Cooldown;
    else if (!ModalAction.IsNone())
    {
        bModal = true;
        Focus.Id = ModalAction;
        Focus.Status = ModalPrompt.IsEmpty() ? EFocus::Unavailable : EFocus::Ready;
        Focus.Prompt = MoveTemp(ModalPrompt);
    }
    else ResolveWorldFocus();
}

FName UWAInteractionComponent::Press(bool bBusy, FName ModalAction, FText ModalPrompt)
{
    if (bHeld) return NAME_None;
    const bool bReady = Focus.Status == EFocus::Ready;
    const bool bWasModal = bModal;
    const FName Displayed = Focus.Id;
    const TWeakObjectPtr<AActor> PreviousActor = FocusActor;
    Refresh(bBusy, ModalAction, MoveTemp(ModalPrompt));

    // Rejected presses also consume the edge. Moving into range while holding E cannot fire.
    bHeld = true;
    const bool bAccepted = bReady && Focus.Status == EFocus::Ready && bWasModal == bModal &&
        Displayed == Focus.Id && (bModal || (PreviousActor.IsValid() && PreviousActor == FocusActor));
    ClearFocus(bBusy ? EFocus::Busy : EFocus::Held);
    if (!bAccepted) return NAME_None;
    NextPress = GetWorld()->GetTimeSeconds() + FMath::Max(0.f, RepeatDelay);
    return Displayed;
}
