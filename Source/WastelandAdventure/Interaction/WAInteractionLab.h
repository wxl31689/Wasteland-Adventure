#pragma once

#include "Prologue/WAPrologue.h"
#include "WAInteractionLab.generated.h"

class ULightComponent;
class UWAInteractionComponent;

// Only selected by the independent police desk level.
UCLASS()
class AWAInteractionLabMode : public AWAPrologueMode
{
    GENERATED_BODY()
public:
    AWAInteractionLabMode();
};

UCLASS()
class AWAInteractionLabPlayer : public AWAProloguePlayer
{
    GENERATED_BODY()
public:
    AWAInteractionLabPlayer();
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    virtual void Use() override;
    virtual void ReleaseUse() override;
    virtual void UpdateUI() override;
    FName Evaluate(bool bPress);
    void RestartLab();

    UPROPERTY(VisibleAnywhere, Category="Interaction")
    TObjectPtr<UWAInteractionComponent> Interaction;

    UPROPERTY(VisibleInstanceOnly, Category="Interaction")
    int32 LampChanges = 0;

    TArray<TWeakObjectPtr<ULightComponent>> Lights;
    TSharedPtr<SOverlay> Guide;
    TSharedPtr<SBorder> Reticle;
    TSharedPtr<STextBlock> Status;
    FString LastStatus;
    bool bRestarting = false;
};
