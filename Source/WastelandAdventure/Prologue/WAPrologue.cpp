#include "Prologue/WAPrologue.h"
#include "Prologue/WAHomeReach.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "EngineUtils.h"
#include "UObject/ConstructorHelpers.h"

#include "Camera/CameraActor.h"
#include "Camera/PlayerCameraManager.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace Prologue
{
    const FName ShadowTag(TEXT("WA.Prologue.Interiors"));
    const TCHAR* Station = TEXT("/Game/Maps/Prologue/Rooms02/L_PR02_CedarHollowPD");
    const TCHAR* Arrival = TEXT("/Game/Maps/Asylum/L_Asylum_Arrival_01");

    float Envelope(float Time, float Start, float Closed, float Release, float End)
    {
        return FMath::SmoothStep(Start, Closed, Time) - FMath::SmoothStep(Release, End, Time);
    }
}

AWAPrologueMode::AWAPrologueMode()
{
    DefaultPawnClass = AWAProloguePlayer::StaticClass();
}

void AWAPrologueMode::BeginPlay()
{
    Super::BeginPlay();
    // Keep contact cues on low presets. Never downgrade higher presets or save scalability.
    auto Minimum = [this](const TCHAR* Name, int32 Floor)
    {
        IConsoleVariable* Setting = IConsoleManager::Get().FindConsoleVariable(Name);
        if (!Setting || Setting->GetInt() >= Floor || Setting->GetInt() < 0) return;
        Setting->Set(Floor, ECVF_SetByCode, Prologue::ShadowTag);
        RaisedSettings.Add(FName(Name));
    };
    Minimum(TEXT("r.ShadowQuality"), 5);
    Minimum(TEXT("r.Shadow.MaxResolution"), 2048);
    Minimum(TEXT("r.ContactShadows"), 1);
    Minimum(TEXT("r.AmbientOcclusionMaxQuality"), 65);
    Minimum(TEXT("r.AmbientOcclusionLevels"), 1);
}

void AWAPrologueMode::EndPlay(const EEndPlayReason::Type Reason)
{
    for (const FName Name : RaisedSettings)
    {
        if (IConsoleVariable* Setting = IConsoleManager::Get().FindConsoleVariable(*Name.ToString()))
            Setting->Unset(ECVF_SetByCode, Prologue::ShadowTag);
    }
    Super::EndPlay(Reason);
}

AWAProloguePlayer::AWAProloguePlayer()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(33.f, 89.f);
    UCameraComponent* Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
    Eye->SetupAttachment(GetCapsuleComponent());
    Eye->SetRelativeLocation(FVector(0, 0, 70));
    Eye->bUsePawnControlRotation = true;
    Eye->SetFieldOfView(79.f);
    RightHand = CreateDefaultSubobject<UWAInteractionHand>(TEXT("RightHand"));
    RightHand->SetupAttachment(GetCapsuleComponent());
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> PrologueHand(
        TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SK_FP09_Mercer.SK_FP09_Mercer"));
    RightHand->SetSkeletalMesh(PrologueHand.Object);
    Receiver = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Receiver"));
    Cradle = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Cradle"));
    PenInHand = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PenInHand"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Handset(
        TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SM_FP08_Receiver.SM_FP08_Receiver"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Base(
        TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SM_FP08_Cradle.SM_FP08_Cradle"));
    Receiver->SetStaticMesh(Handset.Object);
    Cradle->SetStaticMesh(Base.Object);
    PhoneCord = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("PhoneCord"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Strand(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    PhoneCord->SetStaticMesh(Strand.Object);
    PhoneCord->SetupAttachment(GetCapsuleComponent());
    PhoneCord->SetAbsolute(true, true, true);
    PhoneCord->SetGenerateOverlapEvents(false);
    PhoneCord->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    PhoneCord->SetCanEverAffectNavigation(false);
    PhoneCord->SetVisibility(false);
    for (UStaticMeshComponent* Part : { Receiver.Get(), Cradle.Get(), PenInHand.Get() })
    {
        Part->SetupAttachment(GetCapsuleComponent());
        Part->SetAbsolute(true, true, true);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetVisibility(false);
    }
    bUseControllerRotationYaw = true;
    GetCharacterMovement()->MaxWalkSpeed = 212.f;
    GetCharacterMovement()->BrakingDecelerationWalking = 1850.f;
    GetCharacterMovement()->MaxStepHeight = 21.f;
}

void AWAProloguePlayer::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    Input->BindKey(EKeys::E, IE_Pressed, this, &AWAProloguePlayer::Use);
    Input->BindKey(EKeys::E, IE_Released, this, &AWAProloguePlayer::ReleaseUse);
    Input->BindKey(EKeys::Q, IE_Pressed, this, &AWAProloguePlayer::Back);
}

void AWAProloguePlayer::BeginPlay()
{
    Super::BeginPlay();
    auto Find = [this](const TCHAR* Name) -> AActor*
    {
        TArray<AActor*> Items;
        UGameplayStatics::GetAllActorsWithTag(this, FName(Name), Items);
        if (!ensureMsgf(Items.Num() == 1, TEXT("Expected one prologue actor: %s"), Name)) return nullptr;
        return Items[0];
    };
    bHome = UGameplayStatics::GetCurrentLevelName(this, true) == TEXT("L_PR02_MercerHome");
    // Both copies of the same handset use the fitted grip. Keep the pen rig for the ledger.
    DeskHand = RightHand->GetSkeletalMeshAsset();
    HomeHand = LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/BenRenZaiChang/CedarHollow/Art16/SK_FP13_Home.SK_FP13_Home"));
    Door = Find(TEXT("PR03_Door"));
    CloseUp = Cast<ACameraActor>(Find(TEXT("PR03_CloseUp")));
    if (bHome)
    {
        Table = Find(TEXT("PR03_Table"));
        Cup = Find(TEXT("PR03_Cup"));
        Slip = Find(TEXT("PR03_Slip"));
        if (Cup.IsValid())
        {
            CupRest = Cup->GetActorLocation();
            CupFacing = Cup->GetActorQuat();
        }
        if (Slip.IsValid())
        {
            SlipRest = Slip->GetActorLocation();
            SlipFacing = Slip->GetActorQuat();
        }
        PrepareHome();
    }
    else
    {
        Ledger = Find(TEXT("PR03_Ledger"));
        Phone = Find(TEXT("PR03_Phone"));
        PrepareDesk();
        const auto* Mode = GetWorld()->GetAuthGameMode<AWAPrologueMode>();
        bHasSlip = Mode && UGameplayStatics::HasOption(Mode->OptionsString, TEXT("CarrySlip"));
    }
    SetStep(bHome ? EWAPrologueStep::Breakfast : EWAPrologueStep::Call);
    CreateUI();
}

void AWAProloguePlayer::SetStep(EWAPrologueStep Next)
{
    Step = Next;
    StepTime = 0.f;
    UE_LOG(LogTemp, Display, TEXT("PR03 step=%d carried=%d"), int32(Step), int32(bHasSlip));
}

bool AWAProloguePlayer::ReadyToLeave() const
{
    return Step == EWAPrologueStep::Packed || Step == EWAPrologueStep::Signed;
}

const AActor* AWAProloguePlayer::TargetActor() const
{
    if (ReadyToLeave()) return Door.Get();
    if (bHome) return Table.Get();
    return Step == EWAPrologueStep::Call ? Phone.Get() : Ledger.Get();
}

bool AWAProloguePlayer::At(const AActor* Target, double Range) const
{
    if (!Target || !Controller) return false;
    const FVector Delta = Target->GetActorLocation() - GetActorLocation();
    if (FMath::Abs(Delta.Z) > 130. || Delta.SizeSquared2D() > Range * Range) return false;
    const FVector Forward = Controller->GetControlRotation().Vector().GetSafeNormal2D();
    return FVector::DotProduct(Forward, Delta.GetSafeNormal2D()) >= .62;
}

void AWAProloguePlayer::SetInspect(bool bNew)
{
    auto* PC = Cast<APlayerController>(Controller);
    if (!PC || !CloseUp.IsValid()) return;
    bInspecting = bNew;
    InspectTime = 0.f;
    LockTime = .42f;
    GetCharacterMovement()->StopMovementImmediately();
    AActor* View = bNew ? static_cast<AActor*>(CloseUp.Get()) : this;
    PC->SetViewTargetWithBlend(View, .4f, VTBlend_Cubic);
}

void AWAProloguePlayer::Back()
{
    if (bInspecting && LockTime <= 0.f && !bTravelling && Action == EAction::None) SetInspect(false);
}

void AWAProloguePlayer::Sign()
{
    if (!Ledger.IsValid() || Ink) return;
    const FVector Top = SignaturePoint();
    // The ink is created only in the play world.
    Ink = NewObject<UTextRenderComponent>(this);
    Ink->SetMobility(EComponentMobility::Movable);
    Ink->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Ink->SetCastShadow(false);
    Ink->SetHorizontalAlignment(EHTA_Center);
    Ink->SetVerticalAlignment(EVRTA_TextCenter);
    Ink->SetWorldSize(1.32f);
    Ink->SetTextRenderColor(FColor(23, 38, 56));
    Ink->SetText(FText::FromString(TEXT("D. Mercer")));
    Ink->SetWorldLocationAndRotation(Top, FRotationMatrix::MakeFromXZ(FVector::UpVector, FRotator(0, 4, 0).Vector()).Rotator());
    Ink->RegisterComponent();
    SetStep(EWAPrologueStep::Signed);
    LockTime = .5f;
}

bool AWAProloguePlayer::IsInteractionBusy() const
{
    return bTravelling || LockTime > 0.f || Action != EAction::None;
}

void AWAProloguePlayer::Use()
{
    if (bHeld) return;
    bHeld = true;
    if (IsInteractionBusy()) return;
    if (CanAnswerAtHome())
    {
        BeginAction(EAction::Answer);
        return;
    }
    if (!bInspecting && !At(TargetActor(), ReadyToLeave() ? 158. : 190.)) return;
    UseFocusedTarget();
}

void AWAProloguePlayer::UseFocusedTarget()
{
    if (bInspecting)
    {
        if (Step == EWAPrologueStep::Breakfast) BeginAction(EAction::Cup);
        else if (Step == EWAPrologueStep::Eighth) BeginAction(EAction::Slip);
        else if (Step == EWAPrologueStep::Report) BeginAction(EAction::Write);
        else Back();
        return;
    }
    if (ReadyToLeave())
    {
        if (bHome && DoorView.IsValid() && Door.IsValid()) BeginAction(EAction::Unlock);
        else LeaveRoom();
    }
    else if (Step == EWAPrologueStep::Call)
    {
        BeginAction(EAction::Answer);
    }
    else
    {
        SetInspect(true);
        if (bHome && !bPresented && Slip.IsValid())
        {
            bPresented = true;
            LockTime = 1.f;
            Slip->SetActorLocation(SlipRest + FVector(17, -15, .12));
        }
    }
}

void AWAProloguePlayer::LeaveRoom()
{
    bTravelling = true;
    LockTime = .55f;
    GetCharacterMovement()->StopMovementImmediately();
    if (auto* PC = Cast<APlayerController>(Controller))
        if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(0, 1, .48f, FLinearColor::Black, false, true);
}

void AWAProloguePlayer::AnimateProps()
{
    if (!bHome || !Slip.IsValid() || !Cup.IsValid()) return;
    if (bPresented && Step == EWAPrologueStep::Breakfast && InspectTime < 1.3f && !Slip->GetActorLocation().Equals(SlipRest, .001))
    {
        const double T = FMath::SmoothStep(.22, .86, double(InspectTime));
        Slip->SetActorLocation(SlipRest + FVector(17, -15, .12) * (1. - T));
    }
}

void AWAProloguePlayer::PrepareDesk()
{
    // Find the original pen by its mesh near this ledger, not an editor-only actor label.
    for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
    {
        UStaticMeshComponent* Part = It->GetStaticMeshComponent();
        if (Part->GetStaticMesh() && Part->GetStaticMesh()->GetFName() == TEXT("SM_CH_PR01_FountainPen") &&
            Ledger.IsValid() && FVector::DistSquared(It->GetActorLocation(), Ledger->GetActorLocation()) < 50.*50.)
        {
            DeskPen = Part;
            PenInHand->SetStaticMesh(Part->GetStaticMesh());
            PenInHand->SetMaterial(0, Part->GetMaterial(0));
            break;
        }
    }
    PreparePhone();
}

void AWAProloguePlayer::PreparePhone()
{
    if (!Phone.IsValid() || !ensure(HomeHand)) return;
    UStaticMeshComponent* Original = Phone->FindComponentByClass<UStaticMeshComponent>();
    if (!Original) return;
    for (UStaticMeshComponent* Part : { Receiver.Get(), Cradle.Get() })
    {
        Part->SetWorldTransform(Phone->GetActorTransform());
    }
    if (UMaterialInstanceDynamic* Rubber = PhoneCord->CreateDynamicMaterialInstance(0))
        Rubber->SetVectorParameterValue(TEXT("Color"), FLinearColor(.009f, .007f, .006f));
    const FTransform Frame = Phone->GetActorTransform();
    const FVector Eye = Frame.TransformPosition(bHome ? FVector(26,-50,52) : FVector(25,-46,49));
    const FVector Target = Frame.TransformPosition(FVector(0,1,bHome ? 19.75 : 18.23));
    PhoneView = GetWorld()->SpawnActor<ACameraActor>(Eye, (Target-Eye).Rotation());
    if (PhoneView.IsValid())
    {
        PhoneView->GetCameraComponent()->SetConstraintAspectRatio(false);
        PhoneView->GetCameraComponent()->SetFieldOfView(61.f);
        // Keep the same seat while idle and in motion. Preserve the tagged actor
        // and its collision for focus checks while rendering the two pieces.
        if (bHome) Phone->SetActorHiddenInGame(true);
        else Original->SetHiddenInGame(true);
        Cradle->SetVisibility(true);
        Receiver->SetVisibility(true);
        AnimatePhone();
    }
}

FVector AWAProloguePlayer::SignaturePoint() const
{
    // The fifth row on the right page, in the ledger's local frame.
    return Ledger->GetActorTransform().TransformPosition(FVector(-14.55, 1.45, 2.22));
}

void AWAProloguePlayer::FollowAction(const FVector& Offset, const FRotator& Look)
{
    if (ActionView.IsValid())
    {
        ActionView->SetActorLocationAndRotation(RestView.TransformPositionNoScale(Offset),
            RestView.GetRotation()*Look.Quaternion());
    }
}

void AWAProloguePlayer::BeginAction(EAction Next)
{
    if (bHome)
    {
        RightHand->SetSkeletalMesh(HomeHand.Get());
        if (Next == EAction::Unlock)
        {
            GetCharacterMovement()->StopMovementImmediately();
            CastChecked<APlayerController>(Controller)->SetViewTargetWithBlend(DoorView.Get(), .43f, VTBlend_Cubic);
        }
    }
    if (Next == EAction::Answer)
    {
        if (!Phone.IsValid() || !PhoneView.IsValid()) return;
        CastChecked<APlayerController>(Controller)->SetViewTargetWithBlend(PhoneView.Get(), .34f, VTBlend_Cubic);
        GetCharacterMovement()->StopMovementImmediately();
        if (!bHome) RightHand->SetSkeletalMesh(HomeHand.Get());
    }
    if (Next == EAction::Write && DeskPen.IsValid())
    {
        DeskPen->SetHiddenInGame(true);
        PenInHand->SetVisibility(true);
    }
    // Evaluate the grip even when the approaching hand is just outside the camera frustum.
    RightHand->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    ActionView = Next == EAction::Answer ? PhoneView : (Next == EAction::Unlock ? DoorView : CloseUp);
    if (ActionView.IsValid()) RestView=ActionView->GetActorTransform();
    Action = Next;
    ActionTime = 0.f;
    bContact = false;
    TickAction(0.f);
}

void AWAProloguePlayer::FinishAction()
{
    if (ActionView.IsValid()) ActionView->SetActorTransform(RestView);
    ActionView.Reset();
    if (Action == EAction::Answer)
    {
        if (bHome) bHomeAnswered |= bContact;
        if (auto* PC = Cast<APlayerController>(Controller))
            PC->SetViewTargetWithBlend(this, .29f, VTBlend_Cubic);
        LockTime = .3f;
    }
    if (Action == EAction::Write)
    {
        PenInHand->SetVisibility(false);
        if (DeskPen.IsValid()) DeskPen->SetHiddenInGame(false);
    }
    RightHand->Stow();
    if (Action == EAction::Answer && !bHome) RightHand->SetSkeletalMesh(DeskHand.Get());
    Action = EAction::None;
    RightHand->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
}

void AWAProloguePlayer::AnimatePhone()
{
    if (!Phone.IsValid()) { FinishAction(); return; }
    // Wait for the residential phone close-up, and hold the receiver at
    // the ear before reversing the reach. Keep the station cue timings.
    const float T = bHome ? FMath::Clamp((ActionTime-.20f)*.86f
        - .58f*FMath::SmoothStep(1.52f, 2.72f, ActionTime), 0.f, 2.82f)
        : ActionTime + .063f*Prologue::Envelope(ActionTime,.08f,.692f,1.33f,2.37f);
    // Clear the two posts vertically before drawing the receiver towards the ear.
    const float Lift = Prologue::Envelope(T, .755f, 1.205f, 1.76f, 2.197f);
    const float Pull = Prologue::Envelope(T, .86f, 1.326f, 1.64f, 2.08f);
    const float Bank = Prologue::Envelope(T, .913f, 1.37f, 1.60f, 2.065f);
    const FTransform Base = Phone->GetActorTransform();
    const FVector Handle(0, 5.37, 13.15);
    // In the combined prop the earpieces intersect the plinth by 4.198 cm.
    // Keep the ear pose fixed while lifting from the measured support surface.
    constexpr float SeatHeight = 4.23f;
    const float Listen = bHome ? Prologue::Envelope(T,1.19f,1.484f,1.484f,1.76f) : 0.f;
    const float Out = HomeReach::Pulse(T,.82f,1.18f,1.2f,1.5f);
    const float In = HomeReach::Pulse(T,1.644f,1.91f,1.93f,2.107f);
    const float Attention = HomeReach::Pulse(T,.32f,.82f,1.47f,2.334f);
    FollowAction(FVector(1.22*Attention,.54*Out-.35*In,-.64*Attention),
        FRotator(-.46*Attention+1.7*Out,-1.24*Out+.72*In,.58*Attention));
    const FVector Contact = Base.TransformPosition(Handle + FVector(4.5*Pull-2.65*Listen+2.46*Out-1.71*In,-37*Pull+1.3*Listen,
        FMath::Lerp(SeatHeight,30.5f,Lift)-1.1*Listen+1.97*Out+.83*In));
    const float Settle = bHome ? Prologue::Envelope(T,1.13f,1.46f,1.49f,1.83f) : 0.f;
    FQuat Turn = Base.GetRotation() * FRotator(27*Bank + 2.3*Settle + 3*In, -11*Pull - 3*Settle - 5*Out,
        6.5*Bank + (bHome ? 13*Bank - 3*Settle : 0)).Quaternion();
    // Apply the wrist adjustment to the whole grip once clear of both posts.
    Turn = Turn*HomeReach::Turn(HomeReach::EProp::Phone,HomeReach::EPart::Work,T,1.04f,1.92f,.61f);
    Receiver->SetWorldLocationAndRotation(Contact - Turn.RotateVector(Handle), Turn);

    // Continue the baked coil from its cut end to the moving earpiece.
    const FVector Jack(11, 6, 10.2);
    const FVector Start = Base.TransformPosition(Jack);
    const FVector End = Receiver->GetComponentTransform().TransformPosition(Jack);
    PhoneCord->SetVisibility(true);
    {
        constexpr int32 Links = 64;
        const FVector Axis = (End-Start).GetSafeNormal();
        const FVector Normal = FVector::CrossProduct(Axis,Base.GetUnitAxis(EAxis::X)).GetSafeNormal();
        const FVector Binormal = FVector::CrossProduct(Axis,Normal);
        const double Radius = FMath::Min(.57,FVector::Distance(Start,End)*.031);
        const float Lag = HomeReach::Pulse(T,1.08f,1.46f,1.54f,2.01f);
        const FVector Bow = Base.TransformVectorNoScale(FVector(7.5, 0, -4.8)) * (.22f+.78f*Lift);
        FVector A = Start;
        for (int32 Index = 0; Index < Links; ++Index)
        {
            const double U = double(Index + 1) / Links;
            const double Phase = 16*PI*U;
            const FVector Coil = (Normal*FMath::Sin(Phase)+Binormal*FMath::Cos(Phase))*Radius*FMath::Min(1.,12.*FMath::Min(U,1.-U));
            const FVector Sag = Base.TransformVectorNoScale(FVector(-.94*In,2.52*Lag,-1.52*Lag));
            const FVector B = FMath::Lerp(Start, End, U) + (Bow+Sag) * (4*U*(1-U)) + Coil;
            const FTransform Link(FRotationMatrix::MakeFromZ(B-A).ToQuat(), (A+B)*.5,
                FVector(.0034, .0034, ((B-A).Size()+.08)/100.));
            if (PhoneCord->GetInstanceCount() <= Index) PhoneCord->AddInstance(Link, true);
            else PhoneCord->UpdateInstanceTransform(Index, Link, true, Index == Links-1, true);
            A = B;
        }
    }
    if (T >= .12f)
    {
        // Finish the lateral reach above the handle. The last 42 ms of
        // approach are vertical so the curling fingers miss the near rim.
        const float Back = 1-HomeReach::Progress(HomeReach::EProp::Phone,T,.12f,.535f)
            + HomeReach::Progress(HomeReach::EProp::Phone,T,2.46f,2.81f,HomeReach::EPart::Release);
        const float Rise = 1-Prologue::Envelope(T,.292f,.577f,2.384f,2.607f);
        const float Hook = Prologue::Envelope(T,.24f,.577f,2.445f,2.75f);
        const float Palm = 69*(1-FMath::SmoothStep(.183f,.452f,T))
            + 97*FMath::SmoothStep(2.43f,2.65f,T);
        const FQuat Wrist = Turn * FRotator(-6+7*Back,90-15*Back,24*Back+6*Rise+Palm).Quaternion()
            *HomeReach::Turn(HomeReach::EProp::Phone,HomeReach::EPart::Approach,T,.12f,.504f,.55f)
            *HomeReach::Turn(HomeReach::EProp::Phone,HomeReach::EPart::Release,T,2.46f,2.81f,.62f);
        const float Weight = 1-HomeReach::Progress(HomeReach::EProp::Phone,T,.577f,.747f,HomeReach::EPart::Seat);
        const FVector Arc(-32*Back,-26*Back,8.6*Rise+2.4*FMath::Sin(PI*Back)+.72*Weight);
        const FVector Centre = Contact + Base.TransformVectorNoScale(Arc);
        RightHand->SetWorldLocationAndRotation(Centre-Wrist.RotateVector(FVector(9.54,0,-3.53)),Wrist);
        RightHand->SetMorphTarget(TEXT("Relax"),1-Hook);
        static const HomeReach::FGrip Pose{TEXT("Hook"), TEXT("PhoneTouch"), TEXT("Catch"), TEXT("PhoneLoad"), TEXT("Phone"), TEXT("Loosen")};
        HomeReach::Grasp(*RightHand,HomeReach::EProp::Phone,Pose,Hook,T,.577f,.747f,2.233f,2.418f);
        HomeReach::Arc(*RightHand,TEXT("Relax"),TEXT("Hook"),TEXT("PreHook1"),TEXT("PreHook2"),TEXT("PreHook3"));
        RightHand->SetVisibility(true);
    }
    if (T >= .755f && !bContact)
    {
        bContact = true;
        if (!bHome) SetStep(EWAPrologueStep::Report);
    }
    if (T >= 2.81f) FinishAction();
}

void AWAProloguePlayer::AnimateWriting()
{
    if (!Ledger.IsValid()) { FinishAction(); return; }
    const float T = ActionTime;
    const float Stroke = FMath::SmoothStep(.29f, .71f, T);
    const FQuat Page = Ledger->GetActorQuat() * FRotator(0, 90, 0).Quaternion();
    const double Wave = .76*FMath::Sin(Stroke*14*PI)+.24*FMath::Sin(Stroke*23*PI+.3);
    const float TracePressure=HomeReach::Pulse(T,.08f,.32f,.67f,.928f);
    FollowAction(FVector(.98*TracePressure,.67*Stroke*TracePressure,-.33*TracePressure),
        FRotator(-.51*TracePressure,.63*TracePressure*Stroke,0));
    const FVector Nib = SignaturePoint() + Page.RotateVector(FVector(.34*Wave, 6.2*(Stroke-.5), .035));
    const FRotator Wrist = (Page * FRotator(-7, -38, 5 + 2*Wave).Quaternion()).Rotator();
    const float Approach = FMath::SmoothStep(0.f, .28f, T);
    const float Release = FMath::SmoothStep(.72f, .95f, T);
    const float OnPage = Approach - Release;
    const FVector Tip = Nib + FVector(-3, 25, 5)*(1-OnPage) + FVector(0, 0, 3*FMath::Sin(PI*OnPage));
    if (DeskPen.IsValid())
    {
        const FQuat Shaft = FRotationMatrix::MakeFromY(Wrist.RotateVector(FVector(-.62, 0, .785))).ToQuat();
        const FVector Origin = Tip - Shaft.RotateVector(FVector(0, -7.34, .59));
        const float InHand = FMath::SmoothStep(.01f, .16f, T) - FMath::SmoothStep(.84f, .95f, T);
        PenInHand->SetWorldLocationAndRotation(FMath::Lerp(DeskPen->GetComponentLocation(), Origin, InHand),
            FQuat::Slerp(DeskPen->GetComponentQuat(), Shaft, InHand));
    }
    RightHand->Reach(TEXT("Write"), Tip, Wrist, FVector(15.63, -4.17, -7.96),
        FMath::SmoothStep(.0f, .11f, T), FMath::SmoothStep(0.f, .19f, T)-FMath::SmoothStep(.84f, .95f, T),
        FMath::SmoothStep(.85f, .95f, T), FVector(-7, 16, 1));
    if (T >= .29f && !bContact)
    {
        bContact = true;
        Sign();
    }
    if (Ink)
    {
        const FString Signature(TEXT("D. Mercer"));
        const int32 Count = FMath::Clamp(1+FMath::FloorToInt(Stroke*Signature.Len()), 1, Signature.Len());
        Ink->SetText(FText::FromString(Signature.Left(Count)));
        Ink->SetWorldLocation(SignaturePoint() + Page.RotateVector(FVector(0, -3.1*(1.-double(Count)/Signature.Len()), 0)));
    }
    if (T >= .95f) FinishAction();
}

void AWAProloguePlayer::TickAction(float Dt)
{
    ActionTime += Dt;
    if (Action == EAction::Answer) { AnimatePhone(); return; }
    if (Action == EAction::Write) { AnimateWriting(); return; }
    if (Action == EAction::Unlock) { OpenHomeDoor(); return; }
    if (Action == EAction::None) return;
    if (!Cup.IsValid() || !Slip.IsValid()) { FinishAction(); return; }
    if (Action == EAction::Cup) MoveCup();
    else ReadSlip();
}

void AWAProloguePlayer::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* PC = Cast<APlayerController>(Controller);
    if (!PC) return;
    StepTime += Dt;
    MapTime += Dt;
    InspectTime += Dt;
    LockTime -= Dt;
    if (bTravelling)
    {
        if (LockTime <= 0.f)
        {
            LockTime = UE_BIG_NUMBER;
            UGameplayStatics::OpenLevel(this, FName(bHome ? Prologue::Station : Prologue::Arrival),
                true, bHome && bHasSlip ? TEXT("CarrySlip") : TEXT(""));
        }
        return;
    }
    if (Action != EAction::None) TickAction(Dt);
    if (!bInspecting && Action == EAction::None && !bTravelling)
    {
        float DX, DY;
        PC->GetInputMouseDelta(DX, DY);
        FRotator Rotation = PC->GetControlRotation().GetNormalized();
        Rotation.Yaw += 1.5 * DX;
        Rotation.Pitch = FMath::Clamp(Rotation.Pitch + 1.5 * DY, -82., 82.);
        PC->SetControlRotation(Rotation);
        const FRotator Flat(0, Rotation.Yaw, 0);
        AddMovementInput(Flat.Vector(), int32(PC->IsInputKeyDown(EKeys::W)) - int32(PC->IsInputKeyDown(EKeys::S)));
        AddMovementInput(Flat.RotateVector(FVector::RightVector), int32(PC->IsInputKeyDown(EKeys::D)) - int32(PC->IsInputKeyDown(EKeys::A)));
    }
    AnimateProps();
    UpdateUI();
}

void AWAProloguePlayer::CreateUI()
{
    Viewport = GetWorld()->GetGameViewport();
    if (!Viewport.IsValid()) return;
    auto Line = [](TSharedPtr<SBorder>& Box, TSharedPtr<STextBlock>& Text, bool bHint)
    {
        return SAssignNew(Box, SBorder)
            .BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
            .BorderBackgroundColor(FLinearColor(.01f,.012f,.013f,.82f))
            .Visibility(EVisibility::Collapsed).Padding(FMargin(15, 5))
            [SAssignNew(Text, STextBlock)
                .Justification(ETextJustify::Center)
                .Font(FCoreStyle::GetDefaultFontStyle("Regular", bHint ? 16 : 20))
                .ColorAndOpacity(bHint ? FLinearColor(.87f,.69f,.38f) : FLinearColor(.98f,.94f,.84f))];
    };
    SAssignNew(Overlay, SOverlay).Visibility(EVisibility::HitTestInvisible)
    + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,84)
        [Line(CaptionBox, Caption, false)]
    + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,38)
        [Line(HintBox, Hint, true)];
    Viewport->AddViewportWidgetContent(Overlay.ToSharedRef(), 15);
}

void AWAProloguePlayer::UpdateUI()
{
    if (!Overlay) return;
    const bool bExit = ReadyToLeave();
    const bool bNear = At(TargetActor(), bExit ? 158. : 190.);
    FString Line, Cue;
    if (bInspecting)
    {
        switch (Step)
        {
        case EWAPrologueStep::Breakfast:
            Line = InspectTime < 3.2f ? TEXT("媽媽　「取貨單給你，明早別忘了。」") : TEXT("女兒　「五、六、七……爸爸，少了一根。」");
            Cue = TEXT("E　移開杯子　　 Q　起身");
            break;
        case EWAPrologueStep::Eighth:
            Line = TEXT("女兒　「八！爸爸，明天你會陪我去吧？」");
            Cue = TEXT("E　收好取貨單，答應她　　 Q　起身");
            break;
        case EWAPrologueStep::Report:
            Line = TEXT("16:40　　舊醫院　　　回報時間還空著。");
            Cue = TEXT("E　簽出　　 Q　退開");
            break;
        case EWAPrologueStep::Packed:
            Line = TEXT("「明早，我陪妳去拿蛋糕。」");
            Cue = TEXT("E　起身");
            break;
        case EWAPrologueStep::Signed:
            Line = TEXT("值班員　「看完封條就回個電話。我給你留著這一欄。」");
            Cue = TEXT("E　離開櫃檯");
            break;
        default: break;
        }
    }
    else if (bExit)
    {
        Cue = bNear ? (bHome ? TEXT("E　出門上班") : TEXT("E　出發前往舊醫院")) : TEXT("回到正門");
    }
    else if (bHome)
    {
        if (MapTime < 4.4f) Line = TEXT("序幕　　明天是我生日");
        Cue = bNear ? TEXT("E　查看早餐桌") : TEXT("走近餐桌");
    }
    else if (Step == EWAPrologueStep::Call)
    {
        if (MapTime < 4.4f) Line = bHasSlip ? TEXT("下午　　取貨單還在襯衫口袋裡。") : TEXT("下午　　警局");
        Cue = bNear ? TEXT("E　接聽電話") : TEXT("去前臺接電話");
    }
    else
    {
        if (StepTime < 8.f) Line = TEXT("工務員　「舊醫院後門的封條被撕了。裡頭有人喊救命。」");
        Cue = bNear ? TEXT("E　查看出勤簿") : TEXT("走近前臺的出勤簿");
    }
    if (!bInspecting && !bExit && At(Door.Get(), 158.)) Cue = bHome ? TEXT("先回餐桌，女兒在等你。") : TEXT("先在櫃檯辦完出勤。");
    if (CanAnswerAtHome()) Cue = TEXT("E　接聽餐邊櫃上的電話");
    else if (bHome && Step == EWAPrologueStep::Packed && !bInspecting && !bNear && !bHomeAnswered)
        Cue = TEXT("左側餐邊櫃有電話可接聽　　或回正門出發");
    if (bHome && Action == EAction::Answer)
        Line = bContact ? TEXT("「早安，這裡是默瑟家。」") : TEXT("");
    if (Action == EAction::Slip && !bContact)
        Line = ActionTime < 2.63f ? TEXT("明早九點　　領取蛋糕") :
            (ActionTime < 4.29f ? TEXT("莎拉的筆跡　「明天。」") : TEXT(""));
    if (LockTime > 0.f || Action != EAction::None || bTravelling) Cue.Reset();
    ShowMessages(Line, Cue);
}

void AWAProloguePlayer::ShowMessages(const FString& Line, const FString& Cue)
{
    if (!Overlay) return;
    auto Set = [](const FString& Value, FString& Last, TSharedPtr<STextBlock>& Text, TSharedPtr<SBorder>& Box)
    {
        if (Last == Value) return;
        Last = Value;
        Text->SetText(FText::FromString(Value));
        Box->SetVisibility(Value.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible);
    };
    Set(Line, LastCaption, Caption, CaptionBox);
    Set(Cue, LastHint, Hint, HintBox);
}

void AWAProloguePlayer::EndPlay(const EEndPlayReason::Type Reason)
{
    if (Action != EAction::None) FinishAction();
    if (Phone.IsValid() && PhoneView.IsValid())
    {
        if (bHome) Phone->SetActorHiddenInGame(false);
        else if (UStaticMeshComponent* Original = Phone->FindComponentByClass<UStaticMeshComponent>())
            Original->SetHiddenInGame(false);
    }
    if (PhoneView.IsValid()) PhoneView->Destroy();
    if (DoorView.IsValid()) DoorView->Destroy();
    if (Viewport.IsValid() && Overlay) Viewport->RemoveViewportWidgetContent(Overlay.ToSharedRef());
    Overlay.Reset();
    Super::EndPlay(Reason);
}
