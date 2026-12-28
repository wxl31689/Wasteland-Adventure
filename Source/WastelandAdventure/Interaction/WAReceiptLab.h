#pragma once

#include "RainNight/WARainNight.h"
#include "WAReceiptLab.generated.h"

class ACameraActor;
class AStaticMeshActor;
class AWastelandAdventureCharacter;
class UWAInteractionComponent;
class UWAInteractionHand;
class SOverlay;
class SBorder;
class STextBlock;

UENUM()
enum class EWAReceiptPhase : uint8
{
    Idle, Focusing, Lifting, Reading, Turning, Replacing, Leaving
};

// Standalone breakfast-table exercise. All state belongs to this visit to the lab.
UCLASS()
class AWAReceiptLabMode : public AWACampusMode
{
    GENERATED_BODY()

public:
    AWAReceiptLabMode();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    UPROPERTY()
    TObjectPtr<APlayerController> PC;
    UPROPERTY()
    TObjectPtr<AWastelandAdventureCharacter> User;
    UPROPERTY()
    TObjectPtr<UWAInteractionComponent> Sensor;
    UPROPERTY()
    TObjectPtr<UWAInteractionHand> Hand;
    UPROPERTY()
    TObjectPtr<AStaticMeshActor> Slip;
    UPROPERTY()
    TObjectPtr<ACameraActor> CloseUp;

    UPROPERTY(VisibleInstanceOnly, Category="Receipt")
    EWAReceiptPhase Phase = EWAReceiptPhase::Idle;
    UPROPERTY(VisibleInstanceOnly, Category="Receipt")
    float ActionTime = 0;
    UPROPERTY(VisibleInstanceOnly, Category="Receipt")
    float Turn = 0;
    UPROPERTY(VisibleInstanceOnly, Category="Receipt")
    float Zoom = 0;
    UPROPERTY(VisibleInstanceOnly, Category="Receipt")
    int32 Seen = 0;
    UPROPERTY(VisibleInstanceOnly, Category="Receipt")
    int32 Visits = 0;

    FTransform Rest;
    FRotator OldLook;
    float BlendTime = 0;
    bool bReturning = false;
    bool bBack = false;
    bool bNear = false;
    bool bZoomHeld = false;
    bool CanRead() const;
    void Use();
    void ReleaseUse();
    void ReturnSlip();
    void Magnify();
    void ReleaseZoom() { bZoomHeld = false; }
    void Advance(float Dt);
    void Pose();
    void Finish();
    void UpdateGuide();
    FName FocusAction(bool bPress);
    TSharedPtr<SOverlay> Guide;
    TSharedPtr<SBorder> Dot;
    TSharedPtr<STextBlock> Message;
    TSharedPtr<STextBlock> Translation;
    FString LastMessage;
    FString LastLine;
};
