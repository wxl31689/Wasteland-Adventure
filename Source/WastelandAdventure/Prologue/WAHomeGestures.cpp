#include "Prologue/WAPrologue.h"

#include "Interaction/WAInteractionHand.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"

namespace HomeGestures
{
    const FVector Knob(-47.45,-7,104);
    const FVector Hinge(51.1,-1.94,0);

    float Ease(float T, float A, float B)
    {
        return FMath::SmoothStep(A,B,T);
    }

    // Adjust the thumb independently from the closing fingers. Opening
    // follows a different set of intermediate joint angles.
    void Grasp(UWAInteractionHand& Hand, float Grip, bool bOpening, float Prepared,
               FName Ready, FName Catch, FName Release, FName Closed)
    {
        const float First = Ease(Grip,0,.69f);
        const float Last = Ease(Grip,.31f,1);
        Hand.SetMorphTarget(Ready,Prepared-First);
        Hand.SetMorphTarget(Catch,bOpening ? 0 : First-Last);
        Hand.SetMorphTarget(Release,bOpening ? First-Last : 0);
        Hand.SetMorphTarget(Closed,Last);
    }
}

void AWAProloguePlayer::PrepareHome()
{
    HomeHand = LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/BenRenZaiChang/CedarHollow/Prologue/Hands11/SK_FP11_Home.SK_FP11_Home"));
    PaperHand = LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/BenRenZaiChang/CedarHollow/Interaction/I03/SK_I03_PaperHand.SK_I03_PaperHand"));
    if (!ensure(HomeHand && PaperHand)) return;
    RightHand->SetSkeletalMesh(HomeHand);
    if (UStaticMeshComponent* Paper = Slip.IsValid() ? Slip->FindComponentByClass<UStaticMeshComponent>() : nullptr)
    {
        UStaticMesh* Printed = LoadObject<UStaticMesh>(nullptr,TEXT("/Game/BenRenZaiChang/CedarHollow/Interaction/I03/SM_I03_Receipt.SM_I03_Receipt"));
        if (ensure(Printed && Printed->GetMaterial(0)))
        {
            Paper->SetStaticMesh(Printed);
            Paper->SetMaterial(0,Printed->GetMaterial(0));
        }
    }
    // Only the police phone is tagged. The residential sideboard already
    // has a receiver in the map. Resolve it without editor-only labels.
    for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
    {
        UStaticMesh* SceneMesh = It->GetStaticMeshComponent()->GetStaticMesh();
        if (SceneMesh && SceneMesh->GetFName() == TEXT("SM_CH_PR01_DeskPhone"))
        {
            Phone = *It;
            PreparePhone();
            break;
        }
    }
    if (!ensure(Door.IsValid())) return;
    UStaticMeshComponent* Original = Door->FindComponentByClass<UStaticMeshComponent>();
    if (!ensure(Original)) return;
    auto Part = [this, Original](FName Name, const TCHAR* Path) -> UStaticMeshComponent*
    {
        UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr,Path);
        if (!ensure(Shape)) return nullptr;
        UStaticMeshComponent* Piece = NewObject<UStaticMeshComponent>(this,Name);
        Piece->SetMobility(EComponentMobility::Movable);
        Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Piece->SetGenerateOverlapEvents(false);
        Piece->SetCanEverAffectNavigation(false);
        Piece->SetStaticMesh(Shape);
        Piece->SetMaterial(0,Original->GetMaterial(0));
        Piece->SetAbsolute(true,true,true);
        Piece->SetVisibility(false);
        Piece->SetWorldTransform(Original->GetComponentTransform());
        Piece->RegisterComponent();
        return Piece;
    };
    HomeFrame = Part(TEXT("HomeFrame"),TEXT("/Game/BenRenZaiChang/CedarHollow/Prologue/Hands11/SM_FP11_Frame.SM_FP11_Frame"));
    HomeLeaf = Part(TEXT("HomeLeaf"),TEXT("/Game/BenRenZaiChang/CedarHollow/Prologue/Hands11/SM_FP11_Leaf.SM_FP11_Leaf"));
    HomeKnob = Part(TEXT("HomeKnob"),TEXT("/Game/BenRenZaiChang/CedarHollow/Prologue/Hands11/SM_FP11_Knob.SM_FP11_Knob"));
    if (!HomeFrame || !HomeLeaf || !HomeKnob) return;
    const FTransform Base = Door->GetActorTransform();
    const FVector Eye = Base.TransformPosition(HomeGestures::Knob + FVector(26,-64,40));
    const FVector Aim = Base.TransformPosition(HomeGestures::Knob + FVector(-1,-10,3));
    DoorView = GetWorld()->SpawnActor<ACameraActor>(Eye,(Aim-Eye).Rotation());
    if (DoorView.IsValid())
    {
        DoorView->GetCameraComponent()->SetConstraintAspectRatio(false);
        DoorView->GetCameraComponent()->SetFieldOfView(67.f);
    }
    UE_LOG(LogTemp,Display,TEXT("FP11 home hand=%s phone=%d door=%d"),*HomeHand->GetName(),PhoneView.IsValid(),DoorView.IsValid());
}

bool AWAProloguePlayer::CanAnswerAtHome() const
{
    return bHome && !bInspecting && PhoneView.IsValid() && !IsInteractionBusy() && At(Phone.Get(),152.);
}

void AWAProloguePlayer::MoveCup()
{
    using namespace HomeGestures;
    // Give the thumb time to oppose the fingers before the weight comes up.
    const float T = ActionTime*.77f;
    const float Lift = Ease(T,.46f,.69f)-Ease(T,.95f,1.14f);
    const float Sweep = Ease(T,.55f,1.07f);
    const float Side = 1-Ease(T,.16f,.39f)+Ease(T,1.21f,1.50f);
    const float Back = 1-Ease(T,0,.305f)+Ease(T,1.32f,1.69f);
    const float Fan = Ease(T,.04f,.22f)-Ease(T,1.37f,1.64f);
    const float Around = Ease(T,.19f,.35f)-Ease(T,1.265f,1.48f);
    const float Grip = Ease(T,.345f,.46f)-Ease(T,1.15f,1.30f);
    const float Palm = 45*(1-Ease(T,.03f,.226f)) + 76*Ease(T,1.30f,1.54f);
    if (!bContact && T >= .46f)
    {
        bContact=true;
        SetStep(EWAPrologueStep::Eighth);
    }
    const FVector AtCup = CupRest + FVector(1.4*FMath::Sin(PI*Sweep),-17*Sweep,3.45*Lift);
    const FQuat Turn = FRotator(-1.8*Lift,6*Lift-4*FMath::Sin(PI*Sweep),1.4*Lift*(1-2*Sweep)).Quaternion();
    Cup->SetActorLocationAndRotation(AtCup,Turn*CupFacing);
    const FQuat Wrist = Turn*FRotator(-5.8+3*Back,-22-18*Back+6*Side,90-42*Back-7*Side+Palm).Quaternion();
    const FVector Offset(3*Side-37*Back,14*Side+48*Back,4.6*Side+4.8*FMath::Sin(PI*Back)+2*Back);
    const FVector Origin = AtCup + Turn.RotateVector(FVector(0,0,5.65)) + Offset;
    RightHand->SetWorldLocationAndRotation(Origin-Wrist.RotateVector(FVector(8.25,0,-6.2)),Wrist);
    RightHand->SetMorphTarget(TEXT("Relax"),1-Fan);
    RightHand->SetMorphTarget(TEXT("Fan"),Fan-Around);
    Grasp(*RightHand,Grip,T>1.f,Around,TEXT("Cage"),TEXT("Wrap"),TEXT("Peel"),TEXT("Cup"));
    RightHand->SetVisibility(true);
    if (T>=1.69f) FinishAction();
}

void AWAProloguePlayer::ReadSlip()
{
    using namespace HomeGestures;
    if (!CloseUp.IsValid()) { FinishAction(); return; }
    const float T = ActionTime;
    const float Slide = Ease(T,.36f,.59f);
    const float Edge = Ease(T,.47f,.685f);
    const float Reach = 1-Ease(T,.025f,.355f);
    const float Press = Ease(T,.09f,.353f);
    const float Tuck = Ease(T,.49f,.715f);
    const float Pinch = Ease(T,.71f,.856f);
    const float Lift = Ease(T,.86f,1.58f);
    const float Flip = Ease(T,2.13f,3.04f)-Ease(T,3.91f,4.65f);
    const float Pocket = Ease(T,4.48f,5.23f);
    const float Mid = 4*Flip*(1-Flip);
    const float Curl = Ease(T,2.33f,2.97f)-Ease(T,3.97f,4.48f);
    const FVector Pivot(8,0,0);
    const FQuat Pry = FRotator(-13*Edge,0,0).Quaternion();
    const FVector Start = SlipRest + SlipFacing.RotateVector(Pivot-Pry.RotateVector(Pivot)) + FVector(-4.1*Slide,1.1*Slide,0);
    const FTransform View = CloseUp->GetCameraComponent()->GetComponentTransform();
    const FVector Read = View.TransformPosition(FVector(33.5+2.5*Flip+4*Mid,-1.9-2.6*Flip,1.25-1.4*Flip-.86*Mid));
    const FQuat Facing = View.GetRotation()*FRotator(0,0,-3+20*Flip).Quaternion()*FRotator(0,-90,-83+166*Flip).Quaternion();
    const FVector Away = SlipRest + FVector(-38.1,11.1,5.6) + SlipFacing.RotateVector(Pivot-Pry.RotateVector(Pivot));
    const FQuat Fold = SlipFacing*FRotator(-37,18,-19).Quaternion();
    const FVector Raised = FMath::Lerp(Start,Read,Lift) + FVector(0,0,4.6*FMath::Sin(PI*Lift));
    const FVector AtSlip = FMath::Lerp(Raised,Away,Pocket) + FVector(0,0,3*FMath::Sin(PI*Pocket));
    const FQuat Page = FQuat::Slerp(FQuat::Slerp(SlipFacing*Pry,Facing,Lift),Fold,Pocket);
    Slip->SetActorLocationAndRotation(AtSlip,Page);
    const FQuat Wrist = Page*FRotator(-9-8*Reach,50+12*Reach,15*Reach).Quaternion();
    const FVector Hover(-26*Reach,34*Reach,3.3*Reach+4.7*FMath::Sin(PI*Reach));
    const FVector Corner = AtSlip+Page.RotateVector(FVector(-5.1,-.75,.17));
    RightHand->SetWorldLocationAndRotation(Corner+Hover-Wrist.RotateVector(FVector(14.72,-3.32,-5.44)),Wrist);
    RightHand->SetMorphTarget(TEXT("Relax"),1-Press);
    RightHand->SetMorphTarget(TEXT("Slide"),Press-Tuck);
    RightHand->SetMorphTarget(TEXT("Tuck"),Tuck-Pinch);
    RightHand->SetMorphTarget(TEXT("Paper"),Pinch-Curl);
    RightHand->SetMorphTarget(TEXT("Cradle"),Curl);
    RightHand->SetVisibility(true);
    if (T>=5.23f)
    {
        bContact=true;
        bHasSlip=true;
        Slip->SetActorHiddenInGame(true);
        SetStep(EWAPrologueStep::Packed);
        FinishAction();
    }
}

void AWAProloguePlayer::OpenHomeDoor()
{
    using namespace HomeGestures;
    if (!Door.IsValid()) { FinishAction(); return; }
    if (ActionTime<.44f) return;
    const float T=ActionTime-.44f;
    if (!bContact)
    {
        // Keep the original blocking shape and the gameplay exit in place.
        Door->SetActorHiddenInGame(true);
        HomeFrame->SetVisibility(true);
        HomeLeaf->SetVisibility(true);
        HomeKnob->SetVisibility(true);
        bContact=true;
    }
    const float Ready = Ease(T,.09f,.51f)-Ease(T,1.83f,2.26f);
    const float Grip = Ease(T,.52f,.85f)-Ease(T,1.58f,1.85f);
    const float Twist = Ease(T,.87f,1.20f)-Ease(T,1.87f,2.14f);
    const float Pull = Ease(T,1.21f,2.18f);
    const FTransform Base=Door->GetActorTransform();
    const FQuat Swing = FRotator(0,14*Pull,0).Quaternion();
    const FQuat LeafRotation = Base.GetRotation()*Swing;
    const FVector LeafOrigin = Base.TransformPosition(Hinge-Swing.RotateVector(Hinge));
    const FQuat Spin = LeafRotation*FRotator(-26*Twist,0,0).Quaternion();
    const FVector Centre = LeafOrigin + LeafRotation.RotateVector(Knob);
    HomeLeaf->SetWorldLocationAndRotation(LeafOrigin,LeafRotation);
    HomeKnob->SetWorldLocationAndRotation(Centre-Spin.RotateVector(Knob),Spin);
    const float Arrive = 1-Ease(T,0,.52f);
    // Line up across the jamb before moving the fingertips toward the door.
    const float Across = 1-Ease(T,0,.42f);
    const float Return = Ease(T,1.85f,2.38f);
    const float Outward = Ease(T,1.92f,2.38f);
    const float Clear = 1-Ease(T,.18f,.57f)+Ease(T,1.83f,2.08f);
    const float Supinate = 1-Ease(T,.09f,.47f)+Ease(T,1.88f,2.16f);
    const FQuat FreeWrist = FQuat::Slerp(Spin,Base.GetRotation(),Ease(T,1.87f,2.16f));
    const FQuat Wrist = FreeWrist*FRotator(-8+9*Clear,90-19*Supinate,-2+116*Supinate).Quaternion();
    const FVector Delta = LeafRotation.RotateVector(FVector(-19*Across-27*Outward,-29*Arrive-16*Return,
        9*Clear-27*Arrive-31*Return));
    RightHand->SetWorldLocationAndRotation(Centre+Delta-Wrist.RotateVector(FVector(12.15,.55,-8.5)),Wrist);
    RightHand->SetMorphTarget(TEXT("Relax"),1-Ready);
    Grasp(*RightHand,Grip,T>1.4f,Ready,TEXT("KnobReady"),TEXT("Seat"),TEXT("Free"),TEXT("Knob"));
    RightHand->SetVisibility(true);
    if (T>=2.38f)
    {
        FinishAction();
        LeaveRoom();
    }
}
