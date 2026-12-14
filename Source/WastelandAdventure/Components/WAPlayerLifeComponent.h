#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WAPlayerLifeComponent.generated.h"
class UWAHealthComponent;
class UAnimMontage;
class AController;
class UWAPlayerLifeComponent;
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWAPlayerLifeEvent,UWAPlayerLifeComponent*,Component);
/** One pawn, explicit health reset and one cancellable world timer. No replacement pawn or replicated state. */
UCLASS(ClassGroup=(WastelandAdventure),meta=(BlueprintSpawnableComponent))
class WASTELANDADVENTURE_API UWAPlayerLifeComponent : public UActorComponent
{
	GENERATED_BODY()
public:
	UWAPlayerLifeComponent();
	UFUNCTION(BlueprintCallable,Category="Life") bool RespawnPlayer();
	UFUNCTION(BlueprintCallable,Category="Life") bool SetRespawnPoint(const FTransform& Transform);
	UFUNCTION(BlueprintPure,Category="Life") bool IsDeadLocked() const { return bDeadLocked; }
	UFUNCTION(BlueprintPure,Category="Life") float GetRespawnRemaining() const;
	UFUNCTION(BlueprintPure,Category="Life") FTransform GetRespawnPoint() const { return RespawnPoint; }
	UFUNCTION(BlueprintPure,Category="Life") int32 GetDeathCount() const { return DeathCount; }
	UFUNCTION(BlueprintPure,Category="Life") int32 GetRespawnCount() const { return RespawnCount; }
	UPROPERTY(EditDefaultsOnly,BlueprintReadOnly,Category="Life",meta=(ClampMin="0.1")) float RespawnDelay=3.0f;
	UPROPERTY(EditDefaultsOnly,BlueprintReadOnly,Category="Life") TObjectPtr<UAnimMontage> DeathMontage;
	UPROPERTY(BlueprintAssignable,Category="Life") FWAPlayerLifeEvent OnPlayerDied;
	UPROPERTY(BlueprintAssignable,Category="Life") FWAPlayerLifeEvent OnPlayerRespawned;
protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
	UFUNCTION() void OwnerDied(UWAHealthComponent* Component);
	UFUNCTION() void HealthChanged(UWAHealthComponent* Component,float Previous,float Current,float Delta);
	void TimedRespawn();
	void CompleteRespawn();
	void ReleaseInputLock();
	TWeakObjectPtr<UWAHealthComponent> Health;
	TWeakObjectPtr<AController> LockedController;
	FTransform RespawnPoint;
	FTimerHandle RespawnTimer;
	bool bDeadLocked=false,bTransitioning=false;
	int32 DeathCount=0,RespawnCount=0;
};
