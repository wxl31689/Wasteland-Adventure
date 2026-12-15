#pragma once

#include "RainNight/WARainNight.h"
#include "WAArrivalMode.generated.h"

class ACameraActor;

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
    TWeakObjectPtr<AActor> Tray;
    TWeakObjectPtr<ACameraActor> FallCamera;
    UPROPERTY() TObjectPtr<USpotLightComponent> Light;
    UPROPERTY() TObjectPtr<USoundWaveProcedural> Sound;
    UPROPERTY() TObjectPtr<UAudioComponent> Audio;
    TSharedPtr<SOverlay> Overlay;
    TSharedPtr<STextBlock> Caption, Hint;
    TWeakObjectPtr<UGameViewportClient> Screen;
    float Age = 0.f, Outside = 1.f, Foot = 0.f, FootAge = 1.f;
    float Low = 0.f, AudioTime = 0.f;
    bool bReadSeal = false;
    float FallStartAudio = 0.f;
    int32 Impacts = 0;
    FRandomStream Weather{198410};
    FVector Rest = FVector::ZeroVector;
};
