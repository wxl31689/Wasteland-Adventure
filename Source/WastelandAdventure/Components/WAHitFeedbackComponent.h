#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WAHitFeedbackComponent.generated.h"
class UWAHealthComponent;
class UAnimMontage;
class UMaterialInstanceDynamic;
class UMeshComponent;
class UWAHitFeedbackComponent;
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWAHitFeedbackEvent,UWAHitFeedbackComponent*,Component,float,Damage);
/** Presentation observes committed HP deltas; never applies damage or charges stamina. */
UCLASS(ClassGroup=(WastelandAdventure),meta=(BlueprintSpawnableComponent))
class WASTELANDADVENTURE_API UWAHitFeedbackComponent : public UActorComponent
{
	GENERATED_BODY()
public:
	UWAHitFeedbackComponent();
	UFUNCTION(BlueprintCallable,Category="Combat|Feedback") void ClearFeedback();
	UFUNCTION(BlueprintPure,Category="Combat|Feedback") bool IsReacting() const { return bReacting; }
	UFUNCTION(BlueprintPure,Category="Combat|Feedback") int32 GetFeedbackCount() const { return FeedbackCount; }
	UPROPERTY(BlueprintAssignable,Category="Combat|Feedback") FWAHitFeedbackEvent OnHitFeedback;
	UPROPERTY(EditDefaultsOnly,BlueprintReadOnly,Category="Combat|Feedback") TObjectPtr<UAnimMontage> HitMontage;
	UPROPERTY(EditDefaultsOnly,BlueprintReadOnly,Category="Combat|Feedback",meta=(ClampMin="0.01")) float FeedbackDuration=0.20f;
protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
	UFUNCTION() void HealthChanged(UWAHealthComponent* Component,float Previous,float Current,float Delta);
	TWeakObjectPtr<UWAHealthComponent> Health;
	TWeakObjectPtr<UMeshComponent> Visual;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> FlashMaterial;
	FTimerHandle FeedbackTimer;
	int32 FeedbackCount=0;
	bool bReacting=false;
};
