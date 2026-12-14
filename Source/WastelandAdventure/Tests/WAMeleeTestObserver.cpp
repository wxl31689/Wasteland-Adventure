#include "Tests/WAMeleeTestObserver.h"
#include "Components/WACombatComponent.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAStaminaComponent.h"
#include "WastelandAdventureCharacter.h"
#include "Engine/World.h"

void UWAMeleeTestObserver::ResetRecords()
{
	Starts=Hits=Finishes=CancelledFinishes=TargetChanges=Deaths=RejectedReentries=0;
	HitDamage=Spent=FirstResolveDamage=SecondResolveDamage=0; LastTargetHealth=100;
	bResolveTwiceOnStart=bReenterOnHit=bReenterOnDamage=false;
	bDestroyTargetOnStart=bDestroyTargetOnDamage=bKillOwnerOnStart=bCancelOnPayment=false;
	Target.Reset();
	StartedAtWorldTime = LastDamageAtWorldTime = -1.0;
}
void UWAMeleeTestObserver::Started(UWACombatComponent* Combat)
{
	++Starts;
	StartedAtWorldTime = Combat->GetWorld()->GetTimeSeconds();
	if (bKillOwnerOnStart && OwnerPawn.IsValid()) { OwnerPawn->GetHealthComponent()->ApplyDamage(1000); }
	if (bDestroyTargetOnStart && Target.IsValid()) { Target->Destroy(); }
	if (bResolveTwiceOnStart)
	{
		RejectedReentries += Combat->TryAttack() ? 0 : 1;
		FirstResolveDamage=Combat->ResolveAttackHit();
		SecondResolveDamage=Combat->ResolveAttackHit();
	}
}
void UWAMeleeTestObserver::Hit(UWACombatComponent* Combat, AActor* Actor, float Damage)
{
	++Hits; HitDamage+=Damage;
	if (bReenterOnHit)
	{
		RejectedReentries += Combat->TryAttack() ? 0 : 1;
		SecondResolveDamage+=Combat->ResolveAttackHit();
	}
}
void UWAMeleeTestObserver::Finished(UWACombatComponent* Combat, bool bCancelled)
{
	++Finishes; CancelledFinishes+=bCancelled ? 1 : 0;
}
void UWAMeleeTestObserver::TargetChanged(UWAHealthComponent* Health, float Previous, float Current, float Delta)
{
	++TargetChanges; LastTargetHealth=Current;
	if (Delta < 0 && Health->GetWorld()) { LastDamageAtWorldTime = Health->GetWorld()->GetTimeSeconds(); }
	if (bReenterOnDamage && Component.IsValid())
	{
		RejectedReentries += Component->TryAttack() ? 0 : 1;
		SecondResolveDamage+=Component->ResolveAttackHit();
	}
	if (bDestroyTargetOnDamage && Target.IsValid()) { Target->Destroy(); }
}
void UWAMeleeTestObserver::TargetDied(UWAHealthComponent* Health) { ++Deaths; }
void UWAMeleeTestObserver::StaminaChanged(UWAStaminaComponent* Stamina, float Previous, float Current, float Delta)
{
	if (Delta<0) { Spent-=Delta; }
	if (bCancelOnPayment && Delta<0 && Component.IsValid()) { Component->CancelAttack(); }
}
