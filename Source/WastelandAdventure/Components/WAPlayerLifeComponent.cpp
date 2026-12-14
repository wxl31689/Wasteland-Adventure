#include "Components/WAPlayerLifeComponent.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAStaminaComponent.h"
#include "Components/WACombatComponent.h"
#include "Components/WAHitFeedbackComponent.h"
#include "WastelandAdventureCharacter.h"
#include "WastelandAdventure.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"
#include "Engine/World.h"
#include "Templates/UnrealTemplate.h"
UWAPlayerLifeComponent::UWAPlayerLifeComponent(){PrimaryComponentTick.bCanEverTick=false;SetIsReplicatedByDefault(false);}
void UWAPlayerLifeComponent::BeginPlay()
{
	Super::BeginPlay();RespawnPoint=GetOwner()->GetActorTransform();Health=GetOwner()->FindComponentByClass<UWAHealthComponent>();
	if(Health.IsValid()){Health->OnDeath.AddUniqueDynamic(this,&UWAPlayerLifeComponent::OwnerDied);Health->OnHealthChanged.AddUniqueDynamic(this,&UWAPlayerLifeComponent::HealthChanged);}
}
bool UWAPlayerLifeComponent::SetRespawnPoint(const FTransform& Transform)
{
	if(bDeadLocked||Transform.ContainsNaN()||Transform.GetScale3D().IsNearlyZero()){return false;}RespawnPoint=Transform;return true;
}
void UWAPlayerLifeComponent::OwnerDied(UWAHealthComponent* Component)
{
	AWastelandAdventureCharacter* P=Cast<AWastelandAdventureCharacter>(GetOwner());
	if(!P||Component!=Health.Get()||!Component->IsDead()||bDeadLocked){return;}
	bDeadLocked=true;++DeathCount;P->ResetTransientActions();P->GetHitFeedbackComponent()->ClearFeedback();P->GetStaminaComponent()->SetRecoverySuspended(true);
	P->ConsumeMovementInputVector();P->GetCharacterMovement()->StopMovementImmediately();P->GetCharacterMovement()->DisableMovement();
	if(AController* Controller=P->GetController()){LockedController=Controller;Controller->SetIgnoreMoveInput(true);Controller->SetIgnoreLookInput(true);}
	if(DeathMontage&&P->GetMesh()->GetAnimInstance()){P->GetMesh()->GetAnimInstance()->Montage_Play(DeathMontage);}
	const float Delay=FMath::IsFinite(RespawnDelay)?FMath::Clamp(RespawnDelay,0.1f,60.0f):3.0f;
	GetWorld()->GetTimerManager().SetTimer(RespawnTimer,this,&UWAPlayerLifeComponent::TimedRespawn,Delay,false);
	UE_LOG(LogWastelandAdventure,Log,TEXT("PLAYER_DEATH count=%d respawn_delay=%.3f"),DeathCount,Delay);OnPlayerDied.Broadcast(this);
}
void UWAPlayerLifeComponent::TimedRespawn(){RespawnPlayer();}
bool UWAPlayerLifeComponent::RespawnPlayer()
{
	AWastelandAdventureCharacter* P=Cast<AWastelandAdventureCharacter>(GetOwner());
	if(!P||!bDeadLocked||bTransitioning||!Health.IsValid()){return false;}
	TGuardValue<bool> Guard(bTransitioning,true);
	if(!P->TeleportTo(RespawnPoint.GetLocation(),RespawnPoint.Rotator(),false,false))
	{
		// A blocked point never revives inside geometry. Keep the same dead pawn and retry safely.
		GetWorld()->GetTimerManager().SetTimer(RespawnTimer,this,&UWAPlayerLifeComponent::TimedRespawn,0.25f,false);return false;
	}
	Health->ResetHealth();
	if(Health->IsDead()){return false;}
	CompleteRespawn();return true;
}
void UWAPlayerLifeComponent::HealthChanged(UWAHealthComponent* Component,float Previous,float Current,float Delta)
{
	// Preserve the 3.1 explicit ResetHealth contract, including reset invoked by Blueprint/tests.
	if(Component==Health.Get()&&bDeadLocked&&Current>0&&!Component->IsDead()&&!bTransitioning){CompleteRespawn();}
}
void UWAPlayerLifeComponent::ReleaseInputLock()
{
	if(LockedController.IsValid()){LockedController->SetIgnoreMoveInput(false);LockedController->SetIgnoreLookInput(false);}LockedController.Reset();
}
void UWAPlayerLifeComponent::CompleteRespawn()
{
	AWastelandAdventureCharacter* P=Cast<AWastelandAdventureCharacter>(GetOwner());if(!P||!bDeadLocked){return;}
	GetWorld()->GetTimerManager().ClearTimer(RespawnTimer);bDeadLocked=false;
	P->ResetTransientActions();P->GetCombatComponent()->ResetForRespawn();P->GetHitFeedbackComponent()->ClearFeedback();
	if(P->GetMesh()->GetAnimInstance()&&DeathMontage){P->GetMesh()->GetAnimInstance()->Montage_Stop(0.05f,DeathMontage);}
	P->GetStaminaComponent()->SetRecoverySuspended(false);P->GetStaminaComponent()->ResetStamina();
	P->GetCharacterMovement()->StopMovementImmediately();P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);ReleaseInputLock();
	if(APlayerController* PC=Cast<APlayerController>(P->GetController())){PC->FlushPressedKeys();PC->SetControlRotation(RespawnPoint.Rotator());}
	++RespawnCount;UE_LOG(LogWastelandAdventure,Log,TEXT("PLAYER_RESPAWN count=%d hp=%.1f stamina=%.1f position=%s"),RespawnCount,Health->GetCurrentHealth(),P->GetStaminaComponent()->GetCurrentStamina(),*P->GetActorLocation().ToString());OnPlayerRespawned.Broadcast(this);
}
float UWAPlayerLifeComponent::GetRespawnRemaining() const{return GetWorld()?FMath::Max(0.0f,GetWorld()->GetTimerManager().GetTimerRemaining(RespawnTimer)):0.0f;}
void UWAPlayerLifeComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	if(GetWorld()){GetWorld()->GetTimerManager().ClearTimer(RespawnTimer);}ReleaseInputLock();
	if(Health.IsValid()){Health->OnDeath.RemoveDynamic(this,&UWAPlayerLifeComponent::OwnerDied);Health->OnHealthChanged.RemoveDynamic(this,&UWAPlayerLifeComponent::HealthChanged);}Super::EndPlay(Reason);
}
