#include "Interaction/WAWoodDoorLab.h"
#include "Interaction/WAWoodDoor.h"
#include "Interaction/WAInteractionComponent.h"
#include "Interaction/WAInteractionHand.h"
#include "WastelandAdventureCharacter.h"
#include "Components/WAHealthComponent.h"
#include "Components/WACombatComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Styling/CoreStyle.h"
#include "UObject/ConstructorHelpers.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace DoorLab
{
    using FPhase = EWADoorPhase;
    const FName Open(TEXT("Open"));
    constexpr float Contact = .715f;
    constexpr float Down = .83f;
    constexpr float Unlock = 1.16f;
    constexpr float Spring = 1.97f;
    constexpr float End = Unlock + AWAWoodDoor::SwingSeconds;

    float Ease(float T, float A, float B)
    {
        return FMath::SmoothStep(A, B, T);
    }
    float Angle(float T)
    {
        return AWAWoodDoor::Travel * Ease(T, Unlock, End);
    }
    float Press(float T)
    {
        return AWAWoodDoor::Depression * (Ease(T, Down, Unlock) - Ease(T, 1.675f, Spring));
    }
    FRotator Look(FRotator A, FRotator B, float Fraction)
    {
        return A + (B - A).GetNormalized() * Fraction;
    }
}

AWAWoodDoorLabMode::AWAWoodDoorLabMode()
{
    bPracticeEnabled = false;
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = true;
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Mesh(
        TEXT("/Game/BenRenZaiChang/CedarHollow/Interaction/I02Hand/SK_FP10_Mercer.SK_FP10_Mercer"));
    HandAsset = Mesh.Object;
}

void AWAWoodDoorLabMode::BeginPlay()
{
    Super::BeginPlay();
    PC = GetWorld()->GetFirstPlayerController();
    User = PC ? Cast<AWastelandAdventureCharacter>(PC->GetPawn()) : nullptr;
    Door = Cast<AWAWoodDoor>(UGameplayStatics::GetActorOfClass(this, AWAWoodDoor::StaticClass()));
    if (!ensure(PC && InputComponent && User && Door && HandAsset && Door->Leaf->GetStaticMesh() &&
        Door->Lever->GetStaticMesh() && Door->Bolt->GetStaticMesh())) return;

    AddTickPrerequisiteActor(PC);
    Sensor = NewObject<UWAInteractionComponent>(User, TEXT("DoorFocus"));
    Sensor->RegisterComponent();
    FWAInteractionTarget& Target = Sensor->Targets.AddDefaulted_GetRef();
    Target.Id = DoorLab::Open;
    Target.Actor = Door;
    Target.LocalPoint = Door->GetActorTransform().InverseTransformPosition(Door->Grip());
    Target.Prompt = FText::FromString(TEXT("推开档案室木门"));
    Target.Range = 175;
    Target.HalfAngle = 17;

    Hand = NewObject<UWAInteractionHand>(User, TEXT("DoorHand"));
    Hand->SetSkeletalMesh(HandAsset);
    Hand->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Hand->RegisterComponent();
    Hand->AddTickPrerequisiteActor(this);
    Hand->Stow();
    // This test has a first-person hand, not a third-person full body action.
    InputComponent->KeyBindings.RemoveAll([](const FInputKeyBinding& Key) { return Key.Chord.Key == EKeys::V; });
    InputComponent->BindKey(EKeys::E, IE_Pressed, this, &AWAWoodDoorLabMode::Use);
    InputComponent->BindKey(EKeys::E, IE_Released, this, &AWAWoodDoorLabMode::ReleaseUse);
    InputComponent->BindKey(EKeys::Q, IE_Pressed, this, &AWAWoodDoorLabMode::Cancel);
    InputComponent->BindKey(EKeys::R, IE_Released, this, &AWAWoodDoorLabMode::RestartLab);
    const FVector Eye = User->GetActorLocation() + FVector(0, 0, 66);
    PC->SetControlRotation((Door->Grip() + FVector(0, 0, 19) - Eye).Rotation());

    if (UGameViewportClient* Screen = GetWorld()->GetGameViewport())
    {
        const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
        SAssignNew(Guide, SOverlay).Visibility(EVisibility::HitTestInvisible)
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
        [SAssignNew(Reticle, SBorder).BorderImage(White).Padding(1)
            .BorderBackgroundColor(FLinearColor(0,0,0,.68f))
            [SNew(SBox).WidthOverride(4).HeightOverride(4)
                [SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(.98f,.96f,.84f))]]]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 46)
        [SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(.009f,.015f,.014f,.83f))
            .Padding(FMargin(18, 9))
            [SAssignNew(Message, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 15))
                .ColorAndOpacity(FLinearColor(.98f,.92f,.76f))]];
        Screen->AddViewportWidgetContent(Guide.ToSharedRef(), 20);
    }
    UE_LOG(LogTemp, Display, TEXT("I02 ready player=%s grip=%s"), *User->GetName(), *Door->Grip().ToString());
}

bool AWAWoodDoorLabMode::CanAct() const
{
    return IsValid(Door) && IsValid(User) && IsValid(PC) && PC->GetPawn() == User &&
        PC->GetViewTarget() == User && IsValid(Hand) && IsFirstPerson() &&
        !User->GetHealthComponent()->IsDead() && !User->IsDodging() &&
        !User->GetCombatComponent()->IsAttacking() && User->GetCharacterMovement()->IsMovingOnGround() &&
        Door->GetActorTransform().InverseTransformPosition(User->GetActorLocation()).X < -30;
}

void AWAWoodDoorLabMode::Use()
{
    if (!IsValid(Sensor) || bRestarting) return;
    const bool bAvailable = Phase == EWADoorPhase::Idle && CanAct();
    Sensor->Targets[0].bAvailable = bAvailable;
    if (Sensor->Press(bLocked, NAME_None, FText::GetEmpty()) != DoorLab::Open || !bAvailable) return;

    BeginPosition = User->GetActorLocation();
    Stand = Door->GetActorTransform().TransformPosition(FVector(-56, 4, 0));
    Stand.Z = BeginPosition.Z;
    const UCapsuleComponent* Body = User->GetCapsuleComponent();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(DoorApproach), false, User);
    if (GetWorld()->SweepTestByChannel(BeginPosition, Stand, FQuat::Identity, ECC_Pawn,
        Body->GetCollisionShape(), Query) || !Door->ArcClear(0, AWAWoodDoor::Travel, 0))
    {
        BlockedUntil = GetWorld()->GetTimeSeconds() + 1.3f;
        UE_LOG(LogTemp, Display, TEXT("I02 blocked before align"));
        return;
    }

    bLocked = true;
    InputComponent->bBlockInput = true;
    PC->SetIgnoreMoveInput(true);
    PC->SetIgnoreLookInput(true);
    User->StopSprint();
    User->StopJumping();
    User->GetCharacterMovement()->StopMovementImmediately();
    User->ConsumeMovementInputVector();
    BeginLook = PC->GetControlRotation();
    GripLook = (Door->GetActorTransform().TransformPosition(FVector(0, 20, 111)) -
        Stand - FVector(0, 0, 66)).Rotation();
    AlignSeconds = .24f + float(FVector::Dist2D(Stand, BeginPosition)) / 225.f;
    ActionTime = AlignTime = BlockedUntil = 0;
    Phase = EWADoorPhase::Align;
    UE_LOG(LogTemp, Display, TEXT("I02 align seconds=%.3f from=%s"), AlignSeconds, *BeginPosition.ToString());
}

void AWAWoodDoorLabMode::ReleaseUse()
{
    if (IsValid(Sensor)) Sensor->Release();
}

void AWAWoodDoorLabMode::Cancel()
{
    if (Phase == EWADoorPhase::Align) Finish(EWADoorPhase::Idle);
    else if (Phase == EWADoorPhase::Reach) Phase = EWADoorPhase::Return;
}

void AWAWoodDoorLabMode::RestartLab()
{
    if (bLocked || bRestarting) return;
    bRestarting = true;
    UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Tests/L_I02_WoodDoor"));
}

bool AWAWoodDoorLabMode::MoveTo(FVector Target)
{
    FHitResult Hit;
    User->SetActorLocation(Target, true, &Hit);
    return !Hit.bBlockingHit && User->GetActorLocation().Equals(Target, .15);
}

void AWAWoodDoorLabMode::Advance(float DeltaSeconds)
{
    using namespace DoorLab;
    if (!CanAct() || FVector::Dist(User->GetActorLocation(), Door->Grip()) > 185 ||
        (Phase != FPhase::Align && FVector::Dist2D(Stand, User->GetActorLocation()) > 3))
    {
        Finish(Commits ? FPhase::Stopped : FPhase::Idle);
        return;
    }
    if (Phase == FPhase::Align)
    {
        const float Last = AlignTime;
        AlignTime += DeltaSeconds;
        const float Blend = Ease(AlignTime, 0, AlignSeconds);
        if (!MoveTo(FMath::Lerp(BeginPosition, Stand, double(Blend))))
        {
            BlockedUntil = GetWorld()->GetTimeSeconds() + 1.3f;
            Finish(FPhase::Idle);
            return;
        }
        if (AlignSeconds > .42f && Last < AlignSeconds * .72f && AlignTime >= AlignSeconds * .72f)
            Door->Cue(EWADoorSound::Step);
        PC->SetControlRotation(Look(BeginLook, GripLook, Blend));
        if (AlignTime >= AlignSeconds) Phase = FPhase::Reach;
        return;
    }

    const float Prev = ActionTime;
    if (Phase == FPhase::Return)
    {
        ActionTime = FMath::Max(0.f, Prev - 1.42f * DeltaSeconds);
        Door->Pose(0, Press(ActionTime));
        DrawHand(ActionTime);
        PC->SetControlRotation(GripLook + FRotator(-2.f * Ease(ActionTime, Down, Unlock), 0, 0));
        if (ActionTime == 0) Finish(FPhase::Idle);
        return;
    }

    const float T = FMath::Min(Prev + DeltaSeconds, End);
    if (Prev < Contact && T >= Contact) Door->Cue(EWADoorSound::Contact);
    if (Prev < Unlock && T >= Unlock)
    {
        if (!Door->ArcClear(0, AWAWoodDoor::Travel, AWAWoodDoor::Depression))
        {
            BlockedUntil = GetWorld()->GetTimeSeconds() + 1.6f;
            Phase = FPhase::Return;
            return;
        }
        Door->Pose(0, AWAWoodDoor::Depression);
        ++Commits;
        Phase = FPhase::Push;
        Door->Cue(EWADoorSound::Latch);
        Door->Cue(EWADoorSound::Swing);
    }
    if (T > Unlock && !Door->ArcClear(Angle(Prev), Angle(T), Press(T)))
    {
        Finish(FPhase::Stopped);
        return;
    }
    ActionTime = T;
    Door->Pose(Angle(T), Press(T));
    // Shift weight onto the front foot while pushing. Sweep the player, even
    // though the door has already cleared its own path.
    if (T > Unlock && Prev < 1.65f)
    {
        FVector Forward = Door->GetActorTransform().TransformPosition(
            FVector(-56 + 9 * Ease(T, Unlock, 1.65f), 4, 0));
        Forward.Z = Stand.Z;
        if (!MoveTo(Forward))
        {
            Finish(FPhase::Stopped);
            return;
        }
        Stand = Forward;
    }
    DrawHand(T);
    if (Prev < Spring && T >= Spring) Door->Cue(EWADoorSound::Spring);
    if (T >= 1.73f) Phase = FPhase::Recover;
    const FRotator Through = Door->GetActorRotation() + FRotator(-4, 0, 0);
    const FRotator Follow = GripLook + FRotator(-2.f * Ease(T, Down, Unlock), 0, 0);
    PC->SetControlRotation(Look(Follow, Through, Ease(T, 1.43f, 2.72f)));
    if (T >= End)
    {
        Door->Cue(EWADoorSound::Stop);
        Finish(FPhase::Open);
    }
}

void AWAWoodDoorLabMode::DrawHand(float T)
{
    using namespace DoorLab;
    // Use the actual spindle transform throughout contact. After release, ease
    // the wrist away from the moving leaf so the elbow never follows its full arc.
    // Slow the retreat only after clearing the lever. Keep U decreasing
    // throughout, including when the player cancels before unlocking.
    const float U = FMath::Min(T, Down) - 1.24f * FMath::Max(0.f, T - 1.36f)
        + .24f * Ease(T, 1.68f, 2.045f);
    if (U <= 0)
    {
        Hand->Stow();
        return;
    }
    const float Away = 1 - Ease(U, 0, .615f);
    const float Height = -36 + 47 * Ease(U, 0, .43f) - 11 * Ease(U, .45f, .72f);
    const bool bRetracting = T > 1.36f;
    const float Supination = bRetracting ? Ease(T, 1.66f, 1.925f) : 1 - Ease(U, .18f, .495f);
    const float Hook = Ease(U, 0, .47f) * (1 - (bRetracting ? .69f : .38f) * Supination);
    const float GripWeight = Ease(U, .59f, Down);
    const FVector Palm(9.54, 0, -3.53);
    // The return path passes inside the jamb. Keep following the spindle
    // until the fingers have opened and risen clear of the grip.
    // Approach thumb first. On release supinate the forearm and let the
    // fingers uncurl as the wrist travels back in towards the chest.
    const FVector Offset = bRetracting ? FVector(-60 * Away + Supination, -8 * Away - 3 * Supination, Height + 11 * Supination)
                                       : FVector(-38 * Away, 25 * Away, Height);
    const FQuat Bend = FRotator(-18 + 26 * Away + (bRetracting ? 13 : 5) * Supination,
                                (bRetracting ? -12 : -22) * Away - (bRetracting ? 33 : 14) * Supination,
                                -9 * Away + (bRetracting ? 129 : 93) * Supination).Quaternion();
    FVector Anchor = Door->Grip();
    FQuat Basis = Door->Lever->GetComponentQuat();
    if (T > 1.55f)
    {
        const float D = FMath::Min((T - 1.55f) / .16f, 1.f);
        const float Follow = 1.55f + .16f * (D - .5f * D * D);
        const FQuat Leaf = Door->GetActorQuat() * FRotator(0, -Angle(Follow), 0).Quaternion();
        Basis = Leaf * FRotator(0, 0, -Press(Follow)).Quaternion();
        const FVector GripLocal = Door->Lever->GetComponentTransform().InverseTransformPosition(Anchor);
        Anchor = Door->Leaf->GetComponentLocation() + Leaf.RotateVector(Door->Lever->GetRelativeLocation())
            + Basis.RotateVector(GripLocal);
        Basis = FQuat::Slerp(Basis, Door->GetActorQuat(), Ease(T, 1.6f, 1.95f));
    }
    const FQuat Wrist = Basis * Bend;
    Hand->SetWorldLocationAndRotation(Anchor + Basis.RotateVector(Offset) - Wrist.RotateVector(Palm), Wrist);
    Hand->SetMorphTarget(TEXT("Relax"), 1 - Hook);
    Hand->SetMorphTarget(TEXT("Hook"), Hook - GripWeight);
    Hand->SetMorphTarget(TEXT("Phone"), GripWeight);
    Hand->SetVisibility(true);
}

void AWAWoodDoorLabMode::Finish(EWADoorPhase End)
{
    if (IsValid(Hand)) Hand->Stow();
    if (IsValid(Door) && End != EWADoorPhase::Open)
    {
        Door->Silence();
        if (!Commits) Door->Pose(0, 0);
    }
    if (bLocked && IsValid(PC))
    {
        PC->SetIgnoreMoveInput(false);
        PC->SetIgnoreLookInput(false);
    }
    if (InputComponent) InputComponent->bBlockInput = false;
    bLocked = false;
    Phase = End;
    if (Phase == EWADoorPhase::Idle) ActionTime = 0;
    UE_LOG(LogTemp, Display, TEXT("I02 finish phase=%d commits=%d t=%.4f"), int32(End), Commits, ActionTime);
}

void AWAWoodDoorLabMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bRestarting) return;
    if (bLocked) Advance(DeltaSeconds);
    if (!IsValid(Sensor)) return;
    Sensor->Targets[0].bAvailable = Phase == EWADoorPhase::Idle && CanAct();
    Sensor->Refresh(bLocked, NAME_None, FText::GetEmpty());
    UpdateGuide();
}

void AWAWoodDoorLabMode::UpdateGuide()
{
    if (!Message) return;
    using State = EWAInteractionStatus;
    using PhaseType = EWADoorPhase;
    const FWAInteractionFocus& Focus = Sensor->Focus;
    FString Hint;
    if (Phase == PhaseType::Open) Hint = TEXT("W   走进档案室      ·      R   重新试玩");
    else if (Phase == PhaseType::Stopped) Hint = TEXT("动作中断      ·      R   重新试玩");
    else if (GetWorld()->GetTimeSeconds() < BlockedUntil) Hint = TEXT("通道有阻碍，暂时无法开门");
    else if (bLocked)
    {
        if (Phase == PhaseType::Align || Phase == PhaseType::Reach) Hint = TEXT("Q   取消");
    }
    else if (Focus.Status == State::Ready) Hint = TEXT("E   ") + Focus.Prompt.ToString();
    else if (Focus.Status == State::OutOfRange) Hint = TEXT("靠近门把手");
    else if (Focus.Status == State::Obstructed) Hint = TEXT("视线被挡住了");
    else if (Focus.Status == State::Held) Hint = TEXT("松开 E 后再试");
    else Hint = TEXT("对准黄铜把手      ·      R   重置");
    Reticle->SetVisibility(!bLocked && !Commits ? EVisibility::HitTestInvisible : EVisibility::Collapsed);
    if (Hint != PreviousHint)
    {
        Message->SetText(FText::FromString(Hint));
        Message->GetParentWidget()->SetVisibility(Hint.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible);
        PreviousHint = Hint;
    }
}

void AWAWoodDoorLabMode::EndPlay(const EEndPlayReason::Type Reason)
{
    if (bLocked) Finish(Commits ? EWADoorPhase::Stopped : EWADoorPhase::Idle);
    if (UGameViewportClient* Screen = GetWorld()->GetGameViewport(); Screen && Guide)
        Screen->RemoveViewportWidgetContent(Guide.ToSharedRef());
    Guide.Reset();
    Reticle.Reset();
    Message.Reset();
    Super::EndPlay(Reason);
}
