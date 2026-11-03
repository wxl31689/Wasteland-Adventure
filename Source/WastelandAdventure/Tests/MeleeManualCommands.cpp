#if WITH_EDITOR && WITH_DEV_AUTOMATION_TESTS

#include "WastelandAdventureCharacter.h"
#include "WastelandAdventure.h"
#include "Components/WACombatComponent.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAStaminaComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Editor.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/DateTime.h"
#include "Misc/Paths.h"
#include "TimerManager.h"
#include "UnrealClient.h"

// Manual observation only: these commands never submit an attack or save an asset.
namespace WastelandAdventure::Tests::MeleeManual
{
constexpr uint64 HudKey = 0x57414D45;

struct FManualState
{
	TWeakObjectPtr<UWorld> World;
	TWeakObjectPtr<AWastelandAdventureCharacter> Pawn;
	TWeakObjectPtr<APlayerController> Controller;
	TWeakObjectPtr<AActor> Floor, Target, Wall;
	FTimerHandle HudTimer;
	FTransform OriginalTransform;
	FRotator OriginalView = FRotator::ZeroRotator;
	FString Scenario = TEXT("normal");
	float LastCooldown = 0.0f;
	bool bWasFalling = false, bWasDodging = false;
	uint32 CaptureNumber = 0;
};

FManualState& State()
{
	static FManualState Value;
	return Value;
}

bool Ready()
{
	const FManualState& S = State();
	return GEditor && S.World.IsValid() && GEditor->PlayWorld == S.World.Get()
		&& S.Pawn.IsValid() && S.Controller.IsValid() && S.Target.IsValid() && S.Wall.IsValid()
		&& S.Controller->GetPawn() == S.Pawn.Get();
}

FString ReadState(const FString& Label)
{
	FManualState& S = State();
	AWastelandAdventureCharacter* Pawn = S.Pawn.Get();
	UWAHealthComponent* TargetHealth = S.Target->FindComponentByClass<UWAHealthComponent>();
	const UWAStaminaComponent* Stamina = Pawn->GetStaminaComponent();
	const UWACombatComponent* Combat = Pawn->GetCombatComponent();
	const UCharacterMovementComponent* Movement = Pawn->GetCharacterMovement();
	return FString::Printf(TEXT("label=%s scenario=%s time=%.3f playerHP=%.2f targetHP=%.2f stamina=%.3f cd=%.3f sprint=%d dodge=%d falling=%d grounded=%d jumpRequested=%d speed=%.2f maxSpeed=%.2f damage=%.2f targetDistance=%.2f pawn=(%.2f,%.2f,%.2f)"),
		*Label, *S.Scenario, S.World->GetTimeSeconds(), Pawn->GetHealthComponent()->GetCurrentHealth(),
		TargetHealth ? TargetHealth->GetCurrentHealth() : -1.0f, Stamina->GetCurrentStamina(),
		Combat->GetAttackCooldownRemaining(), Stamina->IsSprinting(), Pawn->IsDodging(),
		Movement->IsFalling(), Movement->IsMovingOnGround(), Pawn->bPressedJump, Pawn->GetVelocity().Size2D(), Movement->MaxWalkSpeed,
		Combat->GetLastAppliedDamage(), FVector::Distance(Pawn->GetActorLocation(), S.Target->GetActorLocation()),
		Pawn->GetActorLocation().X, Pawn->GetActorLocation().Y, Pawn->GetActorLocation().Z);
}

void Snapshot(const FString& Label)
{
	if (!Ready())
	{
		UE_LOG(LogWastelandAdventure, Warning, TEXT("MELEE_MANUAL no prepared live PIE session; use WA.Melee.Setup."));
		return;
	}
	FManualState& S = State();
	const FString Directory = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Verification/Phase3_3Acceptance/Manual"));
	IFileManager::Get().MakeDirectory(*Directory, true);
	const FString Filename = FPaths::Combine(Directory, FString::Printf(TEXT("%s_%04u_%s_%s.png"),
		*FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S")), ++S.CaptureNumber,
		*FPaths::MakeValidFileName(S.Scenario), *FPaths::MakeValidFileName(Label)));
	UE_LOG(LogWastelandAdventure, Display, TEXT("MELEE_MANUAL %s screenshot_requested=%s"), *ReadState(Label), *Filename);
	FScreenshotRequest::RequestScreenshot(Filename, false, false, false, FIntRect(), true);
}

void Poll()
{
	if (!Ready()) { return; }
	FManualState& S = State();
	if (GEngine)
	{
		const UWAHealthComponent* TargetHealth = S.Target->FindComponentByClass<UWAHealthComponent>();
		const UCharacterMovementComponent* Movement = S.Pawn->GetCharacterMovement();
		GEngine->AddOnScreenDebugMessage(HudKey, 0.1f, FColor::Yellow,
			FString::Printf(TEXT("MANUAL MELEE [%s] - click LEFT MOUSE yourself\nPlayer HP %.1f | Target HP %.1f | Stamina %.2f | Attack CD %.3f\nSprint %d | Dodge %d | Falling %d | Jump request %d | Speed %.1f / %.1f\nWA.Melee.Scenario normal|wall|behindwall|far|sprint|low|dead|jump|dodge"),
				*S.Scenario, S.Pawn->GetHealthComponent()->GetCurrentHealth(), TargetHealth ? TargetHealth->GetCurrentHealth() : -1.0f,
				S.Pawn->GetStaminaComponent()->GetCurrentStamina(), S.Pawn->GetCombatComponent()->GetAttackCooldownRemaining(),
				S.Pawn->GetStaminaComponent()->IsSprinting(), S.Pawn->IsDodging(), Movement->IsFalling(), S.Pawn->bPressedJump,
				S.Pawn->GetVelocity().Size2D(), Movement->MaxWalkSpeed));
	}
	const float Cooldown = S.Pawn->GetCombatComponent()->GetAttackCooldownRemaining();
	const bool bFalling = S.Pawn->GetCharacterMovement()->IsFalling();
	const bool bDodging = S.Pawn->IsDodging();
	if (Cooldown > S.LastCooldown + 0.05f) { Snapshot(TEXT("accepted_cooldown_rise")); }
	else if (bFalling && !S.bWasFalling) { Snapshot(TEXT("airborne_observed")); }
	else if (bDodging && !S.bWasDodging) { Snapshot(TEXT("dodge_observed")); }
	S.LastCooldown = Cooldown;
	S.bWasFalling = bFalling;
	S.bWasDodging = bDodging;
}

void Cleanup()
{
	FManualState& S = State();
	if (S.World.IsValid()) { S.World->GetTimerManager().ClearTimer(S.HudTimer); }
	if (S.Pawn.IsValid() && GEditor && GEditor->PlayWorld == S.World.Get())
	{
		if (S.Controller.IsValid()) { S.Controller->FlushPressedKeys(); S.Controller->SetControlRotation(S.OriginalView); }
		S.Pawn->CancelDodge();
		S.Pawn->StopSprint();
		S.Pawn->StopJumping();
		S.Pawn->GetCharacterMovement()->StopMovementImmediately();
		S.Pawn->SetActorLocationAndRotation(S.OriginalTransform.GetLocation(), S.OriginalTransform.Rotator(), false, nullptr, ETeleportType::TeleportPhysics);
	}
	for (TWeakObjectPtr<AActor> Actor : {S.Target, S.Wall, S.Floor})
	{
		if (Actor.IsValid()) { Actor->Destroy(); }
	}
	if (GEngine) { GEngine->RemoveOnScreenDebugMessage(HudKey); }
	S = FManualState();
	UE_LOG(LogWastelandAdventure, Display, TEXT("MELEE_MANUAL cleanup: timer/temporary actors removed; no map or asset saved."));
}

AActor* MakeCube(UWorld* World, const FVector& Location, const FVector& HalfExtent)
{
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (!Cube) { return nullptr; }
	FActorSpawnParameters Params;
	Params.ObjectFlags |= RF_Transient;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AActor* Actor = World->SpawnActor<AActor>(AActor::StaticClass(), Params);
	if (!Actor) { return nullptr; }
	UStaticMeshComponent* Mesh = NewObject<UStaticMeshComponent>(Actor, NAME_None, RF_Transient);
	Actor->SetRootComponent(Mesh);
	Actor->AddInstanceComponent(Mesh);
	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetStaticMesh(Cube);
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
	Mesh->SetGenerateOverlapEvents(false);
	Mesh->RegisterComponent();
	Actor->SetActorLocation(Location);
	Actor->SetActorScale3D(HalfExtent / 50.0);
	Actor->SetCanBeDamaged(false);
	return Actor;
}

void Prepare(const FString& Name)
{
	if (!Ready())
	{
		UE_LOG(LogWastelandAdventure, Warning, TEXT("MELEE_MANUAL use WA.Melee.Setup in an existing graphical PIE first."));
		return;
	}
	const TArray<FString> Allowed = {TEXT("normal"), TEXT("wall"), TEXT("behindwall"), TEXT("far"), TEXT("sprint"), TEXT("low"), TEXT("dead"), TEXT("jump"), TEXT("dodge")};
	if (!Allowed.Contains(Name))
	{
		UE_LOG(LogWastelandAdventure, Warning, TEXT("MELEE_MANUAL unknown scenario: %s"), *Name);
		return;
	}
	FManualState& S = State();
	AWastelandAdventureCharacter* Pawn = S.Pawn.Get();
	UCharacterMovementComponent* Movement = Pawn->GetCharacterMovement();
	S.Controller->FlushPressedKeys();
	Pawn->CancelDodge();
	Pawn->StopSprint();
	Pawn->StopJumping();
	Movement->StopMovementImmediately();
	Pawn->ConsumeMovementInputVector();
	Pawn->GetHealthComponent()->ResetHealth();
	Pawn->GetStaminaComponent()->ResetStamina();
	const FVector Origin(50000.0, 0.0, Pawn->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2.0);
	Pawn->SetActorLocationAndRotation(Origin, FRotator::ZeroRotator, false, nullptr, ETeleportType::TeleportPhysics);
	Movement->SetMovementMode(MOVE_Walking);
	S.Controller->SetControlRotation(FRotator(-10.0, 0.0, 0.0));
	S.Target->SetActorLocation(Origin + FVector(Name == TEXT("far") ? 300.0 : 160.0, 0.0, 0.0));
	S.Target->FindComponentByClass<UWAHealthComponent>()->ResetHealth();
	const bool bWall = Name == TEXT("wall") || Name == TEXT("behindwall");
	S.Wall->SetActorHiddenInGame(!bWall);
	S.Wall->SetActorEnableCollision(bWall);
	S.Wall->SetActorLocation(FVector(Origin.X + (Name == TEXT("wall") ? 260.0 : 100.0), 0.0, 110.0));
	S.Scenario = Name;
	S.LastCooldown = Pawn->GetCombatComponent()->GetAttackCooldownRemaining(); // Never reset combat cooldown.
	S.bWasFalling = S.bWasDodging = false;
	if (Name == TEXT("low"))
	{
		Pawn->GetStaminaComponent()->TryConsumeStamina(FMath::Max(0.0f, Pawn->GetStaminaComponent()->GetCurrentStamina() - 9.0f));
	}
	else if (Name == TEXT("dead")) { Pawn->GetHealthComponent()->ApplyDamage(Pawn->GetHealthComponent()->GetCurrentHealth()); }
	else if (Name == TEXT("sprint"))
	{
		Pawn->StartSprint();
		S.Controller->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W, IE_Pressed, 1.0f));
	}
	else if (Name == TEXT("jump")) { Pawn->Jump(); }
	else if (Name == TEXT("dodge"))
	{
		const bool bPrepared = Pawn->TryDodge();
		UE_LOG(LogWastelandAdventure, Display, TEXT("MELEE_MANUAL dodge_prepare accepted=%d"), bPrepared);
	}
	UE_LOG(LogWastelandAdventure, Display, TEXT("MELEE_MANUAL scenario prepared only; press left mouse yourself. Existing attack cooldown retained; low stamina recovers naturally and jump/dodge end naturally."));
	Snapshot(TEXT("scenario_prepared"));
}

void Setup()
{
	UWorld* World = GEditor ? GEditor->PlayWorld : nullptr;
	AWastelandAdventureCharacter* Pawn = World ? Cast<AWastelandAdventureCharacter>(UGameplayStatics::GetPlayerCharacter(World, 0)) : nullptr;
	APlayerController* Controller = World ? UGameplayStatics::GetPlayerController(World, 0) : nullptr;
	if (!World || World->WorldType != EWorldType::PIE || !IsValid(Pawn) || !IsValid(Controller)
		|| !Pawn->GetClass()->HasAnyClassFlags(CLASS_CompiledFromBlueprint)
		|| !Pawn->GetHealthComponent() || !Pawn->GetStaminaComponent() || !Pawn->GetCombatComponent())
	{
		UE_LOG(LogWastelandAdventure, Warning, TEXT("MELEE_MANUAL requires existing graphical PIE with the real Blueprint player; no session or substitute player was created."));
		return;
	}
	Cleanup();
	TArray<UWAHealthComponent*> HealthComponents;
	TArray<UWAStaminaComponent*> StaminaComponents;
	TArray<UWACombatComponent*> CombatComponents;
	Pawn->GetComponents(HealthComponents);
	Pawn->GetComponents(StaminaComponents);
	Pawn->GetComponents(CombatComponents);
	int32 ExistingHealthTargets = 0;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		if (*It != Pawn && It->FindComponentByClass<UWAHealthComponent>()) { ++ExistingHealthTargets; }
	}
	UE_LOG(LogWastelandAdventure, Display, TEXT("MELEE_MANUAL original_world=%s pawn_class=%s healthComponents=%d staminaComponents=%d combatComponents=%d existingOtherHealthTargets=%d"),
		*World->GetPathName(), *Pawn->GetClass()->GetPathName(), HealthComponents.Num(), StaminaComponents.Num(), CombatComponents.Num(), ExistingHealthTargets);
	FManualState& S = State();
	S.World = World;
	S.Pawn = Pawn;
	S.Controller = Controller;
	S.OriginalTransform = Pawn->GetActorTransform();
	S.OriginalView = Controller->GetControlRotation();
	S.Floor = MakeCube(World, FVector(50000.0, 0.0, -50.0), FVector(6000.0, 3000.0, 50.0));
	S.Target = MakeCube(World, FVector(50160.0, 0.0, 96.0), FVector(25.0));
	S.Wall = MakeCube(World, FVector(50300.0, 0.0, 110.0), FVector(8.0, 120.0, 110.0));
	if (!S.Floor.IsValid() || !S.Target.IsValid() || !S.Wall.IsValid()) { Cleanup(); return; }
	S.Target->SetCanBeDamaged(true);
	UWAHealthComponent* TargetHealth = NewObject<UWAHealthComponent>(S.Target.Get(), NAME_None, RF_Transient);
	S.Target->AddInstanceComponent(TargetHealth);
	TargetHealth->RegisterComponent();
	TargetHealth->InitializeHealth();
	World->GetTimerManager().SetTimer(S.HudTimer, FTimerDelegate::CreateStatic(&Poll), 0.03f, true);
	Prepare(TEXT("normal"));
}

void ScenarioCommand(const TArray<FString>& Args) { Prepare(Args.IsEmpty() ? TEXT("normal") : Args[0].ToLower()); }
void SnapshotCommand(const TArray<FString>& Args) { Snapshot(Args.IsEmpty() ? TEXT("manual") : FString::Join(Args, TEXT("_"))); }

FAutoConsoleCommand SetupCommand(TEXT("WA.Melee.Setup"), TEXT("Prepare transient visible melee fixtures in the current real Blueprint player PIE."), FConsoleCommandDelegate::CreateStatic(&Setup));
FAutoConsoleCommand SetScenarioCommand(TEXT("WA.Melee.Scenario"), TEXT("Prepare normal|wall|behindwall|far|sprint|low|dead|jump|dodge; never attacks or resets attack cooldown."), FConsoleCommandWithArgsDelegate::CreateStatic(&ScenarioCommand));
FAutoConsoleCommand TakeSnapshotCommand(TEXT("WA.Melee.Snapshot"), TEXT("Log actual melee state and request a real rendered PNG; optional label."), FConsoleCommandWithArgsDelegate::CreateStatic(&SnapshotCommand));
FAutoConsoleCommand CleanupCommand(TEXT("WA.Melee.Cleanup"), TEXT("Remove manual fixtures/timer and restore the player's original position; no assets saved."), FConsoleCommandDelegate::CreateStatic(&Cleanup));
}

#endif
