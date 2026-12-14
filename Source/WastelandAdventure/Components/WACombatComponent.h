#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "WACombatComponent.generated.h"

class UWACombatComponent;
class UWAHealthComponent;
class UAnimMontage;
class UAnimInstance;
class ACharacter;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWAAttackStarted, UWACombatComponent*, CombatComponent);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FWAAttackHit, UWACombatComponent*, CombatComponent,
	AActor*, Target, float, AppliedDamage);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWAAttackFinished, UWACombatComponent*, CombatComponent, bool, bCancelled);

/** Single-target melee with one instance-validated montage hit event per paid attack. */
UCLASS(ClassGroup=(WastelandAdventure), meta=(BlueprintSpawnableComponent))
class WASTELANDADVENTURE_API UWACombatComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UWACombatComponent();

	/** True means a swing was accepted and paid for, including a miss or subsequent cancellation. */
	UFUNCTION(BlueprintCallable, Category="Combat|Attack")
	bool TryAttack();

	UFUNCTION(BlueprintPure, Category="Combat|Attack")
	bool CanAttack() const;
	/** Explicit new-life reset, never used to bypass cooldown during an ordinary attack. */
	void ResetForRespawn();

	/** At most one sweep per accepted swing. Repeated calls and damage callbacks cannot hit again. */
	UFUNCTION(BlueprintCallable, Category="Combat|Attack")
	float ResolveAttackHit();

	/** Cancels an open swing without refunding its committed cost or clearing cooldown. */
	UFUNCTION(BlueprintCallable, Category="Combat|Attack")
	void CancelAttack();

	UFUNCTION(BlueprintPure, Category="Combat|Attack")
	bool IsAttacking() const { return bIsAttacking; }

	UFUNCTION(BlueprintPure, Category="Combat|Attack")
	float GetAttackCooldownRemaining() const;

	UFUNCTION(BlueprintPure, Category="Combat|Attack")
	AActor* GetLastHitActor() const { return LastHitActor.Get(); }

	UFUNCTION(BlueprintPure, Category="Combat|Attack")
	float GetLastAppliedDamage() const { return LastAppliedDamage; }

	/** The animation and logical attack share the same montage-instance lifetime. */
	UFUNCTION(BlueprintPure, Category="Combat|Animation")
	bool IsAttackAnimationPlaying() const;

	UFUNCTION(BlueprintPure, Category="Combat|Animation")
	UAnimMontage* GetAttackMontage() const { return AttackMontage; }

	UPROPERTY(BlueprintAssignable, Category="Combat|Attack")
	FWAAttackStarted OnAttackStarted;

	UPROPERTY(BlueprintAssignable, Category="Combat|Attack")
	FWAAttackHit OnAttackHit;

	UPROPERTY(BlueprintAssignable, Category="Combat|Attack")
	FWAAttackFinished OnAttackFinished;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Animation", meta=(AllowPrivateAccess="true"))
	TObjectPtr<UAnimMontage> AttackMontage;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Animation", meta=(AllowPrivateAccess="true", ClampMin="0.01"))
	float AttackAnimationPlayRate = 2.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Attack", meta=(AllowPrivateAccess="true", ClampMin="0.01"))
	float BaseAttackDamage = 20.0f;

	/** Total forward reach, including the sphere radius. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Attack", meta=(AllowPrivateAccess="true", ClampMin="1.0", Units="cm"))
	float AttackRange = 220.0f;

	/** Must be positive and no larger than half AttackRange. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Attack", meta=(AllowPrivateAccess="true", ClampMin="0.01", Units="cm"))
	float AttackRadius = 50.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Attack", meta=(AllowPrivateAccess="true", ClampMin="0.0", Units="s"))
	float AttackCooldown = 0.6f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Attack", meta=(AllowPrivateAccess="true", ClampMin="0.0"))
	float AttackStaminaCost = 10.0f;

	/** Uses normal Pawn blocking responses so character capsules and world walls both participate. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Attack", meta=(AllowPrivateAccess="true"))
	TEnumAsByte<ECollisionChannel> AttackTraceChannel = ECC_Pawn;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Transient, Category="Combat|Attack", meta=(AllowPrivateAccess="true"))
	float LastAppliedDamage = 0.0f;

	TWeakObjectPtr<AActor> LastHitActor;
	TWeakObjectPtr<UWAHealthComponent> BoundHealth;
	double NextAttackTime = 0.0;
	bool bIsAttacking = false;
	bool bExecutingAttack = false;
	bool bAttackCancelled = false;
	bool bHitWindowOpen = false;
	bool bHitResolved = false;

	bool HasValidSettings() const;
	bool HasValidOwnerState() const;
	bool CanPlayAttackAnimation() const;
	bool StartAttackAnimation();
	void StopAttackAnimation(float BlendOutTime);
	void HandleAttackBlendOut(UAnimMontage* Montage, bool bInterrupted, int32 InstanceId);
	void HandleAttackEnded(UAnimMontage* Montage, bool bInterrupted, int32 InstanceId);
	void FinishAttack(bool bCancelled);
	UFUNCTION()
	void HandleAttackHitNotify(FName NotifyName, const FBranchingPointNotifyPayload& Payload);
	TWeakObjectPtr<UAnimInstance> AttackAnimInstance;
	int32 AttackMontageInstanceId = INDEX_NONE;

	UFUNCTION()
	void HandleMovementModeChanged(ACharacter* Character, EMovementMode PreviousMode, uint8 PreviousCustomMode);

	UFUNCTION()
	void HandleOwnerDeath(UWAHealthComponent* Health);
};
