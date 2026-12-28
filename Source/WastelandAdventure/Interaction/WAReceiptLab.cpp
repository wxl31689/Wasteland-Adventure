#include "Interaction/WAReceiptLab.h"
#include "Interaction/WAInteractionComponent.h"
#include "Interaction/WAInteractionHand.h"
#include "WastelandAdventureCharacter.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/WAHealthComponent.h"
#include "Components/WACombatComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace ReceiptLab
{
    using Stage = EWAReceiptPhase;
    const FName PickUp(TEXT("PickUp"));
    const FName Flip(TEXT("Flip"));
    constexpr float FocusSeconds = .47f;
    constexpr float LiftSeconds = 1.58f;

    template<class T> T* Unique(UWorld* World, FName Tag)
    {
        TArray<AActor*> Found;
        UGameplayStatics::GetAllActorsWithTag(World, Tag, Found);
        return Found.Num() == 1 ? Cast<T>(Found[0]) : nullptr;
    }
}

AWAReceiptLabMode::AWAReceiptLabMode()
{
    bPracticeEnabled = false;
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = true;
}

void AWAReceiptLabMode::BeginPlay()
{
    using namespace ReceiptLab;
    Super::BeginPlay();
    PC = GetWorld()->GetFirstPlayerController();
    User = PC ? Cast<AWastelandAdventureCharacter>(PC->GetPawn()) : nullptr;
    Slip = Unique<AStaticMeshActor>(GetWorld(), TEXT("PR03_Slip"));
    CloseUp = Unique<ACameraActor>(GetWorld(), TEXT("PR03_CloseUp"));
    USkeletalMesh* Mesh = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/BenRenZaiChang/CedarHollow/Interaction/I03/SK_I03_PaperHand.SK_I03_PaperHand"));
    if (!ensure(User && InputComponent && Mesh && Slip && CloseUp && Slip->GetStaticMeshComponent()->GetStaticMesh())) return;
    AddTickPrerequisiteActor(PC);
    Rest = Slip->GetActorTransform();
    PC->SetControlRotation((Rest.GetLocation() - User->GetPawnViewLocation()).Rotation());
    Sensor = NewObject<UWAInteractionComponent>(User, TEXT("ReceiptFocus"));
    Sensor->RegisterComponent();
    FWAInteractionTarget& Target = Sensor->Targets.AddDefaulted_GetRef();
    Target.Id = PickUp;
    Target.Actor = Slip;
    Target.LocalPoint.Z = 1.4;
    Target.Prompt = FText::FromString(TEXT("拿起取货单"));
    Target.Range = 155;
    Target.HalfAngle = 14;
    Hand = NewObject<UWAInteractionHand>(User, TEXT("PaperHand"));
    Hand->SetSkeletalMesh(Mesh);
    Hand->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Hand->RegisterComponent();
    Hand->AddTickPrerequisiteActor(this);
    Hand->Stow();

    InputComponent->KeyBindings.RemoveAll([](const FInputKeyBinding& K){ return K.Chord.Key == EKeys::V; });
    InputComponent->BindKey(EKeys::E, IE_Pressed, this, &AWAReceiptLabMode::Use);
    InputComponent->BindKey(EKeys::E, IE_Released, this, &AWAReceiptLabMode::ReleaseUse);
    InputComponent->BindKey(EKeys::Q, IE_Pressed, this, &AWAReceiptLabMode::ReturnSlip);
    InputComponent->BindKey(EKeys::R, IE_Pressed, this, &AWAReceiptLabMode::Magnify);
    InputComponent->BindKey(EKeys::R, IE_Released, this, &AWAReceiptLabMode::ReleaseZoom);

    if (UGameViewportClient* Screen = GetWorld()->GetGameViewport())
    {
        const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
        Guide = SNew(SOverlay).Visibility(EVisibility::HitTestInvisible)
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
        [SAssignNew(Dot, SBorder).BorderImage(White).Padding(1).BorderBackgroundColor(FLinearColor(0,0,0,.55f))
            [SNew(SBox).WidthOverride(4).HeightOverride(4)
                [SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(.99f,.94f,.79f))]]]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,87)
        [SNew(SBorder).BorderImage(White).Padding(FMargin(18,8)).BorderBackgroundColor(FLinearColor(.02f,.014f,.011f,.78f))
            [SAssignNew(Translation, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",17))
                .ColorAndOpacity(FLinearColor(1,.93f,.76f))]]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,38)
        [SNew(SBorder).BorderImage(White).Padding(FMargin(17,8)).BorderBackgroundColor(FLinearColor(.01f,.014f,.015f,.83f))
            [SAssignNew(Message, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",15))
                .ColorAndOpacity(FLinearColor(.98f,.96f,.91f))]];
        Screen->AddViewportWidgetContent(Guide.ToSharedRef(),20);
        Translation->GetParentWidget()->SetVisibility(EVisibility::Collapsed);
    }
    UE_LOG(LogTemp, Display, TEXT("I03 ready player=%s slip=%s"), *User->GetName(), *Rest.GetLocation().ToString());
}

bool AWAReceiptLabMode::CanRead() const
{
    return IsValid(Slip) && IsValid(CloseUp) && IsValid(User) && IsValid(Hand) && IsValid(PC) &&
        PC->GetPawn() == User && IsFirstPerson() && !User->GetHealthComponent()->IsDead() &&
        !User->IsDodging() && !User->GetCombatComponent()->IsAttacking() &&
        User->GetCharacterMovement()->IsMovingOnGround();
}

FName AWAReceiptLabMode::FocusAction(bool bPress)
{
    using namespace ReceiptLab;
    const bool bReading = Phase == Stage::Reading;
    const bool bBusy = Phase != Stage::Idle && !bReading;
    Sensor->Targets[0].bAvailable = CanRead() && PC->GetViewTarget() == User;
    const FName Modal = bReading ? Flip : NAME_None;
    const FText Prompt = bReading ? FText::FromString(TEXT("翻面")) : FText::GetEmpty();
    if (bPress) return Sensor->Press(bBusy, Modal, Prompt);
    Sensor->Refresh(bBusy, Modal, Prompt);
    return NAME_None;
}

void AWAReceiptLabMode::Use()
{
    using namespace ReceiptLab;
    if (!IsValid(Sensor)) return;
    const FName Id = FocusAction(true);
    if (Id == Flip && Phase == Stage::Reading)
    {
        bBack = !bBack;
        Phase = Stage::Turning;
    }
    else if (Id == PickUp && Phase == Stage::Idle)
    {
        OldLook = PC->GetControlRotation();
        User->StopSprint();
        User->StopJumping();
        User->GetCharacterMovement()->StopMovementImmediately();
        User->ConsumeMovementInputVector();
        InputComponent->bBlockInput = true;
        PC->SetIgnoreMoveInput(true);
        PC->SetIgnoreLookInput(true);
        PC->SetViewTargetWithBlend(CloseUp, FocusSeconds, VTBlend_Cubic);
        BlendTime = 0;
        Phase = Stage::Focusing;
    }
}

void AWAReceiptLabMode::ReleaseUse()
{
    if (IsValid(Sensor)) Sensor->Release();
}

void AWAReceiptLabMode::Magnify()
{
    if (!bZoomHeld && Phase == EWAReceiptPhase::Reading) bNear = !bNear;
    bZoomHeld = true;
}

void AWAReceiptLabMode::ReturnSlip()
{
    using Stage = EWAReceiptPhase;
    if (Phase == Stage::Idle || Phase == Stage::Leaving || bReturning) return;
    bReturning = true;
    bBack = bNear = false;
    // Unwind the wrist with the paper still in the same grip before lowering.
    if (Phase != Stage::Focusing) Phase = Turn > 0 || Zoom > 0 ? Stage::Turning : Stage::Replacing;
}

void AWAReceiptLabMode::Advance(float Dt)
{
    using namespace ReceiptLab;
    if (!CanRead() || FVector::Dist(User->GetActorLocation(), Rest.GetLocation()) > 162)
    {
        Finish();
        return;
    }
    if (Phase == Stage::Leaving)
    {
        BlendTime += Dt;
        if (BlendTime >= FocusSeconds) Finish();
        return;
    }
    if (Phase == Stage::Focusing)
    {
        BlendTime += Dt;
        if (BlendTime < FocusSeconds) return;
        Phase = bReturning ? Stage::Replacing : Stage::Lifting;
    }
    if (Phase == Stage::Lifting)
    {
        ActionTime = FMath::Min(ActionTime + Dt, LiftSeconds);
        if (ActionTime >= LiftSeconds)
        {
            ++Visits;
            Seen |= 1;
            Phase = Stage::Reading;
        }
    }
    else if (Phase == Stage::Turning || Phase == Stage::Reading)
    {
        const float Goal = bBack ? 1.f : 0.f;
        Turn = FMath::FInterpConstantTo(Turn, Goal, Dt, 1.16f);
        Zoom = FMath::FInterpConstantTo(Zoom, bNear ? 1.f : 0.f, Dt, 2.9f);
        if (Turn == Goal && (!bReturning || Zoom == 0))
        {
            if (!bReturning) Seen |= bBack ? 2 : 1;
            Phase = bReturning ? Stage::Replacing : Stage::Reading;
        }
    }
    else if (Phase == Stage::Replacing)
    {
        ActionTime = FMath::Max(ActionTime - Dt*1.12f, 0.f);
        if (ActionTime <= 0)
        {
            Hand->Stow();
            Slip->SetActorTransform(Rest);
            PC->SetControlRotation(OldLook);
            PC->SetViewTargetWithBlend(User, FocusSeconds, VTBlend_Cubic);
            BlendTime = 0;
            Phase = Stage::Leaving;
            return;
        }
    }
    Pose();
}

void AWAReceiptLabMode::Pose()
{
    using namespace ReceiptLab;
    const float T = ActionTime;
    const float Slide = FMath::SmoothStep(.36f,.59f,T);
    const float Edge = FMath::SmoothStep(.47f,.685f,T);
    const float Reach = 1-FMath::SmoothStep(.025f,.355f,T);
    const float Press = FMath::SmoothStep(.09f,.353f,T);
    const float Tuck = FMath::SmoothStep(.49f,.715f,T);
    const float Pinch = FMath::SmoothStep(.71f,.856f,T);
    const float Lift = FMath::SmoothStep(.86f,LiftSeconds,T);
    const float Roll = FMath::SmoothStep(0.f,1.f,Turn);
    const float Near = FMath::SmoothStep(0.f,1.f,Zoom);
    const float Mid = 4*Roll*(1-Roll);
    const float Cradle = FMath::SmoothStep(.22f,.92f,Turn);

    // Roll the lifted page on its long edge. Keep the wrist outboard and
    // move the whole grip slightly away from the lens as the edge passes.
    const UCameraComponent* Camera = CloseUp->GetCameraComponent();
    const FQuat View = Camera->GetComponentQuat();
    // Let the thumb lead. Leave space to the right of the reverse side
    // for the palm even when turning from the magnified view.
    const FVector ReadAt = Camera->GetComponentLocation() + View.RotateVector(
        FVector(33.5-6*Near+2.5*Roll+4*Mid, -1.9-2.6*Roll+1.8*Near*Roll, 1.25-1.4*Roll-.86*Mid));
    const FQuat Facing = View * FRotator(0,0,-3+20*Roll).Quaternion()
        * FRotator(0,-90,-83+166*Roll).Quaternion();
    // Reuse FP09's contact frame and timing through the initial pinch.
    const FVector Pivot(8,0,0);
    const FQuat Pry = FRotator(-13*Edge,0,0).Quaternion();
    const FVector LiftAt = Rest.TransformPosition(Pivot-Pry.RotateVector(Pivot)) + FVector(-4.1*Slide,1.1*Slide,0);
    const FVector At = FMath::Lerp(LiftAt,ReadAt,Lift) + FVector(0,0,4.6*FMath::Sin(PI*Lift));
    const FQuat Page = FQuat::Slerp(Rest.GetRotation()*Pry,Facing,Lift);
    Slip->SetActorLocationAndRotation(At,Page);
    const FQuat Wrist = Page*FRotator(-9-8*Reach,50+12*Reach,15*Reach).Quaternion();
    const FVector Hover(-26*Reach,34*Reach,3.3*Reach+4.7*FMath::Sin(PI*Reach));
    const FVector Point = At+Page.RotateVector(FVector(-5.1,-.75,.17));
    Hand->SetWorldLocationAndRotation(Point+Hover-Wrist.RotateVector(FVector(14.72,-3.32,-5.44)),Wrist);
    Hand->SetMorphTarget(TEXT("Relax"),1-Press);
    Hand->SetMorphTarget(TEXT("Slide"),Press-Tuck);
    Hand->SetMorphTarget(TEXT("Tuck"),Tuck-Pinch);
    // Only the ring finger, little finger and heel of the hand flex.
    // Both poses share the pinch pads and the contact transform.
    Hand->SetMorphTarget(TEXT("Paper"),Pinch*(1-Cradle));
    Hand->SetMorphTarget(TEXT("Cradle"),Pinch*Cradle);
    Hand->SetVisibility(true);
}

void AWAReceiptLabMode::Finish()
{
    if (IsValid(Hand)) Hand->Stow();
    if (IsValid(Slip)) Slip->SetActorTransform(Rest);
    if (IsValid(PC))
    {
        PC->SetIgnoreMoveInput(false);
        PC->SetIgnoreLookInput(false);
        if (IsValid(User) && PC->GetPawn() == User)
        {
            PC->SetControlRotation(OldLook);
            PC->SetViewTarget(User);
        }
    }
    if (InputComponent) InputComponent->bBlockInput = false;
    ActionTime = Turn = Zoom = BlendTime = 0;
    bBack = bNear = bReturning = false;
    Phase = EWAReceiptPhase::Idle;
    UE_LOG(LogTemp,Display,TEXT("I03 restored visits=%d seen=%d"),Visits,Seen);
}

void AWAReceiptLabMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!IsValid(Sensor)) return;
    if (Phase != EWAReceiptPhase::Idle) Advance(FMath::Min(.05f,DeltaSeconds));
    FocusAction(false);
    UpdateGuide();
}

void AWAReceiptLabMode::UpdateGuide()
{
    using Stage = EWAReceiptPhase;
    using Status = EWAInteractionStatus;
    if (!Guide) return;
    FString Hint;
    FString Line;
    const auto& Focus = Sensor->Focus;
    if (Phase == Stage::Reading)
    {
        Line = bBack ? TEXT("莎拉的笔迹    “明天。”") : TEXT("默瑟先生的蛋糕    ·    11 月 10 日上午 9 点取");
        Hint = bNear ? TEXT("E   翻面       R   拉远       Q   放回") : TEXT("E   翻面       R   拉近       Q   放回");
    }
    else if (Phase == Stage::Idle)
    {
        if (Focus.Status == Status::Ready)
            Hint = Visits == 0 ? TEXT("E   拿起取货单") : TEXT("E   再看一次");
        else if (Focus.Status == Status::Held) Hint = TEXT("松开 E 后再试");
        else if (Focus.Status == Status::Obstructed) Hint = TEXT("视线被挡住了");
        else if (Focus.Status == Status::OutOfRange) Hint = TEXT("靠近早餐桌");
        else Hint = TEXT("看向桌上的取货单");
    }
    else if (!bReturning) Hint = TEXT("Q   放回");
    Dot->SetVisibility(Phase == Stage::Idle ? EVisibility::HitTestInvisible : EVisibility::Collapsed);
    auto Show = [](const TSharedPtr<STextBlock>& Label, FString& Old, const FString& Value)
    {
        if (Value == Old) return;
        Label->SetText(FText::FromString(Value));
        Label->GetParentWidget()->SetVisibility(Value.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible);
        Old = Value;
    };
    Show(Message,LastMessage,Hint);
    Show(Translation,LastLine,Line);
}

void AWAReceiptLabMode::EndPlay(const EEndPlayReason::Type Reason)
{
    if (Phase != EWAReceiptPhase::Idle) Finish();
    if (UGameViewportClient* Screen = GetWorld()->GetGameViewport(); Screen && Guide)
        Screen->RemoveViewportWidgetContent(Guide.ToSharedRef());
    Guide.Reset();
    Dot.Reset();
    Message.Reset();
    Translation.Reset();
    Super::EndPlay(Reason);
}
