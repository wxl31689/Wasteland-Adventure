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
	void Paid(TFunction<void()> Setup,TFunction<void()> Verify,double Delay=0.22)
	{
		Fresh([this,Setup=MoveTemp(Setup)]{Setup(); LastAccepted=Attack();});
		Add(Delay,MoveTemp(Verify));
	}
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
		Fresh([this]{MakeTarget();LastAccepted=Attack();
			Case(TEXT("A2"),LastAccepted&&Near(SP(),90)&&Near(Observer->Spent,10)&&Near(HP(),100),TEXT("Charge ten at start; no early damage"));
			Case(TEXT("A6"),Near(Combat->GetAttackCooldownRemaining(),0.6f,0.0001f),TEXT("Cooldown starts at paid acceptance"));
			const float CD=Combat->GetAttackCooldownRemaining();
			Case(TEXT("A7"),!Attack()&&Near(SP(),90)&&Near(HP(),100)&&Near(Combat->GetAttackCooldownRemaining(),CD),TEXT("Repeated request before hit is free and cannot restart cooldown"));});
		Add(0.22,[this]{Case(TEXT("A3"),Near(Combat->GetLastAppliedDamage(),20)&&Near(Observer->HitDamage,20),TEXT("Actual notify delivers twenty once"));Case(TEXT("A4"),Near(HP(),80)&&Observer->TargetChanges==1,TEXT("Target changes 100 to 80 at animation event"));});
		Add(0.35,[this]{Case(TEXT("A1"),LastAccepted&&Observer->Starts==1&&Observer->Finishes==1&&!Combat->IsAttacking(),TEXT("Accepted attack completes once at montage end"));});
		Paid([]{},[this]{Case(TEXT("A5"),LastAccepted&&Near(SP(),90)&&Near(Combat->GetLastAppliedDamage(),0)&&Observer->Hits==0,TEXT("Empty paid swing resolves no damage"));});
		Paid([this]{MakeTarget();},[this]{Case(TEXT("C1"),LastAccepted&&Near(HP(),80),TEXT("Forward target hit at notify"));});
		Paid([this]{MakeTarget(-160);},[this]{Case(TEXT("C2"),LastAccepted&&Near(HP(),100)&&Observer->Hits==0,TEXT("Rear target not hit"));});
		Paid([this]{MakeTarget(260);},[this]{Case(TEXT("C3"),LastAccepted&&Near(HP(),100)&&Observer->Hits==0,TEXT("Nearest surface beyond 220 is not hit"));});
		Paid([this]{MakeTarget(180);Box(Pawn->GetActorLocation()+FVector(110,0,0),FVector(5,200,200),false);},[this]{Case(TEXT("C4"),LastAccepted&&Near(HP(),100)&&Near(SP(),90)&&Observer->Hits==0,TEXT("Wall blocks notify hit"));});
		Paid([this]{MakeTarget(100);Box(Pawn->GetActorLocation()+FVector(50,0,0),FVector(2,200,200),false);},[this]{Case(TEXT("C4_thin"),LastAccepted&&Near(HP(),100)&&Observer->Hits==0,TEXT("Thin wall blocks initial overlapping sphere"));});
		Paid([this]{MakeTarget(190);Box(Pawn->GetActorLocation()+FVector(130,0,0),FVector(15,80,80),false);},[this]{Case(TEXT("C5"),LastAccepted&&Near(HP(),100)&&Observer->Hits==0,TEXT("No-health first blocker is not skipped"));});
		Paid([]{},[this]{Case(TEXT("C6"),LastAccepted&&Near(Health->GetCurrentHealth(),100)&&Observer->Hits==0,TEXT("Owner never takes own damage"));});
		Paid([this]{MakeTarget();Observer->bResolveTwiceOnStart=true;Observer->bReenterOnDamage=true;Observer->bReenterOnHit=true;},[this]{Case(TEXT("C7"),LastAccepted&&Near(HP(),80)&&Near(SP(),90)&&Observer->TargetChanges==1&&Observer->Hits==1&&Near(Observer->FirstResolveDamage,0)&&Near(Observer->SecondResolveDamage,0)&&Observer->RejectedReentries==3,TEXT("Early resolve forbidden and notify callbacks cannot double-hit"));});
		Paid([this]{AActor* T=MakeTarget();UBoxComponent* Extra=NewObject<UBoxComponent>(T);T->AddInstanceComponent(Extra);Extra->SetupAttachment(T->GetRootComponent());Extra->SetRelativeLocation(FVector(-5,0,0));Extra->SetBoxExtent(FVector(20,40,75));Extra->SetCollisionProfileName(TEXT("BlockAll"));Extra->RegisterComponent();},[this]{Case(TEXT("C8"),LastAccepted&&Near(HP(),80)&&Observer->TargetChanges==1&&Observer->Hits==1,TEXT("Multiple primitives deduct once"));});
		Paid([this]{MakeTarget(140);AActor* Far=Box(Pawn->GetActorLocation()+FVector(200,0,0),FVector(15,45,80),true);SecondHealth=Far->FindComponentByClass<UWAHealthComponent>();},[this]{Case(TEXT("C9"),LastAccepted&&Near(HP(),80)&&SecondHealth.IsValid()&&Near(SecondHealth->GetCurrentHealth(),100)&&Combat->GetLastHitActor()==Target.Get()&&Observer->Hits==1,TEXT("Only nearest valid blocker receives twenty"));});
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
		Paid([this]{MakeTarget();Pawn->StartSprint();WasSprinting=Stamina->IsSprinting();},[this]{
			Case(TEXT("B6"),WasSprinting&&LastAccepted&&!Stamina->IsSprinting()&&Near(Movement()->MaxWalkSpeed,500)&&Near(SP(),90)&&Near(HP(),80),TEXT("Sprint stops at start and notify deals twenty"));MoveOrigin=Pawn->GetActorLocation();});
		Add(0.35,[this]{PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W,IE_Pressed,1));});
		Add(0.2,[this]{Case(TEXT("B7"),!Combat->IsAttacking()&&Movement()->IsMovingOnGround()&&Pawn->GetActorLocation().X>MoveOrigin.X+0.1&&Pawn->GetVelocity().Size2D()>0,TEXT("Held movement works after animated attack ends"));PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W,IE_Released,0));});
	}
	void BuildBoundaries()
	{
		Paid([this]{MakeTarget();},[this]{int32 More=0;for(int32 I=0;I<32;++I){More+=Attack()?1:0;}Case(TEXT("D1"),LastAccepted&&More==0&&Near(SP(),90)&&Near(HP(),80)&&Observer->Starts==1&&Observer->Hits==1,TEXT("Rapid repeats cannot duplicate animated hit"));});
		Fresh([this]{MakeTarget();BoundaryFirstAccepted=Attack();BoundaryStart=Now();BoundaryPreviousElapsed=0;BoundaryEarlyRejected=false;});
		Add(0.5,[this]{BoundaryPreviousElapsed=Now()-BoundaryStart;BoundaryEarlyRejected=BoundaryPreviousElapsed<static_cast<double>(0.6f)&&!Attack()&&Near(SP(),90)&&Near(HP(),80);});
		AddWhen([this]{double E=Now()-BoundaryStart;if(E<static_cast<double>(0.6f)){BoundaryPreviousElapsed=E;return false;}return true;},[this]{
			double E=Now()-BoundaryStart,Threshold=static_cast<double>(0.6f),Frame=Pawn->GetWorld()->GetDeltaSeconds(),Delta=E-BoundaryPreviousElapsed;
			BoundaryFrameValid=BoundaryPreviousElapsed<Threshold&&E>=Threshold&&Delta>0&&Delta<=Frame+0.0001&&E-Threshold<=Frame+0.0001;LastAccepted=Attack();
			Test->AddInfo(FString::Printf(TEXT("MELEE_COOLDOWN_BOUNDARY previous_elapsed=%.9f elapsed=%.9f threshold=%.9f world_delta=%.9f first_eligible_frame=%d"),BoundaryPreviousElapsed,E,Threshold,Frame,BoundaryFrameValid));});
		Add(0.22,[this]{Case(TEXT("D2"),BoundaryFirstAccepted&&BoundaryEarlyRejected&&BoundaryFrameValid&&LastAccepted&&Near(SP(),80)&&Near(HP(),60),TEXT("First cooldown-eligible frame starts next attack; its notify deals second twenty"));});
		Paid([this]{MakeTarget();Stamina->TryConsumeStamina(90);Observer->ResetRecords();Observer->Target=Target;},[this]{Case(TEXT("D3"),LastAccepted&&Near(SP(),0)&&Near(HP(),80)&&Near(Observer->Spent,10),TEXT("Exactly ten permits one notify hit"));});
		Paid([this]{MakeTarget();TargetHealth->ApplyDamage(80);Observer->ResetRecords();Observer->Target=Target;},[this]{Case(TEXT("D4"),LastAccepted&&Near(HP(),0)&&TargetHealth->IsDead()&&Observer->Deaths==1&&Observer->TargetChanges==1&&Near(Combat->GetLastAppliedDamage(),20),TEXT("Notify lethally removes remaining twenty once"));});
		Add(0.65,[this]{Stamina->ResetStamina();LastAccepted=Attack();});
		Add(0.22,[this]{Case(TEXT("D5"),LastAccepted&&Near(HP(),0)&&Observer->Deaths==1&&Observer->TargetChanges==1&&Near(SP(),90)&&Near(Combat->GetLastAppliedDamage(),0),TEXT("Dead target gets no second damage or death notification"));});
		Paid([this]{MakeTarget();Observer->bDestroyTargetOnStart=true;},[this]{Case(TEXT("D6_before"),LastAccepted&&!Target.IsValid()&&Observer->Hits==0&&Observer->TargetChanges==0&&Near(SP(),90)&&!Combat->IsAttacking(),TEXT("Destroyed-before-hit target is skipped safely and animation completes"));},0.55);
		Paid([this]{MakeTarget();Observer->bDestroyTargetOnDamage=true;},[this]{Case(TEXT("D6"),LastAccepted&&!Target.IsValid()&&Observer->TargetChanges==1&&Near(Observer->LastTargetHealth,80)&&Near(SP(),90)&&!Combat->IsAttacking(),TEXT("Target destruction in notify damage callback is safe"));},0.55);
		Fresh([this]{MakeTarget();Observer->bKillOwnerOnStart=true;Case(TEXT("D7"),Attack()&&Health->IsDead()&&Near(HP(),100)&&Near(SP(),90)&&Observer->CancelledFinishes==1&&Observer->Hits==0&&Combat->GetAttackCooldownRemaining()>0.59f,TEXT("Death during start cancels future notify damage retaining cost"));});
		Fresh([this]{MakeTarget();Observer->bCancelOnPayment=true;Case(TEXT("D7_payment"),Attack()&&Near(HP(),100)&&Near(SP(),90)&&Observer->Starts==0&&Observer->CancelledFinishes==1&&Combat->GetAttackCooldownRemaining()>0.59f,TEXT("Payment cancellation never opens notify window"));});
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
	bool LastAccepted=false,WasSprinting=false,BoundaryFrameValid=false;
	TWeakObjectPtr<UWAHealthComponent> SecondHealth;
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
