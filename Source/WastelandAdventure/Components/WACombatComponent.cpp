#include "Components/WACombatComponent.h"

#include "Components/WAHealthComponent.h"
#include "Components/WAHitFeedbackComponent.h"
#include "Components/WAStaminaComponent.h"
#include "Components/PrimitiveComponent.h"
#include "WastelandAdventureCharacter.h"
#include "WastelandAdventure.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameFramework/DamageType.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Templates/UnrealTemplate.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/Skeleton.h"
#include "Components/SkeletalMeshComponent.h"
#include "AnimNotifies/AnimNotify_PlayMontageNotify.h"

UWACombatComponent::UWACombatComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
	bAutoActivate = true;
	SetIsReplicatedByDefault(false);
}

void UWACombatComponent::BeginPlay()
{
	Super::BeginPlay();
	if (ACharacter* Character = Cast<ACharacter>(GetOwner()))
	{
		Character->MovementModeChangedDelegate.AddUniqueDynamic(this, &UWACombatComponent::HandleMovementModeChanged);
	}
	if (AActor* Owner = GetOwner())
	{
		BoundHealth = Owner->FindComponentByClass<UWAHealthComponent>();
		if (BoundHealth.IsValid())
		{
			BoundHealth->OnDeath.AddUniqueDynamic(this, &UWACombatComponent::HandleOwnerDeath);
		}
	}
}

void UWACombatComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	CancelAttack();
	if (ACharacter* Character = Cast<ACharacter>(GetOwner()))
	{
		Character->MovementModeChangedDelegate.RemoveDynamic(this, &UWACombatComponent::HandleMovementModeChanged);
	}
	if (BoundHealth.IsValid())
	{
		BoundHealth->OnDeath.RemoveDynamic(this, &UWACombatComponent::HandleOwnerDeath);
	}
	BoundHealth.Reset();
	NextAttackTime = 0.0;
	Super::EndPlay(EndPlayReason);
}

bool UWACombatComponent::HasValidSettings() const
{
	return FMath::IsFinite(BaseAttackDamage) && BaseAttackDamage > 0.0f
		&& FMath::IsFinite(AttackRange) && AttackRange > 0.0f
		&& FMath::IsFinite(AttackRadius) && AttackRadius > 0.0f && AttackRadius <= AttackRange * 0.5f
		&& FMath::IsFinite(AttackCooldown) && AttackCooldown >= 0.0f
		&& FMath::IsFinite(AttackStaminaCost) && AttackStaminaCost >= 0.0f
		&& AttackTraceChannel.GetValue() < ECC_MAX;
}

bool UWACombatComponent::HasValidOwnerState() const
{
	const AActor* Owner = GetOwner();
	const UWorld* World = GetWorld();
	if (!IsValid(Owner) || !World || !World->IsGameWorld() || !HasBegunPlay() || !IsRegistered() || !IsActive()) { return false; }
	const APawn* Pawn = Cast<APawn>(Owner);
	if (!Pawn || !IsValid(Pawn->GetController()) || Pawn->GetController()->IsMoveInputIgnored()) { return false; }
	const UWAHealthComponent* Health = Owner->FindComponentByClass<UWAHealthComponent>();
	if (!IsValid(Health) || !Health->HasBegunPlay() || !Health->IsRegistered() || Health->IsDead()) { return false; }
	if (const ACharacter* Character = Cast<ACharacter>(Owner))
	{
		const UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
		if (!Movement || !Movement->IsActive() || !Movement->IsMovingOnGround() || Character->bPressedJump) { return false; }
	}
	if (const AWastelandAdventureCharacter* Character = Cast<AWastelandAdventureCharacter>(Owner))
	{
		if (Character->IsDodging() || Character->GetHitFeedbackComponent()->IsReacting()) { return false; }
	}
	return !Owner->GetActorLocation().ContainsNaN() && !Owner->GetActorForwardVector().GetSafeNormal2D().IsNearlyZero();
}

float UWACombatComponent::GetAttackCooldownRemaining() const
{
	return GetWorld() ? static_cast<float>(FMath::Max(0.0, NextAttackTime - GetWorld()->GetTimeSeconds())) : 0.0f;
}

bool UWACombatComponent::CanAttack() const
{
	if (bExecutingAttack || bIsAttacking || !HasValidSettings() || !HasValidOwnerState() || GetAttackCooldownRemaining() > 0.0f || !CanPlayAttackAnimation()) { return false; }
	const UWAStaminaComponent* Stamina = GetOwner()->FindComponentByClass<UWAStaminaComponent>();
	return IsValid(Stamina) && Stamina->HasBegunPlay() && Stamina->IsRegistered() && Stamina->CanAffordStamina(AttackStaminaCost);
}

bool UWACombatComponent::TryAttack()
{
	if (!CanAttack()) { return false; }
	TGuardValue<bool> ExecutionGuard(bExecutingAttack, true);
	bIsAttacking = true;
	bAttackCancelled = false;
	bHitWindowOpen = false; // Stamina events must not open the damage window before payment commits.
	bHitResolved = false;
	// Confirm playback before committing resources. No frame is advanced inside this synchronous request.
	if (!StartAttackAnimation() || bAttackCancelled || !HasValidOwnerState() || !IsAttackAnimationPlaying())
	{
		StopAttackAnimation(0.0f);
		bIsAttacking = false;
		return false;
	}
	UWAStaminaComponent* Stamina = GetOwner()->FindComponentByClass<UWAStaminaComponent>();
	if (!Stamina->TryConsumeStamina(AttackStaminaCost))
	{
		StopAttackAnimation(0.0f);
		bIsAttacking = false;
		return false;
	}

	// Payment is the acceptance point. Later interruption retains the same fee and cooldown as a miss.
	if (GetWorld()) { NextAttackTime = GetWorld()->GetTimeSeconds() + AttackCooldown; }
	LastHitActor.Reset();
	LastAppliedDamage = 0.0f;
	if (!bAttackCancelled && HasValidOwnerState())
	{
		if (AWastelandAdventureCharacter* Character = Cast<AWastelandAdventureCharacter>(GetOwner()))
		{
			Character->StopSprint(); // A paid attack ends sprint; rejected requests preserve it.
		}
		OnAttackStarted.Broadcast(this);
	}
	if (bAttackCancelled || !HasValidOwnerState() || !IsAttackAnimationPlaying())
	{
		StopAttackAnimation(0.08f);
		FinishAttack(true);
	}
	UE_LOG(LogWastelandAdventure, Log, TEXT("MELEE_ATTACK_ACCEPTED instance=%d cost=%.2f cooldown=%.3f damage_deferred_to_notify=true"), AttackMontageInstanceId, AttackStaminaCost, GetAttackCooldownRemaining());
	return true;
}

float UWACombatComponent::ResolveAttackHit()
{
	if (!bIsAttacking || !bHitWindowOpen || bHitResolved || bAttackCancelled) { return 0.0f; }
	bHitResolved = true; // Consume this swing's single hit window before queries or damage/event callbacks.
	if (!HasValidSettings() || !HasValidOwnerState()) { return 0.0f; }

	AActor* Owner = GetOwner();
	const FVector Origin = Owner->GetActorLocation();
	const FVector Forward = Owner->GetActorForwardVector().GetSafeNormal2D();
	// Endpoints include the radius in the configured reach: the sphere never extends past AttackRange.
	const FVector Start = Origin + Forward * AttackRadius;
	const FVector End = Origin + Forward * (AttackRange - AttackRadius);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(WAMeleeAttack), false, Owner);
	FHitResult Hit;
	if (!GetWorld()->SweepSingleByChannel(Hit, Start, End, FQuat::Identity, AttackTraceChannel,
		FCollisionShape::MakeSphere(AttackRadius), Params)) { return 0.0f; }

	// The first blocking object wins. A wall or invalid target stops the swing rather than being skipped.
	AActor* Target = Hit.GetActor();
	if (!IsValid(Target) || Target == Owner || !Target->CanBeDamaged()) { return 0.0f; }
	TWeakObjectPtr<UWAHealthComponent> TargetHealth = Target->FindComponentByClass<UWAHealthComponent>();
	if (!TargetHealth.IsValid() || !TargetHealth->HasBegunPlay() || !TargetHealth->IsRegistered() || TargetHealth->IsDead()) { return 0.0f; }
	// Initial overlaps can select a target behind a thin wall. Confirm an unobstructed line to its collision bounds.
	const UPrimitiveComponent* HitComponent = Hit.GetComponent();
	if (!IsValid(HitComponent)) { return 0.0f; }
	FHitResult OcclusionHit;
	if (GetWorld()->LineTraceSingleByChannel(OcclusionHit, Origin, HitComponent->Bounds.Origin, AttackTraceChannel, Params)
		&& OcclusionHit.GetActor() != Target) { return 0.0f; }
	const float Before = TargetHealth->GetCurrentHealth();
	LastHitActor = Target;
	APawn* OwnerPawn = Cast<APawn>(Owner);
	// Exactly one engine entry; its AnyDamage adapter is the only path into the existing health component.
	UGameplayStatics::ApplyDamage(Target, BaseAttackDamage, OwnerPawn ? OwnerPawn->GetController() : nullptr, Owner, UDamageType::StaticClass());
	if (TargetHealth.IsValid())
	{
		LastAppliedDamage = FMath::Clamp(Before - TargetHealth->GetCurrentHealth(), 0.0f, BaseAttackDamage);
	}
	if (LastAppliedDamage > 0.0f && LastHitActor.IsValid() && IsValid(this))
	{
		OnAttackHit.Broadcast(this, LastHitActor.Get(), LastAppliedDamage);
	}
	return LastAppliedDamage;
}

void UWACombatComponent::CancelAttack()
{
	StopAttackAnimation(0.08f);
	if (!bIsAttacking) { return; }
	bAttackCancelled = true;
	bHitWindowOpen = false;
	if (!bExecutingAttack) { FinishAttack(true); }
}

void UWACombatComponent::HandleOwnerDeath(UWAHealthComponent* Health)
{
	CancelAttack();
}

bool UWACombatComponent::IsAttackAnimationPlaying() const
{
	if (!AttackAnimInstance.IsValid() || AttackMontageInstanceId == INDEX_NONE) { return false; }
	const FAnimMontageInstance* Instance = AttackAnimInstance->GetActiveInstanceForMontage(AttackMontage);
	return Instance && Instance->GetInstanceID() == AttackMontageInstanceId && Instance->IsPlaying();
}

bool UWACombatComponent::CanPlayAttackAnimation() const
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	const USkeletalMeshComponent* Mesh = Character ? Character->GetMesh() : nullptr;
	const UAnimInstance* Animation = Mesh ? Mesh->GetAnimInstance() : nullptr;
	if (!IsValid(AttackMontage) || !Animation || !IsValid(Mesh->GetSkeletalMeshAsset()) || !FMath::IsFinite(AttackAnimationPlayRate) || AttackAnimationPlayRate <= 0.0f
		|| !AttackMontage->GetSkeleton() || !AttackMontage->GetSkeleton()->IsCompatibleMesh(Mesh->GetSkeletalMeshAsset())
		|| AttackMontage->HasRootMotion() || AttackMontage->GetPlayLength() <= 0.0f
		|| AttackMontage->SlotAnimTracks.Num() != 1 || AttackMontage->SlotAnimTracks[0].SlotName != TEXT("DefaultSlot")) { return false; }
	bool bHasHitEvent = false;
	for (const FAnimNotifyEvent& Event : AttackMontage->Notifies)
	{
		if (const UAnimNotify_PlayMontageNotify* Notify = Cast<UAnimNotify_PlayMontageNotify>(Event.Notify))
		{
			bHasHitEvent |= Notify->GetNotifyName() == TEXT("AttackHitCheck") && Event.GetTime() > 0.0f && Event.GetTime() < AttackMontage->GetPlayLength();
		}
	}
	return bHasHitEvent && !IsAttackAnimationPlaying();
}

bool UWACombatComponent::StartAttackAnimation()
{
	if (!CanPlayAttackAnimation()) { return false; }
	StopAttackAnimation(0.0f);
	ACharacter* Character = CastChecked<ACharacter>(GetOwner());
	UAnimInstance* Animation = Character->GetMesh()->GetAnimInstance();
	const float Played = Animation->Montage_Play(AttackMontage, AttackAnimationPlayRate);
	FAnimMontageInstance* Instance = Animation->GetActiveInstanceForMontage(AttackMontage);
	if (!FMath::IsFinite(Played) || Played <= 0.0f || !Instance) { return false; }
	AttackAnimInstance = Animation;
	AttackMontageInstanceId = Instance->GetInstanceID();
	Animation->OnPlayMontageNotifyBegin.AddUniqueDynamic(this, &UWACombatComponent::HandleAttackHitNotify);
	FOnMontageBlendingOutStarted BlendOut;
	BlendOut.BindUObject(this, &UWACombatComponent::HandleAttackBlendOut, AttackMontageInstanceId);
	Animation->Montage_SetBlendingOutDelegate(BlendOut, AttackMontage);
	FOnMontageEnded End;
	End.BindUObject(this, &UWACombatComponent::HandleAttackEnded, AttackMontageInstanceId);
	Animation->Montage_SetEndDelegate(End, AttackMontage);
	UE_LOG(LogWastelandAdventure, Log, TEXT("ATTACK_MONTAGE_START instance=%d asset=%s rate=%.3f length=%.3f damage_timing=montage_notify"),
		AttackMontageInstanceId, *GetNameSafe(AttackMontage), AttackAnimationPlayRate, AttackMontage->GetPlayLength());
	return true;
}

void UWACombatComponent::StopAttackAnimation(float BlendOutTime)
{
	UAnimInstance* Animation = AttackAnimInstance.Get();
	FAnimMontageInstance* Instance = Animation ? Animation->GetActiveInstanceForMontage(AttackMontage) : nullptr;
	const bool bOwned = Instance && Instance->GetInstanceID() == AttackMontageInstanceId;
	if (Animation) { Animation->OnPlayMontageNotifyBegin.RemoveDynamic(this, &UWACombatComponent::HandleAttackHitNotify); }
	AttackAnimInstance.Reset();
	AttackMontageInstanceId = INDEX_NONE;
	if (bOwned)
	{
		FOnMontageBlendingOutStarted NoBlendOut;
		FOnMontageEnded NoEnd;
		Animation->Montage_SetBlendingOutDelegate(NoBlendOut, AttackMontage);
		Animation->Montage_SetEndDelegate(NoEnd, AttackMontage);
		Animation->Montage_Stop(BlendOutTime, AttackMontage);
	}
}

void UWACombatComponent::HandleAttackBlendOut(UAnimMontage* Montage, bool bInterrupted, int32 InstanceId)
{
	if (InstanceId != AttackMontageInstanceId || Montage != AttackMontage) { return; }
	bHitWindowOpen = false;
	if (bInterrupted)
	{
		bAttackCancelled = true;
		if (!bExecutingAttack) { FinishAttack(true); }
	}
	UE_LOG(LogWastelandAdventure, Log, TEXT("ATTACK_MONTAGE_BLEND_OUT instance=%d interrupted=%d"), InstanceId, bInterrupted);
}

void UWACombatComponent::HandleAttackEnded(UAnimMontage* Montage, bool bInterrupted, int32 InstanceId)
{
	if (InstanceId != AttackMontageInstanceId || Montage != AttackMontage) { return; }
	if (AttackAnimInstance.IsValid()) { AttackAnimInstance->OnPlayMontageNotifyBegin.RemoveDynamic(this, &UWACombatComponent::HandleAttackHitNotify); }
	AttackAnimInstance.Reset();
	AttackMontageInstanceId = INDEX_NONE;
	if (!bExecutingAttack) { FinishAttack(bInterrupted || bAttackCancelled); }
	UE_LOG(LogWastelandAdventure, Log, TEXT("ATTACK_MONTAGE_END instance=%d interrupted=%d"), InstanceId, bInterrupted);
}

void UWACombatComponent::HandleMovementModeChanged(ACharacter* Character, EMovementMode PreviousMode, uint8 PreviousCustomMode)
{
	if (Character == GetOwner() && !Character->GetCharacterMovement()->IsMovingOnGround()) { CancelAttack(); }
}

void UWACombatComponent::FinishAttack(bool bCancelled)
{
	if (!bIsAttacking) { return; }
	bIsAttacking = false;
	bHitWindowOpen = false;
	bAttackCancelled |= bCancelled;
	TGuardValue<bool> Guard(bExecutingAttack, true);
	UE_LOG(LogWastelandAdventure, Log, TEXT("MELEE_ATTACK_FINISHED cancelled=%d damage=%.2f target=%s cooldown=%.3f"), bAttackCancelled, LastAppliedDamage, *GetNameSafe(LastHitActor.Get()), GetAttackCooldownRemaining());
	if (IsValid(this)) { OnAttackFinished.Broadcast(this, bAttackCancelled); }
}

void UWACombatComponent::HandleAttackHitNotify(FName NotifyName, const FBranchingPointNotifyPayload& Payload)
{
	if (NotifyName != TEXT("AttackHitCheck") || bExecutingAttack || !bIsAttacking || bAttackCancelled || bHitResolved
		|| Payload.MontageInstanceID != AttackMontageInstanceId || Payload.SequenceAsset != AttackMontage || !IsAttackAnimationPlaying()) { return; }
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (!Character || Payload.SkelMeshComponent != Character->GetMesh() || Character->GetMesh()->GetAnimInstance() != AttackAnimInstance.Get()) { return; }
	bool bValidEvent = false;
	const FAnimMontageInstance* Instance = AttackAnimInstance->GetActiveInstanceForMontage(AttackMontage);
	for (const FAnimNotifyEvent& Event : AttackMontage->Notifies)
	{
		if (&Event == Payload.NotifyEvent && Event.Notify && Event.Notify->GetNotifyName() == TEXT("AttackHitCheck"))
		{
			bValidEvent = Instance && Instance->GetPosition() + 0.0002f >= Event.GetTriggerTime();
		}
	}
	if (!bValidEvent) { return; }
	if (!HasValidOwnerState()) { CancelAttack(); return; }
	const float NotifyPosition = Instance->GetPosition(); // Damage callbacks may stop and destroy this montage instance.
	{
		TGuardValue<bool> Guard(bExecutingAttack, true);
		bHitWindowOpen = true;
		const float Damage = ResolveAttackHit();
		bHitWindowOpen = false;
		UE_LOG(LogWastelandAdventure, Log, TEXT("ATTACK_HIT_NOTIFY instance=%d animation_position=%.6f damage=%.2f stamina_cost=0"), Payload.MontageInstanceID, NotifyPosition, Damage);
	}
	if (bAttackCancelled || !HasValidOwnerState()) { CancelAttack(); }
}

void UWACombatComponent::ResetForRespawn()
{
	if (bExecutingAttack) { return; }
	CancelAttack();
	NextAttackTime=0;
	LastHitActor.Reset();
	LastAppliedDamage=0;
}
