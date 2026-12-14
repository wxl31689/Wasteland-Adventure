#include "Gameplay/WATrainingArena.h"
#include "Gameplay/WATrainingTarget.h"
#include "WastelandAdventureCharacter.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAStaminaComponent.h"
#include "Components/WACombatComponent.h"
#include "Components/WAPlayerLifeComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Engine/Canvas.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UObject/ConstructorHelpers.h"
AWATrainingArena::AWATrainingArena()
{
	PrimaryActorTick.bCanEverTick=false;Scene=CreateDefaultSubobject<USceneComponent>(TEXT("Scene"));SetRootComponent(Scene);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	auto Box=[this](const TCHAR* Name,FVector Location,FVector Scale,FRotator Rotation=FRotator::ZeroRotator){UStaticMeshComponent* Mesh=CreateDefaultSubobject<UStaticMeshComponent>(Name);Mesh->SetupAttachment(Scene);Mesh->SetStaticMesh(Cube.Object);Mesh->SetRelativeLocation(Location);Mesh->SetRelativeScale3D(Scale);Mesh->SetRelativeRotation(Rotation);Mesh->SetCollisionProfileName(TEXT("BlockAll"));};
	Box(TEXT("TrainingFloor"),FVector(0,0,-50),FVector(40,40,1));
	Box(TEXT("BlockingWall"),FVector(500,350,150),FVector(0.3,5,3));
	Box(TEXT("Ramp"),FVector(0,900,100),FVector(6,4,0.5),FRotator(20,0,0));
	Box(TEXT("Platform"),FVector(500,900,150),FVector(4,4,0.5));
}
void AWATrainingArena::BeginPlay()
{
	Super::BeginPlay();FActorSpawnParameters Params;Params.Owner=this;
	Target=GetWorld()->SpawnActor<AWATrainingTarget>(AWATrainingTarget::StaticClass(),GetActorLocation()+FVector(160,0,82),FRotator::ZeroRotator,Params);
}
bool AWATrainingArena::EnterTraining(AWastelandAdventureCharacter* Player)
{
	if(!Player||Player->GetHealthComponent()->IsDead()){return false;}
	Player->ResetTransientActions();const FVector Start=GetActorLocation()+FVector(0,0,Player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2);
	if(!Player->TeleportTo(Start,FRotator::ZeroRotator)){return false;}
	Player->GetCharacterMovement()->SetMovementMode(MOVE_Walking);Player->GetLifeComponent()->SetRespawnPoint(Player->GetActorTransform());
	if(APlayerController* PC=Cast<APlayerController>(Player->GetController())){PC->SetControlRotation(FRotator(-12,0,0));PC->ClientSetHUD(AWATrainingHUD::StaticClass());}return true;
}
void AWATrainingArena::ResetTargets(){if(IsValid(Target)){Target->ResetTarget();}}
void AWATrainingHUD::DrawHUD()
{
	Super::DrawHUD();AWastelandAdventureCharacter* P=PlayerOwner?Cast<AWastelandAdventureCharacter>(PlayerOwner->GetPawn()):nullptr;if(!P||!Canvas){return;}
	DrawRect(FLinearColor(0,0,0,0.65f),18,18,490,126);
	DrawText(FString::Printf(TEXT("HEALTH %.0f / 100     STAMINA %.0f / 100"),P->GetHealthComponent()->GetCurrentHealth(),P->GetStaminaComponent()->GetCurrentStamina()),FLinearColor::White,30,28,nullptr,1.2f);
	float HP=0;for(TActorIterator<AWATrainingTarget> It(GetWorld());It;++It){HP=It->GetHealthComponent()->GetCurrentHealth();break;}
	DrawText(FString::Printf(TEXT("TARGET %.0f     ATTACK COOLDOWN %.2f"),HP,P->GetCombatComponent()->GetAttackCooldownRemaining()),FLinearColor(0.2f,0.9f,1),30,58);
	DrawText(TEXT("LMB Attack   Shift Sprint   Ctrl Dodge   R Reset Target"),FLinearColor::White,30,84);
	DrawText(TEXT("K Test Player Death   F5 Enter Training"),FLinearColor::White,30,108);
	if(P->GetLifeComponent()->IsDeadLocked()){DrawText(FString::Printf(TEXT("YOU DIED - Respawn in %.1f"),P->GetLifeComponent()->GetRespawnRemaining()),FLinearColor::Red,Canvas->ClipX*0.3f,Canvas->ClipY*0.4f,nullptr,2);}
}
