#if WITH_EDITOR && WITH_DEV_AUTOMATION_TESTS

#include "Components/WACombatComponent.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAStaminaComponent.h"
#include "Tests/WAMeleeTestObserver.h"
#include "WastelandAdventureCharacter.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Editor.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationEditorCommon.h"
#include "UObject/StrongObjectPtr.h"

namespace WastelandAdventure::Tests
{
class FMeleePIECommand final : public IAutomationLatentCommand
{
public:
	FMeleePIECommand(FAutomationTestBase* InTest,int32 InSuite) : Test(InTest),Suite(InSuite) {}
	virtual ~FMeleePIECommand() override { Cleanup(); }
	virtual bool Update() override
	{
		if (FPlatformTime::Seconds()-CreatedAt>180) { Test->AddError(TEXT("Melee PIE timed out")); Cleanup(); return true; }
		UWorld* World=GEditor ? GEditor->PlayWorld : nullptr;
		if (!World) { return false; }
		if (!bInitialized)
		{
			Pawn=Cast<AWastelandAdventureCharacter>(UGameplayStatics::GetPlayerCharacter(World,0));
			PC=UGameplayStatics::GetPlayerController(World,0);
			if (!Pawn.IsValid() || !PC.IsValid()) { return false; }
			Combat=Pawn->GetCombatComponent(); Stamina=Pawn->GetStaminaComponent(); Health=Pawn->GetHealthComponent();
			if (!Combat.IsValid() || !Stamina.IsValid() || !Health.IsValid()) { Test->AddError(TEXT("Actual player missing native combat/health/stamina")); return true; }
			Observer.Reset(NewObject<UWAMeleeTestObserver>());
			Observer->OwnerPawn=Pawn; Observer->Component=Combat;
			Combat->OnAttackStarted.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Started);
			Combat->OnAttackHit.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Hit);
			Combat->OnAttackFinished.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Finished);
			Stamina->OnStaminaChanged.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::StaminaChanged);
			Cap=IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS"));
			if (Cap) { PreviousCap=Cap->GetFloat(); Cap->Set(60,ECVF_SetByConsole); }
			Floor=Box(FVector(50000,0,-50),FVector(10000,5000,50),false);
			Prepare(); BuildSteps(); StepStarted=Now(); bInitialized=true;
			Test->AddInfo(FString::Printf(TEXT("MELEE_PIE_ACTUAL suite=%d pawn=%s map=%s rendered=true targets=real_transient_actors assets_saved=false"),Suite,*Pawn->GetClass()->GetPathName(),*World->GetPathName()));
		}
		if (Step>=Steps.Num()) { Cleanup(); return true; }
		if (Now()-StepStarted<Steps[Step].Delay) { return false; }
		if (Steps[Step].Ready && !Steps[Step].Ready()) { return false; }
		Steps[Step].Run(); ++Step; StepStarted=Now(); return false;
	}
private:
	struct FStep { double Delay; TFunction<void()> Run; TFunction<bool()> Ready; };
	void Add(double Delay,TFunction<void()> Run) { Steps.Add({Delay,MoveTemp(Run),nullptr}); }
	void AddWhen(TFunction<bool()> Ready,TFunction<void()> Run) { Steps.Add({0.0,MoveTemp(Run),MoveTemp(Ready)}); }
	void Fresh(TFunction<void()> Run) { Add(0.75,[this,Run=MoveTemp(Run)]{ Prepare(); Run(); }); }
	double Now() const { return Pawn->GetWorld()->GetTimeSeconds(); }
	UCharacterMovementComponent* Movement() const { return Pawn->GetCharacterMovement(); }
	float HP() const { return TargetHealth.IsValid() ? TargetHealth->GetCurrentHealth() : -1; }
	float SP() const { return Stamina->GetCurrentStamina(); }
	bool Near(float A,float B,float Tolerance=0.01f) const { return FMath::Abs(A-B)<=Tolerance; }
	void Case(const TCHAR* ID,bool bPass,const TCHAR* Meaning)
	{
		Test->TestTrue(*FString::Printf(TEXT("%s %s"),ID,Meaning),bPass);
		Test->AddInfo(FString::Printf(TEXT("MELEE_CASE case=%s status=%s detail=\"%s\" target_hp=%.3f owner_hp=%.3f stamina=%.3f cooldown=%.6f starts=%d hits=%d changes=%d deaths=%d"),
			ID,bPass?TEXT("PASS"):TEXT("FAIL"),Meaning,HP(),Health->GetCurrentHealth(),SP(),Combat->GetAttackCooldownRemaining(),Observer->Starts,Observer->Hits,Observer->TargetChanges,Observer->Deaths));
	}
	void Prepare()
	{
		for (auto& Fixture:Fixtures) { if (Fixture.IsValid() && Fixture!=Floor) { Fixture->Destroy(); } }
		Fixtures.Empty(); if (Floor.IsValid()) { Fixtures.Add(Floor); }
		PC->FlushPressedKeys(); Pawn->CancelDodge(); Pawn->StopSprint(); Pawn->StopJumping(); Movement()->StopMovementImmediately();
		Health->ResetHealth(); Stamina->ResetStamina();
		PC->SetControlRotation(FRotator::ZeroRotator);
		Test->TestTrue(TEXT("Melee isolated fixture teleport succeeds"),Pawn->TeleportTo(FVector(50000,0,Pawn->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2),FRotator::ZeroRotator));
		Movement()->SetMovementMode(MOVE_Walking);
		Target.Reset(); TargetHealth.Reset(); Observer->ResetRecords();
	}
	AActor* Box(const FVector& Location,const FVector& Extent,bool bHealth)
	{
		FActorSpawnParameters Params; Params.ObjectFlags|=RF_Transient;
		AActor* Actor=Pawn->GetWorld()->SpawnActor<AActor>(AActor::StaticClass(),Params);
		UBoxComponent* Collision=NewObject<UBoxComponent>(Actor);
		Actor->SetRootComponent(Collision); Actor->AddInstanceComponent(Collision);
		Collision->SetBoxExtent(Extent); Collision->SetCollisionProfileName(TEXT("BlockAll")); Collision->RegisterComponent();
		Actor->SetActorLocation(Location); Actor->SetCanBeDamaged(true); Fixtures.Add(Actor);
		if (bHealth)
		{
			UWAHealthComponent* H=NewObject<UWAHealthComponent>(Actor); Actor->AddInstanceComponent(H); H->RegisterComponent();
			H->OnHealthChanged.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::TargetChanged);
			H->OnDeath.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::TargetDied);
			Test->TestTrue(TEXT("Real target health BeginPlay and registered AnyDamage adapter"),H->HasBegunPlay()&&H->IsRegistered()&&Actor->OnTakeAnyDamage.IsBound());
		}
		return Actor;
	}
	AActor* MakeTarget(double X=160,double Y=0)
	{
		Target=Box(Pawn->GetActorLocation()+FVector(X,Y,0),FVector(20,45,80),true);
		TargetHealth=Target->FindComponentByClass<UWAHealthComponent>(); Observer->Target=Target; return Target.Get();
	}
	bool Attack() { return Pawn->TryAttack(); }
	void BuildSteps()
	{
		if (Suite==0) { BuildRules(); }
		else if (Suite==1) { BuildStates(); }
		else { BuildBoundaries(); }
		Add(0.1,[this]{Test->AddInfo(FString::Printf(TEXT("MELEE_PIE_FINISHED suite=%d no_assets_saved=true"),Suite));});
	}
	void BuildRules()
	{
		Fresh([this]{
			MakeTarget(); const bool Accepted=Attack();
			Case(TEXT("A1"),Accepted&&Observer->Starts==1&&Observer->Finishes==1,TEXT("Legal attack accepted and completed"));
			Case(TEXT("A2"),Near(SP(),90)&&Near(Observer->Spent,10),TEXT("Accepted attack charges exactly ten once"));
			Case(TEXT("A3"),Near(Combat->GetLastAppliedDamage(),20)&&Near(Observer->HitDamage,20),TEXT("Actual health loss and hit event both twenty"));
			Case(TEXT("A4"),Near(HP(),80)&&Observer->TargetChanges==1,TEXT("Real Actor damage adapter changes target 100 to 80 exactly once"));
			Case(TEXT("A6"),Near(Combat->GetAttackCooldownRemaining(),0.6f,0.0001f),TEXT("Cooldown immediately after acceptance is 0.6 game seconds"));
			const float BeforeCD=Combat->GetAttackCooldownRemaining();
			const bool Rejected=!Attack();
			Case(TEXT("A7"),Rejected&&Near(SP(),90)&&Near(HP(),80)&&Near(Combat->GetAttackCooldownRemaining(),BeforeCD,0.0001f),TEXT("Cooldown rejection changes neither resources nor cooldown"));
		});
		Fresh([this]{ Case(TEXT("A5"),Attack()&&Near(SP(),90)&&Near(Combat->GetLastAppliedDamage(),0)&&Observer->Hits==0,TEXT("Legal empty swing pays ten and hits nothing")); });
		Fresh([this]{ MakeTarget(); Case(TEXT("C1"),Attack()&&Near(HP(),80),TEXT("Forward target hit through real damage chain")); });
		Fresh([this]{ MakeTarget(-160); Case(TEXT("C2"),Attack()&&Near(HP(),100)&&Observer->Hits==0,TEXT("Target behind attacker not hit")); });
		Fresh([this]{ MakeTarget(260); Case(TEXT("C3"),Attack()&&Near(HP(),100)&&Observer->Hits==0,TEXT("Target nearest surface beyond 220 cm not hit")); });
		Fresh([this]{ MakeTarget(180); Box(Pawn->GetActorLocation()+FVector(110,0,0),FVector(5,200,200),false);
			Case(TEXT("C4"),Attack()&&Near(HP(),100)&&Observer->Hits==0&&Near(SP(),90),TEXT("World wall blocks hit without refunding accepted swing")); });
		Fresh([this]{ MakeTarget(100); Box(Pawn->GetActorLocation()+FVector(50,0,0),FVector(2,200,200),false);
			Case(TEXT("C4_thin"),Attack()&&Near(HP(),100)&&Observer->Hits==0,TEXT("Initial sphere overlap cannot hit target across thin wall")); });
		Fresh([this]{ MakeTarget(190); AActor* Invalid=Box(Pawn->GetActorLocation()+FVector(130,0,0),FVector(15,80,80),false);
			Case(TEXT("C5"),Attack()&&Near(HP(),100)&&Observer->Hits==0&&!Invalid->FindComponentByClass<UWAHealthComponent>(),TEXT("First blocking object with no health does not damage or pass through")); });
		Fresh([this]{ const float Before=Health->GetCurrentHealth(); Case(TEXT("C6"),Attack()&&Near(Health->GetCurrentHealth(),Before)&&Observer->Hits==0,TEXT("Owner capsule excluded; empty swing cannot damage self")); });
		Fresh([this]{ MakeTarget(); Observer->bResolveTwiceOnStart=true; Observer->bReenterOnDamage=true; Observer->bReenterOnHit=true;
			const bool Accepted=Attack();
			Case(TEXT("C7"),Accepted&&Near(HP(),80)&&Near(SP(),90)&&Observer->TargetChanges==1&&Observer->Hits==1&&Near(Observer->FirstResolveDamage,20)&&Near(Observer->SecondResolveDamage,0)&&Observer->RejectedReentries==3,
				TEXT("Repeated resolve and start/health/hit reentry cause at most one loss and one charge")); });
		Fresh([this]{ AActor* Actor=MakeTarget(); UBoxComponent* Extra=NewObject<UBoxComponent>(Actor); Actor->AddInstanceComponent(Extra);
			Extra->SetupAttachment(Actor->GetRootComponent()); Extra->SetRelativeLocation(FVector(-5,0,0)); Extra->SetBoxExtent(FVector(20,40,75)); Extra->SetCollisionProfileName(TEXT("BlockAll")); Extra->RegisterComponent();
			Case(TEXT("C8"),Attack()&&Near(HP(),80)&&Observer->TargetChanges==1&&Observer->Hits==1,TEXT("Two blocking primitives on same Actor still lose only twenty")); });
		Fresh([this]{ MakeTarget(140); AActor* Far=Box(Pawn->GetActorLocation()+FVector(200,0,0),FVector(15,45,80),true);
			UWAHealthComponent* FarHealth=Far->FindComponentByClass<UWAHealthComponent>();
			Case(TEXT("C9"),Attack()&&Near(HP(),80)&&Near(FarHealth->GetCurrentHealth(),100)&&Combat->GetLastHitActor()==Target.Get()&&Observer->Hits==1,TEXT("Single-target rule chooses nearest blocker only")); });
	}
	void BuildStates()
	{
		Fresh([this]{ MakeTarget(); Stamina->TryConsumeStamina(91); Observer->ResetRecords(); Observer->Target=Target;
			const float Delay=Stamina->GetRecoveryDelayRemaining(); const bool Rejected=!Attack();
			Case(TEXT("B1"),Rejected&&Near(SP(),9)&&Near(HP(),100),TEXT("Nine stamina cannot start or damage"));
			Case(TEXT("B2"),Rejected&&Near(Observer->Spent,0)&&Observer->Starts==0&&Near(Combat->GetAttackCooldownRemaining(),0)&&Near(Stamina->GetRecoveryDelayRemaining(),Delay,0.0001f),TEXT("Rejected attack spends nothing and does not restart cooldown/recovery delay")); });
		Fresh([this]{ MakeTarget(400); const bool Dodged=Pawn->TryDodge(); const float Before=SP(); const bool Rejected=!Attack();
			Case(TEXT("B3"),Dodged&&Pawn->IsDodging()&&Rejected&&Near(SP(),Before)&&Near(HP(),100)&&Observer->Starts==0,TEXT("Actually active dodge refuses attack with no extra fee or damage")); Pawn->CancelDodge(); });
		Fresh([this]{ MakeTarget(); Pawn->DoJumpStart(); const bool Requested=Pawn->bPressedJump; const bool Rejected=!Attack();
			Case(TEXT("B4_pending"),Requested&&Rejected&&Near(SP(),100)&&Near(HP(),100),TEXT("Jump requested in same frame refuses attack before movement tick")); Pawn->StopJumping(); });
		Fresh([this]{ MakeTarget(); Pawn->DoJumpStart(); });
		Add(0.12,[this]{ const bool Falling=Movement()->IsFalling(); const bool Rejected=!Attack();
			Case(TEXT("B4"),Falling&&Rejected&&Near(SP(),100)&&Near(HP(),100),TEXT("Real airborne jump refuses attack and preserves both resources")); Pawn->StopJumping(); });
		Fresh([this]{ MakeTarget(); Movement()->SetMovementMode(MOVE_Falling); const bool Rejected=!Attack();
			Case(TEXT("B4_falling"),Rejected&&Near(SP(),100)&&Near(HP(),100),TEXT("Falling state without jump intent also refuses attack")); });
		Fresh([this]{ MakeTarget(); Health->ApplyDamage(1000); const bool Rejected=!Attack();
			Case(TEXT("B5"),Health->IsDead()&&Rejected&&Near(SP(),100)&&Near(HP(),100)&&Observer->Starts==0,TEXT("Dead attacker cannot start or damage target")); });
		Fresh([this]{ MakeTarget(); Pawn->StartSprint(); const bool WasSprinting=Stamina->IsSprinting(); const bool Accepted=Attack();
			Case(TEXT("B6"),WasSprinting&&Accepted&&!Stamina->IsSprinting()&&Near(Movement()->MaxWalkSpeed,500)&&Near(SP(),90)&&Near(HP(),80),TEXT("Legal attack ends existing sprint, pays ten and deals twenty"));
			Pawn->StopSprint(); Movement()->StopMovementImmediately(); MoveOrigin=Pawn->GetActorLocation(); });
		Add(0.05,[this]{ PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W,IE_Pressed,1.0f)); });
		Add(0.2,[this]{
			Case(TEXT("B7"),!Combat->IsAttacking()&&Movement()->IsMovingOnGround()&&Pawn->GetActorLocation().X>MoveOrigin.X+0.1&&Pawn->GetVelocity().Size2D()>0,
				TEXT("Held W input moves character after completed instant attack")); PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W,IE_Released,0.0f)); });
	}
	void BuildBoundaries()
	{
		Fresh([this]{ MakeTarget(); const bool First=Attack(); int32 Additional=0; for(int32 I=0;I<32;++I) { Additional+=Attack()?1:0; }
			Case(TEXT("D1"),First&&Additional==0&&Near(SP(),90)&&Near(HP(),80)&&Observer->Starts==1&&Observer->Hits==1,TEXT("Thirty-two rapid repeat requests produce no extra cost or damage")); });
		Fresh([this]{ MakeTarget(); BoundaryFirstAccepted=Attack(); BoundaryStart=Now(); BoundaryPreviousElapsed=0; BoundaryEarlyRejected=false; });
		Add(0.5,[this]{ const double Elapsed=Now()-BoundaryStart; BoundaryPreviousElapsed=Elapsed; BoundaryEarlyRejected=Elapsed<static_cast<double>(0.6f)&&!Attack()&&Near(SP(),90)&&Near(HP(),80); });
		AddWhen([this]{
			const double Elapsed=Now()-BoundaryStart;
			if (Elapsed<static_cast<double>(0.6f)) { BoundaryPreviousElapsed=Elapsed; return false; }
			return true; // Execute the attack in this same first sampled world frame, without another delay step.
		},[this]{
			const double Elapsed=Now()-BoundaryStart, Threshold=static_cast<double>(0.6f);
			const double FrameDelta=Pawn->GetWorld()->GetDeltaSeconds(), SampleDelta=Elapsed-BoundaryPreviousElapsed;
			const bool FirstEligibleFrame=BoundaryPreviousElapsed<Threshold&&Elapsed>=Threshold
				&& SampleDelta>0&&SampleDelta<=FrameDelta+0.0001&&Elapsed-Threshold<=FrameDelta+0.0001;
			const bool Accepted=Attack();
			Case(TEXT("D2"),BoundaryFirstAccepted&&BoundaryEarlyRejected&&FirstEligibleFrame&&Accepted&&Near(SP(),80)&&Near(HP(),60),TEXT("Per-frame sampling rejects before cooldown and attacks in the first eligible world frame"));
			Test->AddInfo(FString::Printf(TEXT("MELEE_COOLDOWN_BOUNDARY previous_world_time=%.9f current_world_time=%.9f previous_elapsed=%.9f elapsed=%.9f threshold=%.9f sample_delta=%.9f world_delta=%.9f first_eligible_frame=%d game_seconds=true"),
				BoundaryStart+BoundaryPreviousElapsed,BoundaryStart+Elapsed,BoundaryPreviousElapsed,Elapsed,Threshold,SampleDelta,FrameDelta,FirstEligibleFrame)); });
		Fresh([this]{ MakeTarget(); Stamina->TryConsumeStamina(90); Observer->ResetRecords(); Observer->Target=Target;
			Case(TEXT("D3"),Attack()&&Near(SP(),0)&&Near(HP(),80)&&Near(Observer->Spent,10),TEXT("Exactly ten stamina funds one valid hit without underflow")); });
		Fresh([this]{ MakeTarget(); TargetHealth->ApplyDamage(80); Observer->ResetRecords(); Observer->Target=Target;
			Case(TEXT("D4"),Attack()&&Near(HP(),0)&&TargetHealth->IsDead()&&Observer->Deaths==1&&Observer->TargetChanges==1&&Near(Combat->GetLastAppliedDamage(),20),TEXT("Exactly twenty remaining reaches zero and fires death once")); });
		Add(0.65,[this]{ Stamina->ResetStamina(); const int32 Deaths=Observer->Deaths; const int32 Changes=Observer->TargetChanges;
			Case(TEXT("D5"),Attack()&&Near(HP(),0)&&Observer->Deaths==Deaths&&Observer->TargetChanges==Changes&&Near(SP(),90)&&Near(Combat->GetLastAppliedDamage(),0),TEXT("Dead target takes no repeat damage or death event; accepted empty hit still costs ten")); });
		Fresh([this]{ MakeTarget(); Observer->bDestroyTargetOnStart=true;
			Case(TEXT("D6_before"),Attack()&&!Target.IsValid()&&Observer->Hits==0&&Observer->TargetChanges==0&&Near(SP(),90)&&!Combat->IsAttacking(),TEXT("Target destroyed during Started callback is safely skipped")); });
		Fresh([this]{ MakeTarget(); Observer->bDestroyTargetOnDamage=true;
			Case(TEXT("D6"),Attack()&&!Target.IsValid()&&Observer->TargetChanges==1&&Near(Observer->LastTargetHealth,80)&&Near(SP(),90)&&!Combat->IsAttacking(),TEXT("Target destroyed during actual health callback receives one hit without stale-object access")); });
		Fresh([this]{ MakeTarget(); Observer->bKillOwnerOnStart=true;
			Case(TEXT("D7"),Attack()&&Health->IsDead()&&Near(HP(),100)&&Near(SP(),90)&&Observer->CancelledFinishes==1&&Observer->Hits==0&&Combat->GetAttackCooldownRemaining()>0.59f,
				TEXT("Owner death during attack cancels damage and retains committed fee/cooldown")); });
		Fresh([this]{ MakeTarget(); Observer->bCancelOnPayment=true;
			Case(TEXT("D7_payment"),Attack()&&Near(HP(),100)&&Near(SP(),90)&&Observer->Starts==0&&Observer->CancelledFinishes==1&&Combat->GetAttackCooldownRemaining()>0.59f,
				TEXT("Cancellation during stamina notification cannot open hit window or refund committed request")); });
	}
	void Cleanup()
	{
		if (bCleaned) { return; } bCleaned=true;
		if (PC.IsValid()) { PC->FlushPressedKeys(); }
		if (Combat.IsValid()&&Observer.IsValid())
		{
			Combat->OnAttackStarted.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Started);
			Combat->OnAttackHit.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Hit);
			Combat->OnAttackFinished.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Finished);
		}
		if (Stamina.IsValid()&&Observer.IsValid()) { Stamina->OnStaminaChanged.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::StaminaChanged); }
		for (auto& Fixture:Fixtures) { if (Fixture.IsValid()) { Fixture->Destroy(); } }
		if (Cap) { Cap->Set(PreviousCap,ECVF_SetByConsole); }
	}
	FAutomationTestBase* Test;
	int32 Suite,Step=0;
	TWeakObjectPtr<AWastelandAdventureCharacter> Pawn;
	TWeakObjectPtr<APlayerController> PC;
	TWeakObjectPtr<UWACombatComponent> Combat;
	TWeakObjectPtr<UWAHealthComponent> Health,TargetHealth;
	TWeakObjectPtr<UWAStaminaComponent> Stamina;
	TStrongObjectPtr<UWAMeleeTestObserver> Observer;
	TWeakObjectPtr<AActor> Floor,Target;
	TArray<TWeakObjectPtr<AActor>> Fixtures;
	TArray<FStep> Steps;
	FVector MoveOrigin;
	IConsoleVariable* Cap=nullptr;
	float PreviousCap=0;
	double CreatedAt=FPlatformTime::Seconds(),StepStarted=0,BoundaryStart=0,BoundaryPreviousElapsed=0;
	bool bInitialized=false,bCleaned=false,BoundaryFirstAccepted=false,BoundaryEarlyRejected=false;
};
bool RunMeleePIE(FAutomationTestBase* Test,int32 Suite)
{
	if (GEditor->PlayWorld) { Test->AddError(TEXT("Stop existing PIE before melee acceptance; user session is not replaced")); return false; }
	ADD_LATENT_AUTOMATION_COMMAND(FEditorLoadMap(TEXT("/Game/ThirdPerson/Lvl_ThirdPerson")));
	ADD_LATENT_AUTOMATION_COMMAND(FStartPIECommand(false));
	ADD_LATENT_AUTOMATION_COMMAND(FMeleePIECommand(Test,Suite));
	ADD_LATENT_AUTOMATION_COMMAND(FEndPlayMapCommand());
	return true;
}
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAMeleeRulesPIE,"WastelandAdventure.Combat.MeleeRulesPIE",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
bool FWAMeleeRulesPIE::RunTest(const FString& Parameters) { return WastelandAdventure::Tests::RunMeleePIE(this,0); }
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAMeleeStatePIE,"WastelandAdventure.Combat.MeleeStatePIE",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
bool FWAMeleeStatePIE::RunTest(const FString& Parameters) { return WastelandAdventure::Tests::RunMeleePIE(this,1); }
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAMeleeBoundaryPIE,"WastelandAdventure.Combat.MeleeBoundaryPIE",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
bool FWAMeleeBoundaryPIE::RunTest(const FString& Parameters) { return WastelandAdventure::Tests::RunMeleePIE(this,2); }
#endif
