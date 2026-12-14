#if WITH_EDITOR && WITH_DEV_AUTOMATION_TESTS
#include "WastelandAdventureCharacter.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAStaminaComponent.h"
#include "Components/WACombatComponent.h"
#include "Components/WAHitFeedbackComponent.h"
#include "Components/WAPlayerLifeComponent.h"
#include "Gameplay/WATrainingArena.h"
#include "Gameplay/WATrainingTarget.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Editor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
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

namespace WastelandAdventure::Tests
{
class FPhase3Command final : public IAutomationLatentCommand
{
public:
	FPhase3Command(FAutomationTestBase* InTest,int32 InCap,int32 InMode):Test(InTest),Cap(InCap),Mode(InMode){}
	virtual ~FPhase3Command() override{Cleanup();}
	virtual bool Update() override
	{
		if(FPlatformTime::Seconds()-Created>240){Test->AddError(TEXT("Phase3 rendered PIE timeout"));Cleanup();return true;}
		UWorld* World=GEditor?GEditor->PlayWorld:nullptr;if(!World){return false;}
		if(!bReady)
		{
			P=Cast<AWastelandAdventureCharacter>(UGameplayStatics::GetPlayerCharacter(World,0));PC=UGameplayStatics::GetPlayerController(World,0);if(!P.IsValid()||!PC.IsValid()){return false;}
			H=P->GetHealthComponent();S=P->GetStaminaComponent();C=P->GetCombatComponent();F=P->GetHitFeedbackComponent();L=P->GetLifeComponent();
			Fps=IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS"));OldCap=Fps->GetFloat();Fps->Set(Cap,ECVF_SetByConsole);
			Arena=World->SpawnActor<AWATrainingArena>(AWATrainingArena::StaticClass(),FVector(65000,0,1000),FRotator::ZeroRotator);
			if(!Arena.IsValid()||!Arena->GetTarget()||!Arena->EnterTraining(P.Get())){Test->AddError(TEXT("Actual training arena/player setup failed"));return true;}
			Target=Arena->GetTarget();TH=Target->GetHealthComponent();TF=Target->GetFeedbackComponent();
			Frames=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Verification/Phase3Complete"),FString::Printf(TEXT("Frames-%s-%d-%d"),*FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S")),Mode,Cap));IFileManager::Get().MakeDirectory(*Frames,true);
			if(Mode==0){FeedbackSteps();}else if(Mode==1){LifeSteps();}else{StabilitySteps();}
			Started=Now();StepStart=Now();bReady=true;
		}
		++Samples;
		if(Step>=Steps.Num())
		{
			Test->AddInfo(FString::Printf(TEXT("PHASE3_CADENCE mode=%d cap=%d samples=%d game_seconds=%.3f measured_fps=%.3f deaths=%d respawns=%d"),Mode,Cap,Samples,Now()-Started,Samples/FMath::Max(0.01,Now()-Started),L->GetDeathCount(),L->GetRespawnCount()));Cleanup();return true;
		}
		if(Now()-StepStart<Steps[Step].Delay){return false;}
		Steps[Step].Run();++Step;StepStart=Now();return false;
	}
private:
	struct FStep{double Delay;TFunction<void()> Run;};
	void Add(double Delay,TFunction<void()> Run){Steps.Add({Delay,MoveTemp(Run)});}
	double Now() const{return P->GetWorld()->GetTimeSeconds();}
	void Key(FKey K,EInputEvent E){PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,E,E==IE_Released?0:1));}
	void Click(){Key(EKeys::LeftMouseButton,IE_Pressed);AddRelease=true;}
	void Release(){if(AddRelease){Key(EKeys::LeftMouseButton,IE_Released);AddRelease=false;}}
	void Check(const TCHAR* Name,bool Pass){Test->TestTrue(Name,Pass);Test->AddInfo(FString::Printf(TEXT("PHASE3_CASE mode=%d cap=%d case=%s status=%s hp=%.2f sp=%.2f target=%.2f feedback=%d dead=%d attack=%d"),Mode,Cap,Name,Pass?TEXT("PASS"):TEXT("FAIL"),H->GetCurrentHealth(),S->GetCurrentStamina(),TH->GetCurrentHealth(),TF->GetFeedbackCount(),L->IsDeadLocked(),C->IsAttacking()));}
	void Frame(const TCHAR* Name){FScreenshotRequest::RequestScreenshot(FPaths::Combine(Frames,FString(Name)+TEXT(".png")),true,false);}
	void Reset(){PC->FlushPressedKeys();H->ResetHealth();P->ResetTransientActions();F->ClearFeedback();S->ResetStamina();Arena->ResetTargets();Arena->EnterTraining(P.Get());}
	AActor* Wall(FVector Location)
	{
		AActor* A=P->GetWorld()->SpawnActor<AActor>();UStaticMeshComponent* Mesh=NewObject<UStaticMeshComponent>(A);A->SetRootComponent(Mesh);A->AddInstanceComponent(Mesh);Mesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));Mesh->SetCollisionProfileName(TEXT("BlockAll"));Mesh->RegisterComponent();A->SetActorScale3D(FVector(0.15,2,3));A->SetActorLocation(Location);return A;
	}
	void FeedbackSteps()
	{
		Add(0.5,[this]{Check(TEXT("NativeComponentsAndAssets"),F->HitMontage&&L->DeathMontage&&F->HitMontage->GetSkeleton()==C->GetAttackMontage()->GetSkeleton()&&!F->PrimaryComponentTick.bCanEverTick&&!L->PrimaryComponentTick.bCanEverTick&&!F->GetIsReplicated()&&!L->GetIsReplicated());Count=TF->GetFeedbackCount();Frame(TEXT("TrainingReady"));Click();});
		Add(0.03,[this]{Release();Check(TEXT("WindupHasNoFeedback"),TH->GetCurrentHealth()==100&&TF->GetFeedbackCount()==Count&&S->GetCurrentStamina()==90);});
		Add(0.20,[this]{Check(TEXT("NativeHitOneFeedback"),TH->GetCurrentHealth()==80&&TF->GetFeedbackCount()==Count+1&&TF->IsReacting()&&S->GetCurrentStamina()==90);Frame(TEXT("TargetHitFlash"));});
		Add(0.30,[this]{Check(TEXT("FeedbackTimerRestores"),!TF->IsReacting());});
		Add(0.25,[this]{Reset();Count=TF->GetFeedbackCount();Blocker=Wall(P->GetActorLocation()+FVector(85,0,0));Click();});
		Add(0.03,[this]{Release();});
		Add(0.23,[this]{Check(TEXT("WallNoDamageNoFeedback"),TH->GetCurrentHealth()==100&&TF->GetFeedbackCount()==Count&&S->GetCurrentStamina()==90);Blocker->Destroy();Blocker.Reset();});
		Add(0.55,[this]{Reset();Count=TF->GetFeedbackCount();Target->SetActorLocation(P->GetActorLocation()+FVector(500,0,-16));Click();});
		Add(0.03,[this]{Release();});
		Add(0.23,[this]{Check(TEXT("OutOfRangeNoFeedback"),TH->GetCurrentHealth()==100&&TF->GetFeedbackCount()==Count);});
		Add(0.55,[this]{Reset();Count=F->GetFeedbackCount();UGameplayStatics::ApplyDamage(P.Get(),20,PC.Get(),Target.Get(),nullptr);Check(TEXT("PlayerHitCommitsOnce"),H->GetCurrentHealth()==80&&F->GetFeedbackCount()==Count+1&&F->IsReacting());});
		Add(0.04,[this]{Check(TEXT("PlayerHitMontageActuallyPlaying"),P->GetMesh()->GetAnimInstance()->Montage_IsPlaying(F->HitMontage));Check(TEXT("HitReactBlocksAttackDodgeSprint"),!C->TryAttack()&&!P->TryDodge()&&S->GetCurrentStamina()==100);P->StartSprint();Check(TEXT("HitReactNoSprintCost"),!S->IsSprinting());Key(EKeys::SpaceBar,IE_Pressed);Frame(TEXT("PlayerHitReact"));});
		Add(0.07,[this]{Key(EKeys::SpaceBar,IE_Released);Check(TEXT("HitReactBlocksJump"),!P->GetCharacterMovement()->IsFalling());});
		Add(0.25,[this]{Check(TEXT("ReactEndRestoresAttack"),!F->IsReacting()&&C->TryAttack());});
		Add(0.7,[this]{Reset();SavedMontage=F->HitMontage;F->HitMontage=nullptr;UGameplayStatics::ApplyDamage(P.Get(),5,PC.Get(),Target.Get(),nullptr);Check(TEXT("MissingFeedbackAnimationPreservesHP"),H->GetCurrentHealth()==95);F->HitMontage=SavedMontage.Get();});
		Add(0.3,[this]{Count=TF->GetFeedbackCount();UGameplayStatics::ApplyDamage(Target.Get(),1000,PC.Get(),P.Get(),nullptr);Check(TEXT("LethalHitFeedbackOnce"),TH->IsDead()&&TF->GetFeedbackCount()==Count+1);UGameplayStatics::ApplyDamage(Target.Get(),20,PC.Get(),P.Get(),nullptr);TH->RestoreHealth(100);Check(TEXT("DeadTargetNoRepeatedFeedback"),TH->GetCurrentHealth()==0&&TF->GetFeedbackCount()==Count+1&&Target->GetDeathCount()==1);Frame(TEXT("TargetDead"));});
		Add(0.3,[this]{Target->ResetTarget();Check(TEXT("ExplicitTargetResetRestores"),TH->GetCurrentHealth()==100&&!TH->IsDead()&&Target->GetVisual()->GetCollisionEnabled()!=ECollisionEnabled::NoCollision&&!TF->IsReacting());});
	}
	void LifeSteps()
	{
		Add(0.5,[this]{Check(TEXT("LifeInitial100"),H->GetCurrentHealth()==100&&S->GetCurrentStamina()==100&&!L->IsDeadLocked()&&L->RespawnDelay==3);S->TryConsumeStamina(30);Click();});
		Add(0.03,[this]{Release();Key(EKeys::K,IE_Pressed);});
		Add(0.03,[this]{Key(EKeys::K,IE_Released);DeathPosition=P->GetActorLocation();Check(TEXT("DeathDuringWindupCancels"),H->IsDead()&&L->IsDeadLocked()&&!C->IsAttacking()&&TH->GetCurrentHealth()==100&&L->GetDeathCount()==1);Check(TEXT("DeadMovementAndInputLocked"),P->GetCharacterMovement()->MovementMode==MOVE_None&&PC->IsMoveInputIgnored()&&PC->IsLookInputIgnored()&&L->GetRespawnRemaining()>2.7f);Check(TEXT("DeathMontageVisible"),P->GetMesh()->GetAnimInstance()->Montage_IsPlaying(L->DeathMontage));Key(EKeys::W,IE_Pressed);Key(EKeys::LeftShift,IE_Pressed);Key(EKeys::SpaceBar,IE_Pressed);Key(EKeys::LeftControl,IE_Pressed);Click();P->DoMove(1,1);P->DoLook(20,20);P->Jump();H->RestoreHealth(100);H->ApplyDamage(20);Frame(TEXT("PlayerDead"));});
		Add(0.3,[this]{Release();Check(TEXT("DeadRejectsActionsNoFee"),!C->TryAttack()&&!P->TryDodge()&&!S->IsSprinting()&&S->GetCurrentStamina()==60&&H->GetCurrentHealth()==0&&TH->GetCurrentHealth()==100&&P->GetActorLocation().Equals(DeathPosition,0.1f)&&L->GetDeathCount()==1);});
		Add(3.0,[this]{PC->FlushPressedKeys();Check(TEXT("TimedRespawnHPStaminaPosition"),!H->IsDead()&&!L->IsDeadLocked()&&H->GetCurrentHealth()==100&&S->GetCurrentStamina()==100&&P->GetActorLocation().Equals(L->GetRespawnPoint().GetLocation(),3)&&L->GetRespawnCount()==1);Check(TEXT("RespawnClearsLocksCooldownsTimers"),!PC->IsMoveInputIgnored()&&!PC->IsLookInputIgnored()&&L->GetRespawnRemaining()==0&&C->GetAttackCooldownRemaining()==0&&P->GetDodgeCooldownRemaining()==0&&!P->IsDodging()&&!C->IsAttacking());Frame(TEXT("PlayerRespawned"));Origin=P->GetActorLocation();Key(EKeys::W,IE_Pressed);});
		Add(0.18,[this]{Key(EKeys::W,IE_Released);Check(TEXT("RespawnMovementWorks"),FVector::Dist2D(P->GetActorLocation(),Origin)>20);Reset();});
		Add(0.3,[this]{Click();});
		Add(0.03,[this]{Release();});
		Add(0.23,[this]{Check(TEXT("RespawnCanFightAgain"),TH->GetCurrentHealth()==80&&S->GetCurrentStamina()==90);});
		Add(0.5,[this]{Reset();Count=TF->GetFeedbackCount();});
		for(int32 I=0;I<5;++I)
		{
			Add(0.7,[this]{Click();});Add(0.03,[this]{Release();});Add(0.23,[this,I]{Check(*FString::Printf(TEXT("FiveHitChain%d"),I+1),TH->GetCurrentHealth()==100-(I+1)*20&&TF->GetFeedbackCount()==Count+I+1);});
		}
		Add(0.5,[this]{Check(TEXT("FifthHitTargetDiesOnce"),TH->IsDead()&&Target->GetVisual()->GetCollisionEnabled()==ECollisionEnabled::NoCollision&&Target->GetDeathCount()==1);Click();});
		Add(0.03,[this]{Release();});Add(0.23,[this]{Check(TEXT("CorpseHasNoDamageOrFeedback"),TH->GetCurrentHealth()==0&&TF->GetFeedbackCount()==Count+5);Frame(TEXT("FiveHitsTargetDead"));Key(EKeys::R,IE_Pressed);});
		Add(0.05,[this]{Key(EKeys::R,IE_Released);Check(TEXT("RResetsNativeTarget"),TH->GetCurrentHealth()==100&&!TH->IsDead()&&Target->GetVisual()->GetCollisionEnabled()!=ECollisionEnabled::NoCollision);});
		Add(0.6,[this]{Reset();Check(TEXT("DodgeBeforeDeathAccepted"),P->TryDodge());H->ApplyDamage(1000);});
		Add(0.12,[this]{Check(TEXT("DeathClearsDodgeAndRecovery"),L->IsDeadLocked()&&!P->IsDodging()&&!S->IsSprinting()&&!S->IsRecovering()&&!S->IsComponentTickEnabled()&&P->GetDodgeCooldownRemaining()==0);});
		Add(3.1,[this]{Check(TEXT("SecondLifeRestoresAll"),!L->IsDeadLocked()&&L->GetDeathCount()==2&&L->GetRespawnCount()==2&&H->GetCurrentHealth()==100&&S->GetCurrentStamina()==100);H->ApplyDamage(1000);});
		Add(0.1,[this]{H->ResetHealth();Check(TEXT("ExplicitResetCancelsPendingRespawn"),!L->IsDeadLocked()&&L->GetRespawnRemaining()==0&&L->GetRespawnCount()==3&&!PC->IsMoveInputIgnored());});
		Add(3.2,[this]{Check(TEXT("NoStaleRespawnAfterReset"),L->GetRespawnCount()==3&&H->GetCurrentHealth()==100);});
	}
	void StabilitySteps()
	{
		Add(0.5,[this]{Check(TEXT("StabilityInitial"),H->GetCurrentHealth()==100&&S->GetCurrentStamina()==100);});
		for(int32 I=0;I<5;++I)
		{
			Add(0.3,[this]{Reset();Count=TF->GetFeedbackCount();Click();});
			Add(0.03,[this]{Release();Key(EKeys::LeftMouseButton,IE_Pressed);Key(EKeys::LeftMouseButton,IE_Released);});
			Add(0.23,[this,I]{Check(*FString::Printf(TEXT("Cycle%dOneRealHit"),I+1),TH->GetCurrentHealth()==80&&TF->GetFeedbackCount()==Count+1&&S->GetCurrentStamina()==90);});
			Add(0.5,[this]{Key(EKeys::R,IE_Pressed);Key(EKeys::R,IE_Released);Key(EKeys::LeftShift,IE_Pressed);Key(EKeys::W,IE_Pressed);});
			Add(0.2,[this]{PC->FlushPressedKeys();P->TryDodge();H->ApplyDamage(1000);});
			Add(3.15,[this,I]{Check(*FString::Printf(TEXT("Cycle%dCleanRespawn"),I+1),L->GetDeathCount()==I+1&&L->GetRespawnCount()==I+1&&!L->IsDeadLocked()&&!P->IsDodging()&&!C->IsAttacking()&&H->GetCurrentHealth()==100&&S->GetCurrentStamina()==100&&TH->GetCurrentHealth()==100&&L->GetRespawnRemaining()==0&&!PC->IsMoveInputIgnored());});
		}
		Add(0.2,[this]{Reset();Frame(TEXT("FiveCyclesComplete"));H->ApplyDamage(1000);Check(TEXT("PIEExitWithPendingRespawn"),L->GetRespawnRemaining()>0);});
	}
	void Cleanup(){if(bCleaned){return;}bCleaned=true;if(PC.IsValid()){PC->FlushPressedKeys();}if(Blocker.IsValid()){Blocker->Destroy();}if(F.IsValid()&&SavedMontage.IsValid()){F->HitMontage=SavedMontage.Get();}if(Fps){Fps->Set(OldCap,ECVF_SetByConsole);}}
	FAutomationTestBase* Test;int32 Cap,Mode,Step=0,Count=0,Samples=0;bool bReady=false,bCleaned=false,AddRelease=false;double Created=FPlatformTime::Seconds(),Started=0,StepStart=0;IConsoleVariable* Fps=nullptr;float OldCap=0;TArray<FStep> Steps;FString Frames;FVector DeathPosition,Origin;
	TWeakObjectPtr<AWastelandAdventureCharacter>P;TWeakObjectPtr<APlayerController>PC;TWeakObjectPtr<UWAHealthComponent>H,TH;TWeakObjectPtr<UWAStaminaComponent>S;TWeakObjectPtr<UWACombatComponent>C;TWeakObjectPtr<UWAHitFeedbackComponent>F,TF;TWeakObjectPtr<UWAPlayerLifeComponent>L;TWeakObjectPtr<AWATrainingArena>Arena;TWeakObjectPtr<AWATrainingTarget>Target;TWeakObjectPtr<AActor>Blocker;TWeakObjectPtr<UAnimMontage>SavedMontage;
};
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAP3Feedback30,"WastelandAdventure.Phase3.FeedbackState30FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAP3Feedback60,"WastelandAdventure.Phase3.FeedbackState60FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAP3Life30,"WastelandAdventure.Phase3.DeathRespawn30FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAP3Life60,"WastelandAdventure.Phase3.DeathRespawn60FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAP3Stability30,"WastelandAdventure.Phase3.Stability30FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAP3Stability60,"WastelandAdventure.Phase3.Stability60FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
static bool RunPhase3(FAutomationTestBase* Test,int32 Cap,int32 Mode){if(GEditor->PlayWorld){Test->AddError(TEXT("Stop user PIE before acceptance"));return false;}ADD_LATENT_AUTOMATION_COMMAND(FEditorLoadMap(TEXT("/Game/ThirdPerson/Lvl_ThirdPerson")));ADD_LATENT_AUTOMATION_COMMAND(FStartPIECommand(false));ADD_LATENT_AUTOMATION_COMMAND(WastelandAdventure::Tests::FPhase3Command(Test,Cap,Mode));ADD_LATENT_AUTOMATION_COMMAND(FEndPlayMapCommand());return true;}
bool FWAP3Feedback30::RunTest(const FString&){return RunPhase3(this,30,0);}bool FWAP3Feedback60::RunTest(const FString&){return RunPhase3(this,60,0);}
bool FWAP3Life30::RunTest(const FString&){return RunPhase3(this,30,1);}bool FWAP3Life60::RunTest(const FString&){return RunPhase3(this,60,1);}
bool FWAP3Stability30::RunTest(const FString&){return RunPhase3(this,30,2);}bool FWAP3Stability60::RunTest(const FString&){return RunPhase3(this,60,2);}
#endif
