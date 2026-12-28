#pragma once

#include "RainNight/WARainNight.h"
#include "WAWoodDoorLab.generated.h"

class AWAWoodDoor;
class AWastelandAdventureCharacter;
class UWAInteractionComponent;
class UWAInteractionHand;
class USkeletalMesh;

UENUM()
enum class EWADoorPhase : uint8
{
    Idle, Align, Reach, Return, Push, Recover, Open, Stopped
};

// Selected only by the independent I02 level. Uses the existing first-person
// player, input mappings, interaction detector and FP09 hand.
UCLASS()
class AWAWoodDoorLabMode : public AWACampusMode
{
    GENERATED_BODY()
public:
    AWAWoodDoorLabMode();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    UPROPERTY()
    TObjectPtr<USkeletalMesh> HandAsset;
    UPROPERTY()
    TObjectPtr<AWAWoodDoor> Door;
    UPROPERTY()
    TObjectPtr<AWastelandAdventureCharacter> User;
    UPROPERTY()
    TObjectPtr<APlayerController> PC;
    UPROPERTY()
    TObjectPtr<UWAInteractionComponent> Sensor;
    UPROPERTY()
    TObjectPtr<UWAInteractionHand> Hand;

    UPROPERTY(VisibleInstanceOnly, Category="Door")
    EWADoorPhase Phase = EWADoorPhase::Idle;
    UPROPERTY(VisibleInstanceOnly, Category="Door")
    float ActionTime = 0.f;
    UPROPERTY(VisibleInstanceOnly, Category="Door")
    int32 Commits = 0;
    UPROPERTY(VisibleInstanceOnly, Category="Door")
    bool bLocked = false;

    void Use();
    void ReleaseUse();
    void Cancel();
    void RestartLab();
    bool CanAct() const;
    bool MoveTo(FVector Target);
    void Advance(float DeltaSeconds);
    void DrawHand(float Time);
    void Finish(EWADoorPhase End);
    void UpdateGuide();
    FVector Stand;
    FVector BeginPosition;
    FRotator BeginLook;
    FRotator GripLook;
    float AlignSeconds = 0.f;
    float AlignTime = 0.f;
    float BlockedUntil = 0.f;
    bool bRestarting = false;
    TSharedPtr<SOverlay> Guide;
    TSharedPtr<SBorder> Reticle;
    TSharedPtr<STextBlock> Message;
    FString PreviousHint;
};
