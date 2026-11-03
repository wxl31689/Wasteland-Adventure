#include "Components/WACombatComponent.h"

#include "Components/WAHealthComponent.h"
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

UWACombatComponent::UWACombatComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
	bAutoActivate = true;
	SetIsReplicatedByDefault(false);
}

void UWACombatComponent::BeginPlay()
{
	Super::BeginPlay();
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
		if (Character->IsDodging()) { return false; }
	}
	return !Owner->GetActorLocation().ContainsNaN() && !Owner->GetActorForwardVector().GetSafeNormal2D().IsNearlyZero();
}

float UWACombatComponent::GetAttackCooldownRemaining() const
{
	return GetWorld() ? static_cast<float>(FMath::Max(0.0, NextAttackTime - GetWorld()->GetTimeSeconds())) : 0.0f;
}

bool UWACombatComponent::CanAttack() const
{
	if (bExecutingAttack || bIsAttacking || !HasValidSettings() || !HasValidOwnerState() || GetAttackCooldownRemaining() > 0.0f) { return false; }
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
	UWAStaminaComponent* Stamina = GetOwner()->FindComponentByClass<UWAStaminaComponent>();
	if (!Stamina->TryConsumeStamina(AttackStaminaCost))
	{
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
		bHitWindowOpen = true;
		OnAttackStarted.Broadcast(this);
		ResolveAttackHit();
	}
	const bool bCancelled = bAttackCancelled || !HasValidOwnerState();
	bHitWindowOpen = false;
	bIsAttacking = false;
	UE_LOG(LogWastelandAdventure, Log, TEXT("MELEE_ATTACK accepted=1 cancelled=%d damage=%.2f target=%s cooldown=%.3f"),
		bCancelled, LastAppliedDamage, *GetNameSafe(LastHitActor.Get()), GetAttackCooldownRemaining());
	if (IsValid(this)) { OnAttackFinished.Broadcast(this, bCancelled); }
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
	if (!bIsAttacking) { return; }
	bAttackCancelled = true;
	bHitWindowOpen = false;
	bIsAttacking = false;
}

void UWACombatComponent::HandleOwnerDeath(UWAHealthComponent* Health)
{
	CancelAttack();
}
