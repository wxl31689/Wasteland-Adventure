#if WITH_EDITOR && WITH_DEV_AUTOMATION_TESTS
#include "Components/WACombatComponent.h"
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
class FCombatMontageCommand final : public IAutomationLatentCommand
{
public:
	FCombatMontageCommand(FAutomationTestBase* InTest,int32 InCap):Test(InTest),Cap(InCap){}
	virtual ~FCombatMontageCommand() override { Cleanup(); }
	virtual bool Update() override
	{
		if(FPlatformTime::Seconds()-Created>180){Test->AddError(TEXT("Montage PIE timeout"));Cleanup();return true;}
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
			Frames=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Verification/Phase3_4_1"),FString::Printf(TEXT("Frames-%s-%d"),*FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S")),Cap));IFileManager::Get().MakeDirectory(*Frames,true);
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
	void Reset(){PC->FlushPressedKeys();P->CancelDodge();P->StopSprint();P->StopJumping();Move()->StopMovementImmediately();H->ResetHealth();S->ResetStamina();P->TeleportTo(FVector(50000,0,P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2),FRotator::ZeroRotator);Move()->SetMovementMode(MOVE_Walking);PC->SetControlRotation(FRotator(-10,0,0));}
	void Check(const TCHAR* Name,bool Pass){Test->TestTrue(Name,Pass);Test->AddInfo(FString::Printf(TEXT("MONTAGE_CASE cap=%d case=%s status=%s active=%d slot=%.4f sp=%.3f hp=%.3f cd=%.6f position=%.3f"),Cap,Name,Pass?TEXT("PASS"):TEXT("FAIL"),C->IsAttackAnimationPlaying(),A->GetSlotMontageLocalWeight(TEXT("DefaultSlot")),S->GetCurrentStamina(),H->GetCurrentHealth(),C->GetAttackCooldownRemaining(),A->Montage_GetPosition(M.Get())));}
	void Frame(const TCHAR* Name){FScreenshotRequest::RequestScreenshot(FPaths::Combine(Frames,FString(Name)+TEXT(".png")),false,false);}
	void Build()
	{
		Add(0.5,[this]{
			Check(TEXT("Assets"),M->GetName()==TEXT("AM_Player_BasicAttack")&&!M->IsDynamicMontage()&&!M->HasRootMotion()&&M->SlotAnimTracks.Num()==1&&M->SlotAnimTracks[0].SlotName==TEXT("DefaultSlot")&&M->Notifies.Num()==1&&A->GetClass()->GetPathName().Contains(TEXT("ABP_Unarmed")));
			Hand=P->GetMesh()->GetSocketTransform(TEXT("hand_r"),RTS_Component);Origin=P->GetActorLocation();Frame(TEXT("IdleBefore"));Key(EKeys::LeftMouseButton,IE_Pressed);
		});
		Add(0.13,[this]{
			const FAnimMontageInstance* Instance=A->GetActiveInstanceForMontage(M.Get());InstanceId=Instance?Instance->GetInstanceID():INDEX_NONE;
			const float Angle=Hand.GetRotation().AngularDistance(P->GetMesh()->GetSocketTransform(TEXT("hand_r"),RTS_Component).GetRotation());
			Check(TEXT("LeftMouseActualPose"),C->IsAttackAnimationPlaying()&&InstanceId!=INDEX_NONE&&A->GetSlotMontageLocalWeight(TEXT("DefaultSlot"))>0.5f&&Angle>0.15f&&FMath::IsNearlyEqual(S->GetCurrentStamina(),90)&&FVector::Dist2D(Origin,P->GetActorLocation())<1);
			Test->AddInfo(FString::Printf(TEXT("MONTAGE_POSE cap=%d hand_r_angle=%.6f instance=%d asset_length=%.3f rate=%.3f"),Cap,Angle,InstanceId,M->GetPlayLength(),A->Montage_GetPlayRate(M.Get())));Frame(TEXT("AttackPose"));Key(EKeys::LeftMouseButton,IE_Released);
		});
		Add(0.03,[this]{Key(EKeys::LeftMouseButton,IE_Pressed);});
		Add(0.04,[this]{const FAnimMontageInstance* I=A->GetActiveInstanceForMontage(M.Get());Check(TEXT("OneAnimationPerInputCooldown"),I&&I->GetInstanceID()==InstanceId&&FMath::IsNearlyEqual(S->GetCurrentStamina(),90));Key(EKeys::LeftMouseButton,IE_Released);});
		Add(0.45,[this]{Check(TEXT("NormalEndReturnsLocomotion"),!C->IsAttackAnimationPlaying()&&A->GetSlotMontageLocalWeight(TEXT("DefaultSlot"))<0.01f&&!A->GetCurrentActiveMontage()&&Move()->IsMovingOnGround()&&P->GetVelocity().Size2D()<1);Frame(TEXT("IdleAfter"));Reset();});
		Add(0.15,[this]{Key(EKeys::W,IE_Pressed);});
		Add(0.2,[this]{Origin=P->GetActorLocation();Key(EKeys::LeftMouseButton,IE_Pressed);});
		Add(0.1,[this]{Check(TEXT("WalkAttackRetainsMovement"),C->IsAttackAnimationPlaying()&&P->GetActorLocation().X>Origin.X+5&&Move()->MaxWalkSpeed==500);Frame(TEXT("WalkAttack"));Key(EKeys::LeftMouseButton,IE_Released);Key(EKeys::W,IE_Released);});
		Add(0.7,[this]{Reset();Key(EKeys::W,IE_Pressed);Key(EKeys::LeftShift,IE_Pressed);});
		Add(0.3,[this]{bWasSprint=S->IsSprinting();Key(EKeys::LeftMouseButton,IE_Pressed);});
		Add(0.1,[this]{Check(TEXT("SprintAttackStopsSprint"),bWasSprint&&C->IsAttackAnimationPlaying()&&!S->IsSprinting()&&Move()->MaxWalkSpeed==500);Frame(TEXT("SprintAttack"));Key(EKeys::LeftMouseButton,IE_Released);Key(EKeys::LeftShift,IE_Released);Key(EKeys::W,IE_Released);});
		Add(0.7,[this]{Reset();C->TryAttack();});
		Add(0.1,[this]{A->Montage_Stop(0.05f,M.Get());});
		Add(0.15,[this]{Check(TEXT("ExternalInterruptionNoLock"),!C->IsAttackAnimationPlaying()&&!C->IsAttacking()&&FMath::IsNearlyEqual(S->GetCurrentStamina(),90)&&C->GetAttackCooldownRemaining()>0.2f);});
		Add(0.55,[this]{Reset();Check(TEXT("RestartAfterInterruption"),C->TryAttack()&&C->IsAttackAnimationPlaying());PC->FlushPressedKeys();Check(TEXT("InputFlushStopsVisual"),!C->IsAttackAnimationPlaying()&&C->GetAttackCooldownRemaining()>0.59f);});
		Add(0.75,[this]{Reset();C->TryAttack();H->ApplyDamage(1000);Check(TEXT("DeathStopsVisual"),H->IsDead()&&!C->IsAttackAnimationPlaying()&&!C->CanAttack()&&FMath::IsNearlyEqual(S->GetCurrentStamina(),90));});
		Add(0.75,[this]{Reset();C->TryAttack();Key(EKeys::SpaceBar,IE_Pressed);});
		Add(0.12,[this]{Check(TEXT("JumpInterruptsOnlyPresentation"),Move()->IsFalling()&&!C->IsAttackAnimationPlaying());Key(EKeys::SpaceBar,IE_Released);});
		Add(1.4,[this]{Reset();C->TryAttack();});
		Add(0.1,[this]{const bool Dodge=P->TryDodge();Check(TEXT("ActiveAttackRejectsDodge"),!Dodge&&!P->IsDodging()&&C->IsAttackAnimationPlaying()&&FMath::IsNearlyEqual(S->GetCurrentStamina(),90));});
		Add(1.2,[this]{Reset();FObjectProperty* Property=FindFProperty<FObjectProperty>(UWACombatComponent::StaticClass(),TEXT("AttackMontage"));Test->TestNotNull(TEXT("Configurable montage property exists"),Property);if(Property){Property->SetObjectPropertyValue_InContainer(C.Get(),nullptr);Check(TEXT("MissingMontageNoCostCooldown"),!C->TryAttack()&&S->GetCurrentStamina()==100&&C->GetAttackCooldownRemaining()==0&&!C->IsAttackAnimationPlaying());Property->SetObjectPropertyValue_InContainer(C.Get(),M.Get());}});
		Add(0.2,[this]{Reset();S->TryConsumeStamina(91);Check(TEXT("InsufficientNoAnimation"),!C->TryAttack()&&!C->IsAttackAnimationPlaying()&&S->GetCurrentStamina()==9);});
		Add(0.2,[this]{Test->AddInfo(FString::Printf(TEXT("MONTAGE_PIE_FINISHED cap=%d frames=%s damage_timing=montage_notify no_assets_saved=true"),Cap,*Frames));});
	}
	void Cleanup(){if(bCleaned){return;}bCleaned=true;if(PC.IsValid()){PC->FlushPressedKeys();}if(C.IsValid()&&M.IsValid()){if(FObjectProperty* Property=FindFProperty<FObjectProperty>(UWACombatComponent::StaticClass(),TEXT("AttackMontage"))){Property->SetObjectPropertyValue_InContainer(C.Get(),M.Get());}}if(Floor.IsValid()){Floor->Destroy();}if(Fps){Fps->Set(OldCap,ECVF_SetByConsole);}}
	FAutomationTestBase* Test;int32 Cap,Step=0,InstanceId=INDEX_NONE;TWeakObjectPtr<AWastelandAdventureCharacter>P;TWeakObjectPtr<APlayerController>PC;TWeakObjectPtr<UWACombatComponent>C;TWeakObjectPtr<UWAStaminaComponent>S;TWeakObjectPtr<UWAHealthComponent>H;TWeakObjectPtr<UAnimInstance>A;TWeakObjectPtr<UAnimMontage>M;TWeakObjectPtr<AActor>Floor;IConsoleVariable* Fps=nullptr;float OldCap=0;TArray<FStep>Steps;FString Frames;FTransform Hand;FVector Origin;double Created=FPlatformTime::Seconds(),StepStart=0;bool bReady=false,bCleaned=false,bWasSprint=false;
};
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAMontage30,"WastelandAdventure.Combat.Montage30FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWAMontage60,"WastelandAdventure.Combat.Montage60FPS",EAutomationTestFlags::EditorContext|EAutomationTestFlags::ProductFilter)
static bool RunMontage(FAutomationTestBase* Test,int32 Cap){if(GEditor->PlayWorld){Test->AddError(TEXT("Stop user PIE before montage tests"));return false;}ADD_LATENT_AUTOMATION_COMMAND(FEditorLoadMap(TEXT("/Game/ThirdPerson/Lvl_ThirdPerson")));ADD_LATENT_AUTOMATION_COMMAND(FStartPIECommand(false));ADD_LATENT_AUTOMATION_COMMAND(WastelandAdventure::Tests::FCombatMontageCommand(Test,Cap));ADD_LATENT_AUTOMATION_COMMAND(FEndPlayMapCommand());return true;}
bool FWAMontage30::RunTest(const FString& Parameters){return RunMontage(this,30);}
bool FWAMontage60::RunTest(const FString& Parameters){return RunMontage(this,60);}
#endif
