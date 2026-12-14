#include "Components/WAHitFeedbackComponent.h"
#include "Components/WAHealthComponent.h"
#include "Components/WACombatComponent.h"
#include "WastelandAdventureCharacter.h"
#include "WastelandAdventure.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "TimerManager.h"
#include "Engine/World.h"
UWAHitFeedbackComponent::UWAHitFeedbackComponent(){PrimaryComponentTick.bCanEverTick=false;SetIsReplicatedByDefault(false);}
void UWAHitFeedbackComponent::BeginPlay()
{
	Super::BeginPlay();
	Health=GetOwner()->FindComponentByClass<UWAHealthComponent>();
	if(Health.IsValid()){Health->OnHealthChanged.AddUniqueDynamic(this,&UWAHitFeedbackComponent::HealthChanged);}
	if(UStaticMeshComponent* Mesh=GetOwner()->FindComponentByClass<UStaticMeshComponent>())
	{
		Visual=Mesh;FlashMaterial=Mesh->CreateDynamicMaterialInstance(0);ClearFeedback();
	}
}
void UWAHitFeedbackComponent::HealthChanged(UWAHealthComponent* Component,float Previous,float Current,float Delta)
{
	if(Component!=Health.Get()){return;}
	if(Delta>=0){if(Current>0){ClearFeedback();}return;}
	++FeedbackCount;
	if(AWastelandAdventureCharacter* P=Cast<AWastelandAdventureCharacter>(GetOwner()))
	{
		P->GetCombatComponent()->CancelAttack();P->CancelDodge();P->StopSprint();
		if(!Component->IsDead()&&HitMontage&&P->GetMesh()->GetAnimInstance())
		{
			P->GetMesh()->GetAnimInstance()->Montage_Play(HitMontage);
		}
	}
	bReacting=!Component->IsDead();
	if(FlashMaterial){FlashMaterial->SetVectorParameterValue(TEXT("Color"),Component->IsDead()?FLinearColor(0.08f,0.08f,0.08f):FLinearColor(1.0f,0.05f,0.02f));}
	GetWorld()->GetTimerManager().ClearTimer(FeedbackTimer);
	if(bReacting){GetWorld()->GetTimerManager().SetTimer(FeedbackTimer,this,&UWAHitFeedbackComponent::ClearFeedback,FMath::IsFinite(FeedbackDuration)?FMath::Clamp(FeedbackDuration,0.01f,1.0f):0.2f,false);}
	UE_LOG(LogWastelandAdventure,Log,TEXT("HIT_FEEDBACK actor=%s count=%d damage=%.2f hp=%.2f dead=%d"),*GetNameSafe(GetOwner()),FeedbackCount,-Delta,Current,Component->IsDead());
	OnHitFeedback.Broadcast(this,-Delta);
}
void UWAHitFeedbackComponent::ClearFeedback()
{
	if(GetWorld()){GetWorld()->GetTimerManager().ClearTimer(FeedbackTimer);}
	bReacting=false;
	if(FlashMaterial){FlashMaterial->SetVectorParameterValue(TEXT("Color"),Health.IsValid()&&Health->IsDead()?FLinearColor(0.08f,0.08f,0.08f):FLinearColor(0.1f,0.65f,0.8f));}
	if(AWastelandAdventureCharacter* P=Cast<AWastelandAdventureCharacter>(GetOwner()))
	{
		if(HitMontage&&P->GetMesh()->GetAnimInstance()){P->GetMesh()->GetAnimInstance()->Montage_Stop(0.05f,HitMontage);}
	}
}
void UWAHitFeedbackComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	ClearFeedback();if(Health.IsValid()){Health->OnHealthChanged.RemoveDynamic(this,&UWAHitFeedbackComponent::HealthChanged);}Super::EndPlay(Reason);
}
