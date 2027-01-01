#pragma once

#include "RainNight/WARainNight.h"
#include "WAPrologue.generated.h"

class ACameraActor;
class APlayerController;
class UTextRenderComponent;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UWAInteractionHand;
class USkeletalMesh;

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

protected:
    // Keep the same input bindings, close-ups and hand actions when using another focus policy.
    virtual void Use();
    virtual void ReleaseUse() { bHeld = false; }
    virtual void UpdateUI();
    bool IsInteractionBusy() const;
    bool IsInspecting() const { return bInspecting; }
    EWAPrologueStep GetStep() const { return Step; }
    void UseFocusedTarget();
    void ShowMessages(const FString& Line, const FString& Cue);

private:
    UPROPERTY(VisibleInstanceOnly, Category="Prologue")
    EWAPrologueStep Step = EWAPrologueStep::Breakfast;

    UPROPERTY(VisibleInstanceOnly, Category="Prologue")
    bool bInspecting = false;

    UPROPERTY(VisibleInstanceOnly, Category="Prologue")
    bool bHasSlip = false;

    UPROPERTY(Transient)
    TObjectPtr<UTextRenderComponent> Ink;

    UPROPERTY(VisibleAnywhere, Category="Interaction")
    TObjectPtr<UWAInteractionHand> RightHand;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Receiver;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Cradle;
    UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> PhoneCord;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> PenInHand;
    TWeakObjectPtr<UStaticMeshComponent> DeskPen;
    TWeakObjectPtr<ACameraActor> PhoneView;

    UPROPERTY(Transient) TObjectPtr<USkeletalMesh> HomeHand;
    UPROPERTY(Transient) TObjectPtr<USkeletalMesh> DeskHand;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HomeFrame;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HomeLeaf;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HomeKnob;
    TWeakObjectPtr<ACameraActor> DoorView;
    bool bHomeAnswered = false;

    enum class EAction : uint8 { None, Cup, Slip, Answer, Write, Unlock };
    EAction Action = EAction::None;
    UPROPERTY(VisibleInstanceOnly, Category="Prologue")
    float ActionTime = 0.f;
    bool bContact = false;

    // Relative to a fixed view at the start of the action. No camera drift on consecutive uses.
    TWeakObjectPtr<ACameraActor> ActionView;
    FTransform RestView;
    void FollowAction(const FVector& Offset, const FRotator& Look);
    void BeginAction(EAction Next);
    void TickAction(float Dt);
    void FinishAction();
    void AnimateWriting();
    void AnimatePhone();
    void PrepareDesk();
    void PreparePhone();
    void PrepareHome();
    bool CanAnswerAtHome() const;
    void MoveCup();
    void ReadSlip();
    void OpenHomeDoor();
    void LeaveRoom();
    FVector SignaturePoint() const;

    TWeakObjectPtr<AActor> Cup, Slip, Ledger, Phone, Door, Table;
    TWeakObjectPtr<ACameraActor> CloseUp;
    TWeakObjectPtr<UGameViewportClient> Viewport;
    TSharedPtr<SOverlay> Overlay;
    TSharedPtr<STextBlock> Caption, Hint;
    TSharedPtr<SBorder> CaptionBox, HintBox;
    FVector CupRest = FVector::ZeroVector;
    FVector SlipRest = FVector::ZeroVector;
    FQuat CupFacing = FQuat::Identity;
    FQuat SlipFacing = FQuat::Identity;
    bool bHome = false;
    bool bHeld = false;
    bool bTravelling = false;
    bool bPresented = false;
    float LockTime = 0.f;
    float StepTime = 0.f;
    float InspectTime = 0.f;
    float MapTime = 0.f;
    FString LastCaption, LastHint;

    void Back();
    void SetInspect(bool bNew);
    void SetStep(EWAPrologueStep Next);
    bool At(const AActor* Target, double Range) const;
    bool ReadyToLeave() const;
    const AActor* TargetActor() const;
    void Sign();
    void CreateUI();
    void AnimateProps();
};
