#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "WARainNight.generated.h"

class UCameraComponent;
class USpotLightComponent;
class USoundWaveProcedural;
class UAudioComponent;
class SBorder;
class STextBlock;
class SOverlay;
class UGameViewportClient;

UCLASS()
class AWARainMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AWARainMode();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
};

// Free exploration uses the project's existing character and input mappings.
UCLASS()
class AWACampusMode : public AWARainMode
{
    GENERATED_BODY()
public:
    AWACampusMode();
    virtual void BeginPlay() override;
    virtual void RestartPlayer(AController* NewPlayer) override;

protected:
    bool bPracticeEnabled = true;
    bool IsFirstPerson() const { return bFirstPerson; }

private:
    void ToggleView();
    void ReleaseView() { bViewHeld = false; }
    bool bViewHeld = false;
    void ApplyView();
    void ResetPractice();
    TWeakObjectPtr<AActor> Practice;
    bool bFirstPerson = true;
    float OriginalArmLength = 400.f;
    FVector OriginalOffset = FVector::ZeroVector;
    bool bCameraLag = true;
};

// This pawn and the story are scoped to the night map. No permanent inventory or save state.
UCLASS()
class AWARainWitness : public ACharacter
{
    GENERATED_BODY()
public:
    AWARainWitness();
    virtual void Tick(float DeltaSeconds) override;
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;

    UFUNCTION(BlueprintCallable, Category="Night")
    void ReadOrAnswer(int32 Answer = 0);

    UFUNCTION(BlueprintCallable, Category="Night")
    void ToggleLamp();

    UFUNCTION(BlueprintCallable, Category="Night")
    void ResetStory();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Night")
    int32 Beat = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Night")
    int32 Ending = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Night")
    int32 Echoes = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Night")
    int32 EvidencePage = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Night")
    bool bComparedRecords = false;

    UFUNCTION(BlueprintCallable, Category="Night")
    void CloseEvidence();

private:
    void ShowEvidence(int32 Page);
    bool HandleEvidence(int32 Answer);
    TSharedPtr<SBorder> EvidenceCard;
    TSharedPtr<STextBlock> EvidenceText;
    uint8 ReadCopies = 0;
    UPROPERTY() TObjectPtr<UCameraComponent> Eye;
    UPROPERTY() TObjectPtr<USpotLightComponent> Torch;
    UPROPERTY() TObjectPtr<USoundWaveProcedural> Ambience;
    UPROPERTY() TObjectPtr<UAudioComponent> Speaker;

    void Enter(int32 Index);
    void BuildOverlay();
    void UpdateOverlay();
    void QueueSound();
    void Interact() { ReadOrAnswer(); }
    void First() { ReadOrAnswer(1); }
    void Second() { ReadOrAnswer(2); }
    void Third() { ReadOrAnswer(3); }
    UPROPERTY(VisibleInstanceOnly, Category="Night")
    int32 LookSensitivity = 100;
    float SensitivityHintTime = 0.f;
    void AdjustLookSensitivity(int32 Change);
    void FasterLook() { AdjustLookSensitivity(10); }
    void SlowerLook() { AdjustLookSensitivity(-10); }
    void Help() { bHelp = !bHelp; }
    bool CanReach() const;
    TSharedPtr<SOverlay> Layer;
    TSharedPtr<STextBlock> Title, Line, Prompt, Guide;
    TWeakObjectPtr<UGameViewportClient> Viewport;
    int32 NextBeat = INDEX_NONE;
    float Age = 0, TimeLeft = 0, SoundTime = 0, HitTime = -1, Stride = 0;
    bool bLamp = true, bHelp = true;
    FRandomStream Noise{1984};
};
