#pragma once

#include "RainNight/WARainNight.h"
#include "InputCoreTypes.h"
#include "WAArrivalMode.generated.h"

class ACameraActor;
class SBorder;
class UPointLightComponent;

UENUM()
enum class EWAArrivalClue : uint8
{
    None, Seal, WetPrints, CourtyardTurn, ClinicTrail, DoorReply
};

// The four arrival spaces share one continuous world, with no travel or save-state dependency.
UCLASS()
class AWAArrivalMode : public AWACampusMode
{
    GENERATED_BODY()
public:
    AWAArrivalMode();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

    UPROPERTY(VisibleInstanceOnly, Category="Arrival")
    int32 Stage = 0;

private:
    // Chapter-local observations never gate a story stage or persist across a restart.
    UPROPERTY(VisibleInstanceOnly, Category="Arrival|Investigation")
    TArray<EWAArrivalClue> Observations;
    UPROPERTY(VisibleInstanceOnly, Category="Arrival|Investigation")
    EWAArrivalClue FocusedPrint = EWAArrivalClue::None;
    UPROPERTY(VisibleInstanceOnly, Category="Arrival|Investigation")
    bool bJournalOpen = false;
    UPROPERTY(VisibleInstanceOnly, Category="Arrival|Investigation")
    bool bWestDeduced = false;

    void BuildJournal();
    void ToggleJournal();
    void ReleaseJournal() { bJournalHeld = false; }
    void SetJournalOpen(bool bOpen);
    void RefreshJournal();
    void ChooseDirection(FKey Key);
    void ReleaseDirection(FKey Key) { HeldDirections.RemoveSingle(Key); }
    void RecordClue(EWAArrivalClue Clue);
    EWAArrivalClue FindLitPrint() const;
    void UpdateInvestigation(float Dt, FString& Cue);
    void ExaminePrint();
    TSharedPtr<SBorder> Journal;
    TSharedPtr<STextBlock> Entries, Direction;
    FString DirectionFeedback;
    TArray<FKey, TInlineAllocator<3>> HeldDirections;
    bool bJournalHeld = false;
    float FocusSeconds = 0.f;
    float ReadUntil = 0.f;

    void PlayLine(FName Tag, float Volume, float Pitch);
    void UpdateRoute(const FVector& P, float Dt);
    void Interact();
    void ToggleLight();
    // A held key can deliver repeated Pressed events in Enhanced Input.
    void ReleaseLight() { bLightHeld = false; }
    void ReleaseInteract() { bInteractHeld = false; }
    bool bLightHeld = false;
    bool bInteractHeld = false;
    void Advance(int32 Next);
    void MixAudio(float DeltaSeconds);
    bool InReach() const;
    void SetCaption(const FString& Voice, const FString& Action);
    TWeakObjectPtr<APlayerController> Player;
    TWeakObjectPtr<AActor> Tray, Door;
    TWeakObjectPtr<UPointLightComponent> HallLight;
    FVector DoorStart = FVector::ZeroVector;
    float StoryTime = 0.f, Wind = 1.f, HallPower = 0.f;
    float TreeTime = -1.f, SealTime = -1.f, HallTime = -1.f;
    float SlideTime = -1.f, SwitchTime = -1.f;
    bool bReport = false, bReply = false;
    UPROPERTY(VisibleInstanceOnly, Category="Arrival")
    bool bAtBanyan = false;
    void BeginFall();
    UPROPERTY(Transient) TObjectPtr<class UWAInteractionHand> TrayHand;
    TWeakObjectPtr<ACameraActor> TrayView;
    TWeakObjectPtr<ACameraActor> FallCamera;
    UPROPERTY() TObjectPtr<USpotLightComponent> Light;
    UPROPERTY() TObjectPtr<USoundWaveProcedural> Sound;
    UPROPERTY() TObjectPtr<UAudioComponent> Audio;
    TSharedPtr<SBorder> CaptionBox, HintBox;
    TSharedPtr<SOverlay> Overlay;
    TSharedPtr<STextBlock> Caption, Hint;
    TWeakObjectPtr<UGameViewportClient> Screen;
    float Age = 0.f, Outside = 1.f, Foot = 0.f, FootAge = 1.f;
    int64 AudioSamples = 0;
    float Low = 0.f, AudioTime = 0.f;
    float Breeze = 0.f, NextDrop = .64f, DropStart = -1.f, DropPitch = 0.f, DropPan = 0.f;
    void QueueFallAudio();
    int32 Impacts = 0;
    FRandomStream Weather{198410};
    FVector Rest = FVector::ZeroVector;
};
