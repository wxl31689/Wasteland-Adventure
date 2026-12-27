#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WAInteractionComponent.generated.h"

UENUM(BlueprintType)
enum class EWAInteractionStatus : uint8
{
    None, OutOfRange, NotFacing, Obstructed, Unavailable, Ready, Busy, Held, Cooldown
};

// An action point is independent of the mesh pivot, camera and animation targets.
USTRUCT(BlueprintType)
struct FWAInteractionTarget
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction")
    FName Id;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction")
    TObjectPtr<AActor> Actor = nullptr;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction")
    FVector LocalPoint = FVector::ZeroVector;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction", meta=(ClampMin="1", Units="cm"))
    float Range = 190.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction", meta=(ClampMin="1", ClampMax="89", Units="deg"))
    float HalfAngle = 14.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction")
    int32 Priority = 0;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction")
    bool bAvailable = true;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction")
    FText Prompt;
};

USTRUCT(BlueprintType)
struct FWAInteractionFocus
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly, Category="Interaction")
    EWAInteractionStatus Status = EWAInteractionStatus::None;

    UPROPERTY(BlueprintReadOnly, Category="Interaction")
    FName Id;

    UPROPERTY(BlueprintReadOnly, Category="Interaction")
    FText Prompt;

    UPROPERTY(BlueprintReadOnly, Category="Interaction")
    float Distance = 0.f;

    UPROPERTY(BlueprintReadOnly, Category="Interaction")
    float Alignment = 0.f;

    UPROPERTY(BlueprintReadOnly, Category="Interaction")
    TObjectPtr<AActor> Obstacle = nullptr;
};

// The caller supplies its nearby actions, retains story state and executes the returned ID.
// No world scan, implicit key binding or per-component ticking.
UCLASS(ClassGroup=(Interaction), meta=(BlueprintSpawnableComponent))
class WASTELANDADVENTURE_API UWAInteractionComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction")
    TArray<FWAInteractionTarget> Targets;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction", meta=(ClampMin="0", Units="s"))
    float RepeatDelay = .28f;

    UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category="Interaction")
    FWAInteractionFocus Focus;

    // A close-up already entered by a world interaction captures input until the caller exits it.
    UFUNCTION(BlueprintCallable, Category="Interaction")
    void Refresh(bool bBusy, FName ModalAction, FText ModalPrompt);

    UFUNCTION(BlueprintCallable, Category="Interaction")
    FName Press(bool bBusy, FName ModalAction, FText ModalPrompt);

    UFUNCTION(BlueprintCallable, Category="Interaction")
    void Release() { bHeld = false; }

private:
    void ResolveWorldFocus();
    void ClearFocus(EWAInteractionStatus Status);
    TWeakObjectPtr<AActor> FocusActor;
    bool bHeld = false;
    bool bModal = false;
    double NextPress = 0.;
};
