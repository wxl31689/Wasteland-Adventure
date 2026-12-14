#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "WAMeleeTestObserver.generated.h"

class UWACombatComponent;
class UWAHealthComponent;
class UWAStaminaComponent;
class AWastelandAdventureCharacter;

/** Transient automation delegate receiver; gameplay never creates this object. */
UCLASS(Transient, NotBlueprintable)
class UWAMeleeTestObserver : public UObject
{
	GENERATED_BODY()
public:
	UFUNCTION() void Started(UWACombatComponent* Combat);
	UFUNCTION() void Hit(UWACombatComponent* Combat, AActor* Actor, float Damage);
	UFUNCTION() void Finished(UWACombatComponent* Combat, bool bCancelled);
	UFUNCTION() void TargetChanged(UWAHealthComponent* Health, float Previous, float Current, float Delta);
	UFUNCTION() void TargetDied(UWAHealthComponent* Health);
	UFUNCTION() void StaminaChanged(UWAStaminaComponent* Stamina, float Previous, float Current, float Delta);
	void ResetRecords();
	double StartedAtWorldTime = -1.0, LastDamageAtWorldTime = -1.0;
	TWeakObjectPtr<AWastelandAdventureCharacter> OwnerPawn;
	TWeakObjectPtr<AActor> Target;
	TWeakObjectPtr<UWACombatComponent> Component;
	int32 Starts=0, Hits=0, Finishes=0, CancelledFinishes=0, TargetChanges=0, Deaths=0, RejectedReentries=0;
	float HitDamage=0, LastTargetHealth=100, Spent=0, FirstResolveDamage=0, SecondResolveDamage=0;
	bool bResolveTwiceOnStart=false, bReenterOnHit=false, bReenterOnDamage=false;
	bool bDestroyTargetOnStart=false, bDestroyTargetOnDamage=false, bKillOwnerOnStart=false, bCancelOnPayment=false;
};
