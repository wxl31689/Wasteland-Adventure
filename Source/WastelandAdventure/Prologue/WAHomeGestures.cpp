#include "Prologue/WAPrologue.h"

#include "Prologue/WAHomeReach.h"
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

    using HomeReach::Progress;
    using HomeReach::Pulse;
    using HomeReach::Travel;
    using HomeReach::EProp;
    using HomeReach::EPart;
}

void AWAProloguePlayer::PrepareHome()
{
    if (!ensure(HomeHand)) return;
    RightHand->SetSkeletalMesh(HomeHand);
    if (UStaticMeshComponent* Paper = Slip.IsValid() ? Slip->FindComponentByClass<UStaticMeshComponent>() : nullptr)
    {
        UStaticMesh* Printed = LoadObject<UStaticMesh>(nullptr,TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SM_I03_Receipt.SM_I03_Receipt"));
        if (ensure(Printed && Printed->GetMaterial(0)))
        {
            // This small moving mesh fills the camera when the receipt is read.
            Paper->bForceMipStreaming = true;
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
        Piece->SetAbsolute(true,true,true);
        Piece->SetVisibility(false);
        Piece->SetWorldTransform(Original->GetComponentTransform());
        Piece->RegisterComponent();
        return Piece;
    };
    HomeFrame = Part(TEXT("HomeFrame"),TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SM_FP11_Frame.SM_FP11_Frame"));
    HomeLeaf = Part(TEXT("HomeLeaf"),TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SM_FP11_Leaf.SM_FP11_Leaf"));
    HomeKnob = Part(TEXT("HomeKnob"),TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SM_FP11_Knob.SM_FP11_Knob"));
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
    UE_LOG(LogTemp,Display,TEXT("FP13 home hand=%s phone=%d door=%d"),*HomeHand->GetName(),PhoneView.IsValid(),DoorView.IsValid());
}

bool AWAProloguePlayer::CanAnswerAtHome() const
{
    return bHome && !bInspecting && PhoneView.IsValid() && !IsInteractionBusy() && At(Phone.Get(),152.);
}

void AWAProloguePlayer::MoveCup()
{
    using namespace HomeGestures;
    static const HomeReach::FGrip Pose{TEXT("Cage"), TEXT("CupTouch"), TEXT("Wrap"), TEXT("CupLoad"), TEXT("Cup"), TEXT("Peel")};
    const float T = ActionTime;
    const float Track = Pulse(T,.11f,.67f,1.65f,2.43f);
    const float LookLeft = Pulse(T,.99f,1.57f,1.7f,2.43f);
    FollowAction(FVector(1.14*Track,-1.13*LookLeft,-.42*Track),FRotator(-.58*Track,-1.41*LookLeft,.32*Track));
    constexpr float Touch = .66f;
    constexpr float Loaded = Touch+.191f;
    const float Advance = Progress(EProp::Cup,T,0,Touch);
    const float Seat = Progress(EProp::Cup,T,Touch,Loaded,EPart::Seat);
    const float Lift = Pulse(T,Loaded,1.108f,1.33f,1.596f);
    const float Sweep = Progress(EProp::Cup,T,.934f,1.503f,EPart::Work);
    const float Side = 1-Advance*Advance+Ease(T,1.804f,2.151f);
    const float Back = 1-Advance+Progress(EProp::Cup,T,1.922f,2.449f,EPart::Release);
    const float Fan = Ease(T,.132f,.423f)-Ease(T,1.994f,2.397f);
    const float Around = Ease(T,.423f,Touch)-Ease(T,1.859f,2.145f);
    const float Palm = 47*(1-Ease(T,.07f,.417f))+74*Ease(T,1.86f,2.228f);
    if (!bContact && T >= Loaded)
    {
        bContact=true;
        SetStep(EWAPrologueStep::Eighth);
    }
    // Level the rim before the bottom of the cup meets the table.
    const float Arc = FMath::Sin(PI*Sweep);
    const float Balance = Ease(T,Loaded,1.068f)-Ease(T,1.328f,1.54f);
    // Take weight before translating. Set the foot ring down flat before letting go.
    const float Break = Pulse(T,Loaded,.971f,1.02f,1.24f);
    const float Brake = Pulse(T,1.247f,1.426f,1.43f,1.596f);
    const FVector AtCup = CupRest + FVector(2.18*Arc+.38*Break,-17*Sweep-.28*Brake,3.87*Lift+.24*Break-.45*Arc);
    const FQuat Turn = FRotator(-2.1*Balance+.8*Brake,8*Balance-4*Arc,2.25*Balance*(1-2*Sweep)).Quaternion()
        *HomeReach::Turn(EProp::Cup,EPart::Work,T,1.07f,1.43f,.20f);
    Cup->SetActorLocationAndRotation(AtCup,Turn*CupFacing);
    const float Loop = Pulse(T,.115f,.381f,.394f,.63f);
    const float Unwind = Pulse(T,1.88f,2.106f,2.139f,2.395f);
    const FQuat Wrist = Turn*FRotator(-5.8+3*Back+5*Loop-4*Unwind,
        -22-18*Back+6*Side-8*Loop+11*Unwind,90-42*Back-7*Side+Palm).Quaternion()
        *HomeReach::Turn(EProp::Cup,EPart::Approach,T,0,Touch,.64f)
        *HomeReach::Turn(EProp::Cup,EPart::Release,T,1.891f,2.43f,.68f);
    const FVector Offset(3*Side-33*Back+2.1*Loop-3.3*Unwind,14*Side+42*Back+.96*Loop,
        4.6*Side+3.3*FMath::Sin(PI*Back)+2*Back+.54*(1-Seat));
    const FVector Origin = AtCup + Turn.RotateVector(FVector(0,0,5.65)) + Offset;
    RightHand->SetWorldLocationAndRotation(Origin-Wrist.RotateVector(FVector(8.25,0,-6.2)),Wrist);
    RightHand->SetMorphTarget(TEXT("Relax"),1-Fan);
    RightHand->SetMorphTarget(TEXT("Fan"),Fan-Around);
    HomeReach::Grasp(*RightHand,EProp::Cup,Pose,Around,T,Touch,Loaded,1.644f,1.859f);
    HomeReach::Arc(*RightHand,TEXT("Relax"),TEXT("Fan"),TEXT("Unfold1"),TEXT("Unfold2"),TEXT("Unfold3"));
    HomeReach::Arc(*RightHand,TEXT("Fan"),TEXT("Cage"),TEXT("Oppose1"),TEXT("Oppose2"),TEXT("Oppose3"));
    RightHand->SetVisibility(true);
    if (T>=2.45f) FinishAction();
}

void AWAProloguePlayer::ReadSlip()
{
    using namespace HomeGestures;
    if (!CloseUp.IsValid()) { FinishAction(); return; }
    const float T = ActionTime;
    const float Slide = Ease(T,.493f,.728f);
    const float Edge = Ease(T,.60f,.837f);
    const float Reach = 1-Progress(EProp::Slip,T,.01f,.49f);
    const float Press = Ease(T,.182f,.474f);
    const float Tuck = Ease(T,.62f,.845f);
    const float Pinch = Ease(T,.845f,.995f);
    const float Lift = Travel(T,1.012f,1.68f);
    const float FocusShift = Pulse(T,.12f,.65f,1.38f,1.92f);
    FollowAction(FVector(.9*FocusShift,.6*FocusShift,-.42*FocusShift),FRotator(-.35*FocusShift,.53*FocusShift,0));
    const float Flip = Ease(T,2.13f,3.04f)-Ease(T,3.91f,4.65f);
    const float Pocket = Progress(EProp::Slip,T,4.48f,5.23f,EPart::Release);
    const float Mid = 4*Flip*(1-Flip);
    const float Curl = HomeReach::Read(EProp::Slip,EPart::Work,T,2.33f,3.09f).Bend()
        - HomeReach::Read(EProp::Slip,EPart::Release,T,3.87f,4.48f).Bend();
    const FVector Pivot(8,0,0);
    const FQuat Pry = FRotator(-13*Edge,0,0).Quaternion();
    const FVector Start = SlipRest + SlipFacing.RotateVector(Pivot-Pry.RotateVector(Pivot)) + FVector(-4.1*Slide,1.1*Slide,0);
    const FTransform View = CloseUp->GetCameraComponent()->GetComponentTransform();
    // Let the palm support the sheet as the eye tracks the writing. The
    // thumb and index stay anchored to the same corner throughout the turn.
    const float Focus = Ease(T,1.51f,1.97f)-Ease(T,1.97f,2.55f);
    const float Support = Ease(T,2.88f,3.48f)-Ease(T,3.48f,4.18f);
    const float Lead = Ease(T,1.975f,2.91f)-Ease(T,3.775f,4.49f);
    const float Regrip = Pulse(T,1.8f,2.145f,2.18f,2.463f);
    const float FoldBack = Pulse(T,3.6f,3.891f,3.95f,4.31f);
    const FVector Read = View.TransformPosition(FVector(33.5+2.5*Flip+4*Mid-.85*Focus-.74*Support,
        -1.9-2.6*Lead+.36*Support,1.25-1.4*Flip-.86*Mid+.41*Focus-.48*Support-.48*Regrip+.33*FoldBack));
    const FQuat Facing = View.GetRotation()*FRotator(.96*Support+2.6*Regrip-2*FoldBack,3.3*FoldBack,-3+20*Lead+1.4*Focus-1.62*Support).Quaternion()
        *FRotator(0,-90,-83+166*Flip).Quaternion()
        *HomeReach::Turn(EProp::Slip,EPart::Work,T,1.35f,3.776f,.5f);
    const FVector Away = SlipRest + FVector(-38.1,11.1,5.6) + SlipFacing.RotateVector(Pivot-Pry.RotateVector(Pivot));
    const FQuat Fold = SlipFacing*FRotator(-37,18,-19).Quaternion();
    const FVector Raised = FMath::Lerp(Start,Read,Lift) + FVector(0,0,4.6*FMath::Sin(PI*Lift));
    const FVector AtSlip = FMath::Lerp(Raised,Away,Pocket) + FVector(0,0,3*FMath::Sin(PI*Pocket));
    const FQuat Page = FQuat::Slerp(FQuat::Slerp(SlipFacing*Pry,Facing,Lift),Fold,Pocket);
    Slip->SetActorLocationAndRotation(AtSlip,Page);
    const FQuat Wrist = Page*FRotator(-9-8*Reach,50+12*Reach,15*Reach).Quaternion()
        *HomeReach::Turn(EProp::Slip,EPart::Approach,T,.01f,.49f,.52f);
    const FVector Hover(-26*Reach,34*Reach,3.3*Reach+4.7*FMath::Sin(PI*Reach));
    const FVector Corner = AtSlip+Page.RotateVector(FVector(-5.1,-.75,.17));
    RightHand->SetWorldLocationAndRotation(Corner+Hover-Wrist.RotateVector(FVector(14.72,-3.32,-5.44)),Wrist);
    RightHand->SetMorphTarget(TEXT("Relax"),1-Press);
    RightHand->SetMorphTarget(TEXT("Slide"),Press-Tuck);
    RightHand->SetMorphTarget(TEXT("Tuck"),Tuck-Pinch);
    RightHand->SetMorphTarget(TEXT("Paper"),Pinch-Curl);
    RightHand->SetMorphTarget(TEXT("Cradle"),Curl);
    RightHand->SetMorphTarget(TEXT("PageSupport"),.48f*Pulse(T,.94f,1.29f,4.33f,4.79f)+.49f*Mid);
    RightHand->SetMorphTarget(TEXT("CuffFollow"),.83f*Mid+.73f*Pulse(T,.19f,.52f,.58f,.94f));
    HomeReach::Arc(*RightHand,TEXT("Relax"),TEXT("Slide"),TEXT("ReachNote1"),TEXT("ReachNote2"),TEXT("ReachNote3"));
    HomeReach::Arc(*RightHand,TEXT("Slide"),TEXT("Tuck"),TEXT("Below1"),TEXT("Below2"),TEXT("Below3"));
    RightHand->SetVisibility(true);
    if (T>=5.23f)
    {
        bContact=true;
        bHasSlip=true;
        Slip->SetActorHiddenInGame(true);
        if (UStaticMeshComponent* Paper = Slip->FindComponentByClass<UStaticMeshComponent>())
        {
            Paper->bForceMipStreaming = false;
            Paper->MarkRenderStateDirty();
        }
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
    static const HomeReach::FGrip Pose{TEXT("KnobReady"), TEXT("KnobTouch"), TEXT("Seat"), TEXT("KnobLoad"), TEXT("Knob"), TEXT("Free")};
    const float Ready = Ease(T,.118f,.55f)-Ease(T,1.85f,2.302f);
    const float Weight = 1-Progress(EProp::Door,T,.59f,.82f,EPart::Seat);
    // Ease off the latch once clear. Let the spring return after release.
    const float Spring = Ease(T,1.883f,2.206f);
    const float Twist = Progress(EProp::Door,T,.82f,1.145f,EPart::Work)-Spring-.087f*(Ease(T,1.145f,1.427f)-Spring);
    // The latch first gives under the fingers. The door then coasts on its hinge.
    const float Pull = .71f*Travel(T,1.165f,1.98f)+.29f*Travel(T,1.38f,2.236f);
    const float Lean = Pulse(T,.023f,.66f,1.17f,1.996f);
    const float Shift = Pulse(T,1.116f,1.79f,1.944f,2.51f);
    FollowAction(FVector(1.84*Lean-1.51*Shift,1.02*Shift,-.77*Lean),FRotator(-1.2*Lean,1.74*Shift,.73*Lean-.61*Shift));
    const FTransform Base=Door->GetActorTransform();
    const FQuat Swing = FRotator(0,14*Pull,0).Quaternion();
    const FQuat LeafRotation = Base.GetRotation()*Swing;
    const FVector LeafOrigin = Base.TransformPosition(Hinge-Swing.RotateVector(Hinge));
    const FQuat Spin = LeafRotation*FRotator(-26*Twist,0,0).Quaternion();
    const FVector Centre = LeafOrigin + LeafRotation.RotateVector(Knob);
    HomeLeaf->SetWorldLocationAndRotation(LeafOrigin,LeafRotation);
    HomeKnob->SetWorldLocationAndRotation(Centre-Spin.RotateVector(Knob),Spin);
    const float Arrive = 1-Progress(EProp::Door,T,0,.59f);
    // Line up across the jamb before moving the fingertips toward the door.
    const float Across = 1-Progress(EProp::Door,T,0,.463f);
    const float Return = Progress(EProp::Door,T,1.85f,2.51f,EPart::Release);
    const float Outward = Ease(T,1.92f,2.51f);
    const float Clear = 1-Ease(T,.15f,.59f)+Ease(T,1.85f,2.126f);
    const float Supinate = 1-Ease(T,.052f,.438f)+Ease(T,1.91f,2.235f);
    const FQuat FreeWrist = FQuat::Slerp(Spin,Base.GetRotation(),Ease(T,1.87f,2.16f));
    const FQuat Wrist = FreeWrist*FRotator(-8+9*Clear,90-19*Supinate,-2+116*Supinate).Quaternion()
        *HomeReach::Turn(EProp::Door,EPart::Approach,T,0,.55f,.60f)
        *HomeReach::Turn(EProp::Door,EPart::Release,T,1.98f,2.51f,.80f);
    const float FreeArc = Pulse(T,1.916f,2.18f,2.22f,2.502f);
    const FVector Delta = LeafRotation.RotateVector(FVector(-19*Across-27*Outward+3.2*FreeArc,-29*Arrive-16*Return-3.1*FreeArc,
        9*Clear-27*Arrive-31*Return+.62*Weight));
    RightHand->SetWorldLocationAndRotation(Centre+Delta-Wrist.RotateVector(FVector(12.15,.55,-8.5)),Wrist);
    RightHand->SetMorphTarget(TEXT("Relax"),1-Ready);
    HomeReach::Grasp(*RightHand,EProp::Door,Pose,Ready,T,.59f,.82f,1.582f,1.85f);
    HomeReach::Arc(*RightHand,TEXT("Relax"),TEXT("KnobReady"),TEXT("PreKnob1"),TEXT("PreKnob2"),TEXT("PreKnob3"));
    RightHand->SetVisibility(true);
    if (T>=2.51f)
    {
        FinishAction();
        LeaveRoom();
    }
}
