#if WITH_EDITOR && WITH_DEV_AUTOMATION_TESTS

#include "Components/WACombatComponent.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAStaminaComponent.h"
#include "Tests/WAMeleeTestObserver.h"
#include "WastelandAdventureCharacter.h"
#include "Animation/AnimInstance.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Editor.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/AutomationTest.h"
#include "Misc/Paths.h"
#include "Tests/AutomationEditorCommon.h"
#include "UnrealClient.h"
#include "UObject/StrongObjectPtr.h"

namespace WastelandAdventure::Tests
{
/** Rendered real-map input scenarios. No call to the production TryAttack bypasses Enhanced Input. */
class FMeleeInputPIECommand final : public IAutomationLatentCommand
{
public:
	explicit FMeleeInputPIECommand(FAutomationTestBase* InTest) : Test(InTest) {}
	virtual ~FMeleeInputPIECommand() override { Cleanup(); }
	virtual bool Update() override
	{
		if (FPlatformTime::Seconds()-CreatedAt>180) { Test->AddError(TEXT("Melee graphical input PIE timed out")); Cleanup(); return true; }
		UWorld* World=GEditor ? GEditor->PlayWorld : nullptr;
		if (!World) { return false; }
		if (!bInitialized)
		{
			Pawn=Cast<AWastelandAdventureCharacter>(UGameplayStatics::GetPlayerCharacter(World,0)); PC=UGameplayStatics::GetPlayerController(World,0);
			if (!Pawn.IsValid()||!PC.IsValid()) { return false; }
			Combat=Pawn->GetCombatComponent(); S=Pawn->GetStaminaComponent(); H=Pawn->GetHealthComponent();
			Cube=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
			if (!Combat.IsValid()||!S.IsValid()||!H.IsValid()||!Cube.IsValid()) { Test->AddError(TEXT("Native player components or actual Engine Cube mesh missing")); return true; }
			Observer.Reset(NewObject<UWAMeleeTestObserver>()); Observer->OwnerPawn=Pawn; Observer->Component=Combat;
			Combat->OnAttackStarted.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Started);
			Combat->OnAttackHit.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Hit);
			Combat->OnAttackFinished.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Finished);
			S->OnStaminaChanged.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::StaminaChanged);
			Fps=IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS")); if(Fps){PreviousCap=Fps->GetFloat();Fps->Set(60,ECVF_SetByConsole);}
			Frames=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Verification/Phase3_3Acceptance"),FString::Printf(TEXT("GraphicalInput-%s"),*FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S"))));
			IFileManager::Get().MakeDirectory(*Frames,true);
			Floor=VisibleBox(FVector(50000,0,-50),FVector(10000,5000,50),false);
			Prepare(320); BuildSteps(); StepStarted=Now(); bInitialized=true;
			Test->AddInfo(FString::Printf(TEXT("MELEE_GRAPHICAL_BEGIN map=%s pawn=%s mesh=%s screenshots=%s rendered=true input=PlayerController.InputKey_EnhancedInput"),*World->GetPathName(),*Pawn->GetClass()->GetPathName(),*Cube->GetPathName(),*Frames));
		}
		if(Step>=Steps.Num()){Cleanup();return true;}
		if(Now()-StepStarted<Steps[Step].Delay){return false;}
		Steps[Step].Run();++Step;StepStarted=Now();return false;
	}
private:
	struct FStep { double Delay; TFunction<void()> Run; };
	void Add(double Delay,TFunction<void()> Run){Steps.Add({Delay,MoveTemp(Run)});}
	void Fresh(double TargetX,TFunction<void()> Run){Add(0.75,[this,TargetX,Run=MoveTemp(Run)]{Prepare(TargetX);Run();});}
	double Now() const{return Pawn->GetWorld()->GetTimeSeconds();}
	UCharacterMovementComponent* Movement() const{return Pawn->GetCharacterMovement();}
	float HP() const{return TargetHealth.IsValid()?TargetHealth->GetCurrentHealth():-1;}
	float SP() const{return S->GetCurrentStamina();}
	bool Near(float A,float B,float Epsilon=0.01f) const{return FMath::Abs(A-B)<=Epsilon;}
	void Key(const FKey& KeyValue,EInputEvent Event){PC->InputKey(FInputKeyEventArgs::CreateSimulated(KeyValue,Event,Event==IE_Released?0.0f:1.0f));}
	void Press(){Key(EKeys::LeftMouseButton,IE_Pressed);}
	void Release(){Key(EKeys::LeftMouseButton,IE_Released);}
	void Capture(const TCHAR* ID)
	{
		if(GEngine){GEngine->AddOnScreenDebugMessage(DebugKey,3.0f,FColor::Yellow,FString::Printf(TEXT("WA 3.3 %s | Target HP %.1f | Player HP %.1f | SP %.1f | CD %.3f | Sprint %d Dodge %d Air %d"),ID,HP(),H->GetCurrentHealth(),SP(),Combat->GetAttackCooldownRemaining(),S->IsSprinting(),Pawn->IsDodging(),Movement()->IsFalling()));}
		const FString Filename=FPaths::Combine(Frames,FString(ID)+TEXT(".png"));
		FScreenshotRequest::RequestScreenshot(Filename,false,false);
		Test->AddInfo(FString::Printf(TEXT("MELEE_GRAPHICAL_FRAME case=%s path=%s"),ID,*Filename));
	}
	void Check(const TCHAR* ID,bool bPass,const TCHAR* Detail)
	{
		Test->TestTrue(*FString::Printf(TEXT("%s %s"),ID,Detail),bPass);
		Test->AddInfo(FString::Printf(TEXT("MELEE_GRAPHICAL case=%s status=%s detail=\"%s\" hp=%.3f owner_hp=%.3f sp=%.3f cd=%.6f starts=%d hits=%d sprint=%d dodge=%d falling=%d"),
			ID,bPass?TEXT("PASS"):TEXT("FAIL"),Detail,HP(),H->GetCurrentHealth(),SP(),Combat->GetAttackCooldownRemaining(),Observer->Starts,Observer->Hits,S->IsSprinting(),Pawn->IsDodging(),Movement()->IsFalling()));
		Capture(ID);
	}
	AActor* VisibleBox(const FVector& Location,const FVector& HalfExtent,bool bHealth)
	{
		FActorSpawnParameters Params;Params.ObjectFlags|=RF_Transient;
		AActor* Actor=Pawn->GetWorld()->SpawnActor<AActor>(AActor::StaticClass(),Params);
		UStaticMeshComponent* Mesh=NewObject<UStaticMeshComponent>(Actor);Actor->SetRootComponent(Mesh);Actor->AddInstanceComponent(Mesh);
		Mesh->SetStaticMesh(Cube.Get());Mesh->SetCollisionProfileName(TEXT("BlockAll"));Mesh->SetWorldScale3D(HalfExtent/50.0);Mesh->RegisterComponent();Actor->SetActorLocation(Location);Actor->SetCanBeDamaged(true);Fixtures.Add(Actor);
		if(bHealth){UWAHealthComponent* Health=NewObject<UWAHealthComponent>(Actor);Actor->AddInstanceComponent(Health);Health->RegisterComponent();Health->OnHealthChanged.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::TargetChanged);}
		return Actor;
	}
	void Prepare(double TargetX)
	{
		for(auto& Fixture:Fixtures){if(Fixture.IsValid()&&Fixture!=Floor){Fixture->Destroy();}}
		Fixtures.Empty();if(Floor.IsValid()){Fixtures.Add(Floor);}
		PC->FlushPressedKeys();Pawn->CancelDodge();Pawn->StopJumping();Pawn->StopSprint();Movement()->StopMovementImmediately();H->ResetHealth();S->ResetStamina();
		Test->TestTrue(TEXT("Graphical fixture reset teleports actual Blueprint player"),Pawn->TeleportTo(FVector(50000,0,Pawn->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2),FRotator::ZeroRotator));
		Movement()->SetMovementMode(MOVE_Walking);PC->SetControlRotation(FRotator(-10,0,0));
		Observer->ResetRecords();Target=VisibleBox(Pawn->GetActorLocation()+FVector(TargetX,0,0),FVector(20,45,80),true);
		TargetHealth=Target->FindComponentByClass<UWAHealthComponent>();Observer->Target=Target;
	}
	void BuildSteps()
	{
		Add(0.75,[this]{MoveOrigin=Pawn->GetActorLocation();Key(EKeys::W,IE_Pressed);});
		Add(0.35,[this]{Key(EKeys::W,IE_Released);Movement()->StopMovementImmediately();Pawn->SetActorRotation(FRotator::ZeroRotator);
			const double Distance=FVector::Dist2D(Pawn->GetActorLocation(),Target->GetActorLocation());
			Check(TEXT("G1"),Pawn->GetActorLocation().X>MoveOrigin.X+50&&Distance<235&&HP()==100,TEXT("Actual held W moves player into target range"));});
		Add(0.05,[this]{Press();});
		Add(0.22,[this]{Check(TEXT("G2"),Near(HP(),80)&&Near(SP(),90)&&Observer->Starts==1&&Observer->Hits==1,TEXT("Mouse left input hits target 100 to 80 and charges 100 to 90"));Release();});
		Add(0.05,[this]{Press();});
		Add(0.05,[this]{Release();});
		Add(0.05,[this]{Press();});
		Add(0.05,[this]{Check(TEXT("G3"),Near(HP(),80)&&Near(SP(),90)&&Observer->Starts==1&&Combat->GetAttackCooldownRemaining()>0,TEXT("Rapid distinct left clicks during cooldown change no HP or stamina"));Release();});
		Add(0.45,[this]{Press();});
		Add(0.22,[this]{Check(TEXT("G4"),Near(HP(),60)&&Near(SP(),80)&&Observer->Starts==2&&Observer->Hits==2,TEXT("Fresh left click after cooldown produces exactly one second hit"));Release();});
		Fresh(160,[this]{VisibleBox(Pawn->GetActorLocation()+FVector(280,0,0),FVector(5,150,150),false);Press();});
		Add(0.22,[this]{Check(TEXT("G5"),Near(HP(),80)&&Near(SP(),90),TEXT("Wall behind target does not block target hit"));Release();});
		Fresh(180,[this]{VisibleBox(Pawn->GetActorLocation()+FVector(110,0,0),FVector(5,150,150),false);Press();});
		Add(0.22,[this]{Check(TEXT("G6"),Near(HP(),100)&&Near(SP(),90)&&Observer->Hits==0,TEXT("Wall between player and target blocks damage"));Release();});
		Fresh(260,[this]{Press();});
		Add(0.22,[this]{Check(TEXT("G7"),Near(HP(),100)&&Near(SP(),90)&&Observer->Hits==0,TEXT("Visible target outside 220 cm sweep remains unharmed"));Release();});
		Fresh(200,[this]{Key(EKeys::W,IE_Pressed);Key(EKeys::LeftShift,IE_Pressed);});
		Add(0.1,[this]{bWasSprinting=S->IsSprinting()&&Movement()->MaxWalkSpeed>700;SampleSP=SP();Press();});
		Add(0.22,[this]{Check(TEXT("G8"),bWasSprinting&&Near(HP(),80)&&!S->IsSprinting()&&Near(Movement()->MaxWalkSpeed,500)&&SampleSP-SP()>=9.99f&&SampleSP-SP()<12,
			TEXT("Left click during real Shift sprint stops sprint and commits one attack"));Release();Key(EKeys::LeftShift,IE_Released);Key(EKeys::W,IE_Released);Movement()->StopMovementImmediately();});
		Fresh(160,[this]{S->TryConsumeStamina(91);Key(EKeys::W,IE_Pressed);Key(EKeys::LeftShift,IE_Pressed);});
		Add(0.05,[this]{bWasSprinting=S->IsSprinting();SampleSP=SP();Press();});
		Add(0.05,[this]{Check(TEXT("G8_rejected"),bWasSprinting&&S->IsSprinting()&&Near(Movement()->MaxWalkSpeed,750)&&Near(HP(),100)&&Observer->Starts==0&&SampleSP-SP()<2&&Near(Combat->GetAttackCooldownRemaining(),0),
			TEXT("Unaffordable mouse attack preserves existing sprint and incurs only ordinary per-second sprint drain"));Release();Key(EKeys::LeftShift,IE_Released);Key(EKeys::W,IE_Released);Movement()->StopMovementImmediately();});
		Fresh(220,[this]{Key(EKeys::LeftControl,IE_Pressed);});
		Add(0.05,[this]{bWasDodging=Pawn->IsDodging();SampleSP=SP();Press();});
		Add(0.05,[this]{Check(TEXT("G9"),bWasDodging&&Pawn->IsDodging()&&Near(SampleSP,75)&&Near(SP(),75)&&Near(HP(),100)&&Observer->Starts==0,
			TEXT("Actual left click within active Ctrl dodge is rejected without attack cost"));Release();Key(EKeys::LeftControl,IE_Released);});
		Fresh(160,[this]{Key(EKeys::SpaceBar,IE_Pressed);});
		Add(0.1,[this]{bWasFalling=Movement()->IsFalling();Press();});
		Add(0.05,[this]{Check(TEXT("G10"),bWasFalling&&Movement()->IsFalling()&&Near(HP(),100)&&Near(SP(),100)&&Observer->Starts==0,
			TEXT("Left click during real Space jump is rejected without attack cost"));Release();Key(EKeys::SpaceBar,IE_Released);});
		Fresh(160,[this]{S->TryConsumeStamina(91);Press();});
		Add(0.05,[this]{Check(TEXT("G11"),Near(SP(),9)&&Near(HP(),100)&&Observer->Starts==0&&Near(Combat->GetAttackCooldownRemaining(),0),TEXT("Nine stamina left click produces no attack, cost or cooldown"));Release();});
		Fresh(160,[this]{H->ApplyDamage(1000);Press();});
		Add(0.05,[this]{Check(TEXT("G12"),H->IsDead()&&Near(H->GetCurrentHealth(),0)&&Near(SP(),100)&&Near(HP(),100)&&Observer->Starts==0,
			TEXT("Dead player left click cannot attack the visible target"));Release();});
		Fresh(160,[this]{Press();});
		Add(0.22,[this]{bInitialHoldHit=Near(HP(),80)&&Near(SP(),90);});
		Add(0.65,[this]{Check(TEXT("G13"),bInitialHoldHit&&!H->IsDead()&&Near(HP(),80)&&Near(SP(),90)&&Observer->Starts==1&&Near(Combat->GetAttackCooldownRemaining(),0),
			TEXT("After explicit reset a held mouse button attacks once and does not auto-repeat past cooldown"));Release();MoveOrigin=Pawn->GetActorLocation();Key(EKeys::A,IE_Pressed);});
		Add(0.2,[this]{Check(TEXT("G14"),!Combat->IsAttacking()&&Pawn->GetActorLocation().Y<MoveOrigin.Y-5&&Pawn->GetVelocity().Size2D()>0&&Movement()->IsMovingOnGround(),
			TEXT("Actual A movement resumes after attack without a stuck attack state"));Key(EKeys::A,IE_Released);});
		Add(0.1,[this]{TArray<UWACombatComponent*> C;Pawn->GetComponents(C);TArray<UWAHealthComponent*> HC;Pawn->GetComponents(HC);TArray<UWAStaminaComponent*> SC;Pawn->GetComponents(SC);
			Check(TEXT("G15"),C.Num()==1&&HC.Num()==1&&SC.Num()==1&&Pawn->GetMesh()->GetAnimInstance()!=nullptr&&Target.IsValid()&&Target->FindComponentByClass<UStaticMeshComponent>()!=nullptr,
				TEXT("Real map player keeps one component authority and original animation alongside visible training actor"));});
		Add(0.1,[this]{Test->AddInfo(FString::Printf(TEXT("MELEE_GRAPHICAL_FINISHED cases=16 frames=%s no_assets_saved=true no_direct_attack_calls=true"),*Frames));});
	}
	void Cleanup()
	{
		if(bCleaned){return;}bCleaned=true;
		if(PC.IsValid()){PC->FlushPressedKeys();}
		if(Combat.IsValid()&&Observer.IsValid()){
			Combat->OnAttackStarted.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Started);
			Combat->OnAttackHit.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Hit);
			Combat->OnAttackFinished.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Finished);}
		if(S.IsValid()&&Observer.IsValid()){S->OnStaminaChanged.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::StaminaChanged);}
		for(auto& Fixture:Fixtures){if(Fixture.IsValid()){Fixture->Destroy();}}
		if(Fps){Fps->Set(PreviousCap,ECVF_SetByConsole);}if(GEngine){GEngine->RemoveOnScreenDebugMessage(DebugKey);}
	}
	static constexpr uint64 DebugKey=330033;
	FAutomationTestBase* Test;
	TWeakObjectPtr<AWastelandAdventureCharacter> Pawn;
	TWeakObjectPtr<APlayerController> PC;
	TWeakObjectPtr<UWACombatComponent> Combat;
	TWeakObjectPtr<UWAHealthComponent> H,TargetHealth;
	TWeakObjectPtr<UWAStaminaComponent> S;
	TWeakObjectPtr<UStaticMesh> Cube;
	TStrongObjectPtr<UWAMeleeTestObserver> Observer;
	TWeakObjectPtr<AActor> Floor,Target;
	TArray<TWeakObjectPtr<AActor>> Fixtures;
	TArray<FStep> Steps;
	IConsoleVariable* Fps=nullptr;
	FString Frames;
	FVector MoveOrigin;
	float PreviousCap=0,SampleSP=0;
	double CreatedAt=FPlatformTime::Seconds(),StepStarted=0;
	int32 Step=0;
	bool bInitialized=false,bCleaned=false,bWasSprinting=false,bWasDodging=false,bWasFalling=false,bInitialHoldHit=false;
};
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAMeleeInputPIETest,"WastelandAdventure.Combat.MeleeInputPIE",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
bool FWAMeleeInputPIETest::RunTest(const FString& Parameters)
{
	if(GEditor->PlayWorld){AddError(TEXT("Stop existing PIE before graphical melee input acceptance"));return false;}
	ADD_LATENT_AUTOMATION_COMMAND(FEditorLoadMap(TEXT("/Game/ThirdPerson/Lvl_ThirdPerson")));
	ADD_LATENT_AUTOMATION_COMMAND(FStartPIECommand(false));
	ADD_LATENT_AUTOMATION_COMMAND(WastelandAdventure::Tests::FMeleeInputPIECommand(this));
	ADD_LATENT_AUTOMATION_COMMAND(FEndPlayMapCommand());
	return true;
}
#endif
