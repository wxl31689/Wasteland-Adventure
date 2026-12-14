#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/HUD.h"
#include "WATrainingArena.generated.h"
class AWATrainingTarget;
class AWastelandAdventureCharacter;
/** Visible isolated training area in the existing real map. No map/template or config replacement. */
UCLASS()
class WASTELANDADVENTURE_API AWATrainingArena : public AActor
{
	GENERATED_BODY()
public:
	AWATrainingArena();
	UFUNCTION(BlueprintCallable,Category="Training") bool EnterTraining(AWastelandAdventureCharacter* Player);
	UFUNCTION(BlueprintCallable,Category="Training") void ResetTargets();
	UFUNCTION(BlueprintPure,Category="Training") AWATrainingTarget* GetTarget() const {return Target;}
protected:
	virtual void BeginPlay() override;
private:
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Scene;
	UPROPERTY() TObjectPtr<AWATrainingTarget> Target;
};
UCLASS()
class WASTELANDADVENTURE_API AWATrainingHUD : public AHUD
{
	GENERATED_BODY()
public:
	virtual void DrawHUD() override;
};
