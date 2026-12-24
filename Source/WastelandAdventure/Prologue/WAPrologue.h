#pragma once

#include "RainNight/WARainNight.h"
#include "WAPrologue.generated.h"

class ACameraActor;
class APlayerController;
class UTextRenderComponent;

// These two interiors share first-person controls. The existing hospital keeps its own mode.
UCLASS()
class AWAPrologueMode : public AWARainMode
{
    GENERATED_BODY()
public:
    AWAPrologueMode();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    TArray<FName> RaisedSettings;
};

UENUM()
enum class EWAPrologueStep : uint8
{
    Breakfast, Eighth, Packed, Call, Report, Signed
};

UCLASS()
class AWAProloguePlayer : public ACharacter
{
    GENERATED_BODY()
public:
    AWAProloguePlayer();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    UPROPERTY(VisibleInstanceOnly, Category="Prologue")
    EWAPrologueStep Step = EWAPrologueStep::Breakfast;

    UPROPERTY(VisibleInstanceOnly, Category="Prologue")
    bool bInspecting = false;

    UPROPERTY(VisibleInstanceOnly, Category="Prologue")
    bool bHasSlip = false;

    UPROPERTY(Transient)
    TObjectPtr<UTextRenderComponent> Ink;

    TWeakObjectPtr<AActor> Cup, Slip, Ledger, Phone, Door, Table;
    TWeakObjectPtr<ACameraActor> CloseUp;
    TWeakObjectPtr<UGameViewportClient> Viewport;
    TSharedPtr<SOverlay> Overlay;
    TSharedPtr<STextBlock> Caption, Hint;
    TSharedPtr<SBorder> CaptionBox, HintBox;
    FVector CupRest = FVector::ZeroVector;
    FVector SlipRest = FVector::ZeroVector;
    bool bHome = false;
    bool bHeld = false;
    bool bTravelling = false;
    bool bPresented = false;
    float LockTime = 0.f;
    float StepTime = 0.f;
    float InspectTime = 0.f;
    float MapTime = 0.f;
    FString LastCaption, LastHint;

    void Use();
    void ReleaseUse() { bHeld = false; }
    void Back();
    void SetInspect(bool bNew);
    void SetStep(EWAPrologueStep Next);
    bool At(const AActor* Target, double Range) const;
    bool ReadyToLeave() const;
    const AActor* TargetActor() const;
    void Sign();
    void CreateUI();
    void UpdateUI();
    void AnimateProps();
};
