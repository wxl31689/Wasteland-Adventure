#if WITH_EDITOR && WITH_DEV_AUTOMATION_TESTS
#include "Components/WACombatComponent.h"
#include "Tests/WAMeleeTestObserver.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/StrongObjectPtr.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAStaminaComponent.h"
#include "WastelandAdventureCharacter.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Editor.h"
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
#include "UObject/UnrealType.h"

namespace WastelandAdventure::Tests
{
class FAttackHitTimingCommand final : public IAutomationLatentCommand
{
public:
	FAttackHitTimingCommand(FAutomationTestBase* InTest,int32 InCap):Test(InTest),Cap(InCap){}
	virtual ~FAttackHitTimingCommand() override { Cleanup(); }
	virtual bool Update() override
	{
		if(FPlatformTime::Seconds()-Created>180){Test->AddError(TEXT("Hit timing PIE timeout"));Cleanup();return true;}
		UWorld* World=GEditor?GEditor->PlayWorld:nullptr;
		if(!World){return false;}
		if(!bReady)
		{
			P=Cast<AWastelandAdventureCharacter>(UGameplayStatics::GetPlayerCharacter(World,0));PC=UGameplayStatics::GetPlayerController(World,0);
			if(!P.IsValid()||!PC.IsValid()){return false;}
			C=P->GetCombatComponent();S=P->GetStaminaComponent();H=P->GetHealthComponent();A=P->GetMesh()->GetAnimInstance();M=C->GetAttackMontage();
			if(!M.IsValid()||!A.IsValid()){Test->AddError(TEXT("Formal Blueprint montage reference/animation missing"));return true;}
			Fps=IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS"));OldCap=Fps->GetFloat();Fps->Set(Cap,ECVF_SetByConsole);
			FActorSpawnParameters Params;Params.ObjectFlags|=RF_Transient;Floor=World->SpawnActor<AActor>(AActor::StaticClass(),Params);
			UBoxComponent* Box=NewObject<UBoxComponent>(Floor.Get());Floor->SetRootComponent(Box);Floor->AddInstanceComponent(Box);Box->SetBoxExtent(FVector(10000,5000,50));Box->SetCollisionProfileName(TEXT("BlockAll"));Box->RegisterComponent();Floor->SetActorLocation(FVector(50000,0,-50));
			Frames=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Verification/Phase3_4_2"),FString::Printf(TEXT("Frames-%s-%d"),*FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S")),Cap));IFileManager::Get().MakeDirectory(*Frames,true);
			Observer.Reset(NewObject<UWAMeleeTestObserver>());Observer->OwnerPawn=P;Observer->Component=C;
			C->OnAttackStarted.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Started);
			C->OnAttackHit.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Hit);
			C->OnAttackFinished.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::Finished);
			Reset();Build();StepStart=Now();bReady=true;
		}
		if(Step>=Steps.Num()){Cleanup();return true;}
		if(Now()-StepStart<Steps[Step].Delay){return false;}
		Steps[Step].Run();++Step;StepStart=Now();return false;
	}
private:
	struct FStep{double Delay;TFunction<void()> Run;};
	void Add(double Delay,TFunction<void()> Run){Steps.Add({Delay,MoveTemp(Run)});}
	double Now() const{return P->GetWorld()->GetTimeSeconds();}
	UCharacterMovementComponent* Move() const{return P->GetCharacterMovement();}
	void Key(FKey K,EInputEvent E){PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,E,E==IE_Released?0:1));}
	void Reset()
	{
		PC->FlushPressedKeys();P->CancelDodge();P->StopSprint();P->StopJumping();Move()->StopMovementImmediately();H->ResetHealth();S->ResetStamina();
		P->TeleportTo(FVector(50000,0,P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2),FRotator::ZeroRotator);Move()->SetMovementMode(MOVE_Walking);PC->SetControlRotation(FRotator(-10,0,0));
		if(!Target.IsValid())
		{
			FActorSpawnParameters Params;Params.ObjectFlags|=RF_Transient;Target=P->GetWorld()->SpawnActor<AActor>(AActor::StaticClass(),Params);
			UStaticMeshComponent* Mesh=NewObject<UStaticMeshComponent>(Target.Get());Target->SetRootComponent(Mesh);Target->AddInstanceComponent(Mesh);Mesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));Mesh->SetCollisionProfileName(TEXT("BlockAll"));Mesh->RegisterComponent();Target->SetActorScale3D(FVector(0.4,0.9,1.6));Target->SetCanBeDamaged(true);
			TH=NewObject<UWAHealthComponent>(Target.Get());Target->AddInstanceComponent(TH.Get());TH->RegisterComponent();TH->OnHealthChanged.AddUniqueDynamic(Observer.Get(),&UWAMeleeTestObserver::TargetChanged);
		}
		Target->SetActorLocation(P->GetActorLocation()+FVector(160,0,0));TH->ResetHealth();Observer->ResetRecords();Observer->Target=Target;
	}
	float HP() const{return TH.IsValid()?TH->GetCurrentHealth():-1;}
	int32 CurrentId() const{const FAnimMontageInstance* I=A->GetActiveInstanceForMontage(M.Get());return I?I->GetInstanceID():INDEX_NONE;}
	void FakeNotify(int32 Id){FBranchingPointNotifyPayload Payload(P->GetMesh(),M.Get(),&M->Notifies[0],Id);A->OnPlayMontageNotifyBegin.Broadcast(TEXT("AttackHitCheck"),Payload);}

	void Check(const TCHAR* Name,bool Pass){Test->TestTrue(Name,Pass);Test->AddInfo(FString::Printf(TEXT("HIT_TIMING_CASE cap=%d case=%s status=%s active=%d slot=%.4f sp=%.3f target_hp=%.3f owner_hp=%.3f cd=%.6f position=%.3f"),Cap,Name,Pass?TEXT("PASS"):TEXT("FAIL"),C->IsAttackAnimationPlaying(),A->GetSlotMontageLocalWeight(TEXT("DefaultSlot")),S->GetCurrentStamina(),HP(),H->GetCurrentHealth(),C->GetAttackCooldownRemaining(),A->Montage_GetPosition(M.Get())));}
	void Frame(const TCHAR* Name){FScreenshotRequest::RequestScreenshot(FPaths::Combine(Frames,FString(Name)+TEXT(".png")),false,false);}
	void Build()
	{
		Add(0.5,[this]{Check(TEXT("NativeNotifyAsset"),M->Notifies.Num()==1&&M->Notifies[0].Notify&&M->Notifies[0].Notify->GetNotifyName()==TEXT("AttackHitCheck")&&FMath::IsNearlyEqual(M->Notifies[0].GetTime(),0.30f));const bool Accepted=C->TryAttack();OldId=CurrentId();Check(TEXT("StartChargesButNeverHits"),Accepted&&C->IsAttacking()&&HP()==100&&S->GetCurrentStamina()==90&&Observer->Hits==0);FakeNotify(OldId);Check(TEXT("EarlyNotifyAndPublicResolveRejected"),HP()==100&&C->ResolveAttackHit()==0&&Observer->Hits==0);Frame(TEXT("BeforeNotify"));});
		Add(0.05,[this]{Check(TEXT("WindupStillNoDamage"),HP()==100&&S->GetCurrentStamina()==90&&C->IsAttacking());});
		Add(0.17,[this]{const double Elapsed=Observer->LastDamageAtWorldTime-Observer->StartedAtWorldTime;Check(TEXT("NativeHitAtAnimationFrame"),HP()==80&&S->GetCurrentStamina()==90&&Observer->Hits==1&&Observer->TargetChanges==1&&C->GetLastAppliedDamage()==20&&Elapsed>=0.10&&Elapsed<=0.21);Test->AddInfo(FString::Printf(TEXT("HIT_FRAME_ACTUAL cap=%d start=%.9f damage=%.9f elapsed=%.9f expected=0.15"),Cap,Observer->StartedAtWorldTime,Observer->LastDamageAtWorldTime,Elapsed));FakeNotify(OldId);FakeNotify(OldId);Check(TEXT("DuplicateNotifyNeverRechargesOrRehits"),HP()==80&&S->GetCurrentStamina()==90&&Observer->Hits==1&&C->ResolveAttackHit()==0);Frame(TEXT("AfterNotify"));});
		Add(0.4,[this]{FakeNotify(OldId);Check(TEXT("EndedAttackRejectsOldNotify"),!C->IsAttacking()&&Observer->Finishes==1&&HP()==80&&Observer->Hits==1);});
		Add(0.15,[this]{Reset();C->TryAttack();Check(TEXT("OldInstanceCannotHitNewAttack"),CurrentId()!=OldId&&HP()==100);FakeNotify(OldId);Check(TEXT("OldPayloadHasNoEffect"),HP()==100&&S->GetCurrentStamina()==90&&Observer->Hits==0);});
		Add(0.22,[this]{Check(TEXT("NewAttackOwnNotifyWorks"),HP()==80&&Observer->Hits==1);});
		Add(0.75,[this]{Reset();C->TryAttack();OldId=CurrentId();C->CancelAttack();});
		Add(0.25,[this]{FakeNotify(OldId);Check(TEXT("CancelBeforeHitRetainsFeeNoDamage"),HP()==100&&S->GetCurrentStamina()==90&&!C->IsAttacking()&&Observer->CancelledFinishes==1&&C->GetAttackCooldownRemaining()>0.2f);Frame(TEXT("CancelledBeforeHit"));});
		Add(0.75,[this]{Reset();C->TryAttack();});
		Add(0.04,[this]{A->Montage_Stop(0.05f,M.Get());});
		Add(0.25,[this]{Check(TEXT("ExternalInterruptionBeforeHit"),HP()==100&&S->GetCurrentStamina()==90&&!C->IsAttacking()&&Observer->CancelledFinishes==1);});
		Add(0.75,[this]{Reset();C->TryAttack();H->ApplyDamage(1000);});
		Add(0.25,[this]{Check(TEXT("DeathBeforeHit"),H->IsDead()&&HP()==100&&S->GetCurrentStamina()==90&&!C->IsAttacking()&&Observer->Hits==0);});
		Add(0.75,[this]{Reset();C->TryAttack();P->Jump();});
		Add(0.08,[this]{Check(TEXT("JumpBeforeHitCancels"),Move()->IsFalling()&&HP()==100&&S->GetCurrentStamina()==90&&!C->IsAttacking());P->StopJumping();});
		Add(1.4,[this]{Reset();C->TryAttack();Target->Destroy();});
		Add(0.6,[this]{Check(TEXT("DestroyedTargetCompletesSafely"),!Target.IsValid()&&Observer->Hits==0&&Observer->TargetChanges==0&&!C->IsAttacking()&&Observer->Finishes==1);});
		Add(0.75,[this]{Reset();C->TryAttack();A->Montage_SetPosition(M.Get(),0.99f);});
		Add(0.15,[this]{Check(TEXT("SkippedNotifyNoFallbackDamageOrLock"),HP()==100&&S->GetCurrentStamina()==90&&!C->IsAttacking()&&Observer->Finishes==1);});
		Add(0.75,[this]{Reset();UAnimMontage* Missing=DuplicateObject<UAnimMontage>(M.Get(),GetTransientPackage());Missing->Notifies.Empty();FObjectProperty* Property=FindFProperty<FObjectProperty>(UWACombatComponent::StaticClass(),TEXT("AttackMontage"));Property->SetObjectPropertyValue_InContainer(C.Get(),Missing);const bool Refused=!C->TryAttack();Property->SetObjectPropertyValue_InContainer(C.Get(),M.Get());Check(TEXT("MissingNotifyRejectsWithoutFee"),Refused&&HP()==100&&S->GetCurrentStamina()==100&&C->GetAttackCooldownRemaining()==0);});
		Add(0.2,[this]{Reset();C->TryAttack();});
		Add(0.85,[this]{Check(TEXT("AttackRecoveryDelay"),S->GetCurrentStamina()==90);});
		Add(0.4,[this]{Check(TEXT("AttackRecoveryAfterDelay"),S->GetCurrentStamina()>90&&S->IsRecovering());Test->AddInfo(FString::Printf(TEXT("HIT_TIMING_FINISHED cap=%d frames=%s no_assets_saved=true"),Cap,*Frames));});
	}
	void Cleanup(){if(bCleaned){return;}bCleaned=true;if(PC.IsValid()){PC->FlushPressedKeys();}if(C.IsValid()&&M.IsValid()){if(FObjectProperty* Property=FindFProperty<FObjectProperty>(UWACombatComponent::StaticClass(),TEXT("AttackMontage"))){Property->SetObjectPropertyValue_InContainer(C.Get(),M.Get());}}if(C.IsValid()&&Observer.IsValid()){C->OnAttackStarted.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Started);C->OnAttackHit.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Hit);C->OnAttackFinished.RemoveDynamic(Observer.Get(),&UWAMeleeTestObserver::Finished);}if(Target.IsValid()){Target->Destroy();}if(Floor.IsValid()){Floor->Destroy();}if(Fps){Fps->Set(OldCap,ECVF_SetByConsole);}}
	TStrongObjectPtr<UWAMeleeTestObserver> Observer;TWeakObjectPtr<AActor> Target;TWeakObjectPtr<UWAHealthComponent> TH;int32 OldId=INDEX_NONE;
	FAutomationTestBase* Test;int32 Cap,Step=0,InstanceId=INDEX_NONE;TWeakObjectPtr<AWastelandAdventureCharacter>P;TWeakObjectPtr<APlayerController>PC;TWeakObjectPtr<UWACombatComponent>C;TWeakObjectPtr<UWAStaminaComponent>S;TWeakObjectPtr<UWAHealthComponent>H;TWeakObjectPtr<UAnimInstance>A;TWeakObjectPtr<UAnimMontage>M;TWeakObjectPtr<AActor>Floor;IConsoleVariable* Fps=nullptr;float OldCap=0;TArray<FStep>Steps;FString Frames;FTransform Hand;FVector Origin;double Created=FPlatformTime::Seconds(),StepStart=0;bool bReady=false,bCleaned=false,bWasSprint=false;
};
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAHitTiming30,"WastelandAdventure.Combat.HitTiming30FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAHitTiming60,"WastelandAdventure.Combat.HitTiming60FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
static bool RunHitTiming(FAutomationTestBase* Test,int32 Cap){if(GEditor->PlayWorld){Test->AddError(TEXT("Stop user PIE before montage tests"));return false;}ADD_LATENT_AUTOMATION_COMMAND(FEditorLoadMap(TEXT("/Game/ThirdPerson/Lvl_ThirdPerson")));ADD_LATENT_AUTOMATION_COMMAND(FStartPIECommand(false));ADD_LATENT_AUTOMATION_COMMAND(WastelandAdventure::Tests::FAttackHitTimingCommand(Test,Cap));ADD_LATENT_AUTOMATION_COMMAND(FEndPlayMapCommand());return true;}
bool FWAHitTiming30::RunTest(const FString& Parameters){return RunHitTiming(this,30);}
bool FWAHitTiming60::RunTest(const FString& Parameters){return RunHitTiming(this,60);}
#endif
