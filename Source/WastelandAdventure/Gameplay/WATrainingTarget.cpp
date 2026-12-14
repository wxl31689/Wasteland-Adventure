#include "Gameplay/WATrainingTarget.h"
#include "Components/WAHealthComponent.h"
#include "Components/WAHitFeedbackComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "WastelandAdventure.h"
AWATrainingTarget::AWATrainingTarget()
{
	PrimaryActorTick.bCanEverTick=false;SetCanBeDamaged(true);
	Visual=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("TargetMesh"));SetRootComponent(Visual);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	Visual->SetStaticMesh(Cube.Object);Visual->SetMaterial(0,Material.Object);Visual->SetRelativeScale3D(FVector(0.5f,0.8f,1.6f));Visual->SetCollisionProfileName(TEXT("BlockAll"));
	Health=CreateDefaultSubobject<UWAHealthComponent>(TEXT("HealthComponent"));Feedback=CreateDefaultSubobject<UWAHitFeedbackComponent>(TEXT("HitFeedbackComponent"));
	Label=CreateDefaultSubobject<UTextRenderComponent>(TEXT("HealthLabel"));Label->SetupAttachment(Visual);Label->SetAbsolute(false,true,true);Label->SetRelativeLocation(FVector(0,0,75));Label->SetWorldRotation(FRotator(0,180,0));Label->SetWorldSize(24);Label->SetHorizontalAlignment(EHTA_Center);Label->SetText(FText::FromString(TEXT("TARGET 100")));Label->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}
void AWATrainingTarget::BeginPlay(){Super::BeginPlay();InitialTransform=GetActorTransform();Health->OnHealthChanged.AddUniqueDynamic(this,&AWATrainingTarget::Changed);Health->OnDeath.AddUniqueDynamic(this,&AWATrainingTarget::Died);}
void AWATrainingTarget::Changed(UWAHealthComponent* Component,float Previous,float Current,float Delta)
{
	Label->SetText(FText::FromString(Component->IsDead()?TEXT("DEAD - R to reset"):FString::Printf(TEXT("TARGET %.0f"),Current)));
}
void AWATrainingTarget::Died(UWAHealthComponent* Component)
{
	++DeathCount;Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);SetActorRotation(InitialTransform.Rotator()+FRotator(0,0,80));UE_LOG(LogWastelandAdventure,Log,TEXT("TARGET_DEATH actor=%s count=%d"),*GetName(),DeathCount);
}
void AWATrainingTarget::ResetTarget(){SetActorTransform(InitialTransform);Health->ResetHealth();Feedback->ClearFeedback();Visual->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);Label->SetText(FText::FromString(TEXT("TARGET 100")));UE_LOG(LogWastelandAdventure,Log,TEXT("TARGET_RESET actor=%s hp=%.0f"),*GetName(),Health->GetCurrentHealth());}
void AWATrainingTarget::EndPlay(const EEndPlayReason::Type Reason){Health->OnHealthChanged.RemoveDynamic(this,&AWATrainingTarget::Changed);Health->OnDeath.RemoveDynamic(this,&AWATrainingTarget::Died);Super::EndPlay(Reason);}
