#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WATrainingTarget.generated.h"
class UWAHealthComponent;
class UWAHitFeedbackComponent;
class UStaticMeshComponent;
class UTextRenderComponent;
/** Real reusable native training actor, deliberately contains no AI. */
UCLASS(Blueprintable)
class WASTELANDADVENTURE_API AWATrainingTarget : public AActor
{
	GENERATED_BODY()
public:
	AWATrainingTarget();
	UFUNCTION(BlueprintCallable,Category="Training") void ResetTarget();
	UFUNCTION(BlueprintPure,Category="Training") UWAHealthComponent* GetHealthComponent() const {return Health;}
	UFUNCTION(BlueprintPure,Category="Training") UWAHitFeedbackComponent* GetFeedbackComponent() const {return Feedback;}
	UFUNCTION(BlueprintPure,Category="Training") int32 GetDeathCount() const {return DeathCount;}
	UFUNCTION(BlueprintPure,Category="Training") UStaticMeshComponent* GetVisual() const {return Visual;}
protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Visual;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UTextRenderComponent> Label;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UWAHealthComponent> Health;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UWAHitFeedbackComponent> Feedback;
	UFUNCTION() void Changed(UWAHealthComponent* Component,float Previous,float Current,float Delta);
	UFUNCTION() void Died(UWAHealthComponent* Component);
	FTransform InitialTransform;
	int32 DeathCount=0;
};
