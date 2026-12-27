#include "Interaction/WAInteractionLab.h"
#include "Interaction/WAInteractionComponent.h"
#include "Components/InputComponent.h"
#include "Components/LightComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace InteractionLab
{
    const FName Answer(TEXT("Answer"));
    const FName Read(TEXT("Read"));
    const FName Lamp(TEXT("Lamp"));
    const FName Sign(TEXT("Sign"));
    const FName Stand(TEXT("Stand"));
}

AWAInteractionLabMode::AWAInteractionLabMode()
{
    DefaultPawnClass = AWAInteractionLabPlayer::StaticClass();
}

AWAInteractionLabPlayer::AWAInteractionLabPlayer()
{
    Interaction = CreateDefaultSubobject<UWAInteractionComponent>(TEXT("Interaction"));
}

void AWAInteractionLabPlayer::BeginPlay()
{
    Super::BeginPlay();
    auto AddPoint = [this](FName Tag, FName Id, FVector Offset, const TCHAR* Prompt)
    {
        TArray<AActor*> Actors;
        UGameplayStatics::GetAllActorsWithTag(this, Tag, Actors);
        if (!ensureMsgf(Actors.Num() == 1, TEXT("I01 expected one %s"), *Tag.ToString())) return;
        FWAInteractionTarget& Point = Interaction->Targets.AddDefaulted_GetRef();
        Point.Actor = Actors[0];
        Point.Id = Id;
        Point.LocalPoint = Offset;
        Point.Prompt = FText::FromString(Prompt);
    };
    AddPoint(TEXT("PR03_Phone"), InteractionLab::Answer, FVector(0, 5.37, 13.15), TEXT("接听电话"));
    AddPoint(TEXT("PR03_Ledger"), InteractionLab::Read, FVector(0, 0, 2.5), TEXT("查看出勤簿"));
    AddPoint(TEXT("I01_Lamp"), InteractionLab::Lamp, FVector(0, 0, 28), TEXT("关闭台灯"));
    TArray<AActor*> Lamps;
    UGameplayStatics::GetAllActorsWithTag(this, TEXT("I01_Light"), Lamps);
    for (AActor* Actor : Lamps)
    {
        if (ULightComponent* Light = Actor->FindComponentByClass<ULightComponent>()) Lights.Add(Light);
    }
    if (APlayerController* PC = Cast<APlayerController>(Controller))
        PC->SetControlRotation(FRotator(-14, -9, 0));

    if (UGameViewportClient* Screen = GetWorld()->GetGameViewport())
    {
        const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
        SAssignNew(Guide, SOverlay).Visibility(EVisibility::HitTestInvisible)
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
        [SAssignNew(Reticle, SBorder).BorderImage(White).Padding(1)
            .BorderBackgroundColor(FLinearColor(0,0,0,.72f))
            [SNew(SBox).WidthOverride(5).HeightOverride(5)
                [SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(.98f,.92f,.75f))]]]
        + SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(28, 24, 0, 0)
        [SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(.009f,.017f,.016f,.84f))
            .Padding(FMargin(15, 9))
            [SAssignNew(Status, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 14))
                .ColorAndOpacity(FLinearColor(.97f,.90f,.73f))]];
        Screen->AddViewportWidgetContent(Guide.ToSharedRef(), 14);
    }
    UpdateUI();
    UE_LOG(LogTemp, Display, TEXT("I01 desk ready targets=%d lights=%d"), Interaction->Targets.Num(), Lights.Num());
}

void AWAInteractionLabPlayer::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    // Holding R across a level load must not reload the new instance.
    Input->BindKey(EKeys::R, IE_Released, this, &AWAInteractionLabPlayer::RestartLab);
}

void AWAInteractionLabPlayer::RestartLab()
{
    if (bRestarting || IsInteractionBusy()) return;
    bRestarting = true;
    UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Tests/L_I01_Interaction"));
}

FName AWAInteractionLabPlayer::Evaluate(bool bPress)
{
    const EWAPrologueStep DeskStep = GetStep();
    for (FWAInteractionTarget& Target : Interaction->Targets)
    {
        if (Target.Id == InteractionLab::Answer) Target.bAvailable = DeskStep == EWAPrologueStep::Call;
        if (Target.Id == InteractionLab::Read) Target.bAvailable = DeskStep == EWAPrologueStep::Report;
        if (Target.Id == InteractionLab::Lamp)
            Target.bAvailable = Lights.Num() == 2 && Lights[0].IsValid() && Lights[1].IsValid();
    }
    FName Modal;
    FText Prompt;
    if (IsInspecting())
    {
        const bool bSigned = DeskStep == EWAPrologueStep::Signed;
        Modal = bSigned ? InteractionLab::Stand : InteractionLab::Sign;
        Prompt = bSigned ? NSLOCTEXT("I01", "Stand", "离开柜台") : NSLOCTEXT("I01", "Sign", "签出");
    }
    const bool bBusy = bRestarting || IsInteractionBusy();
    if (bPress) return Interaction->Press(bBusy, Modal, Prompt);
    Interaction->Refresh(bBusy, Modal, Prompt);
    return NAME_None;
}

void AWAInteractionLabPlayer::Use()
{
    const FName Id = Evaluate(true);
    if (Id.IsNone()) return;
    if (Id == InteractionLab::Lamp)
    {
        const bool bOn = !Lights[0]->IsVisible();
        for (const auto& Light : Lights) Light->SetVisibility(bOn);
        ++LampChanges;
        for (FWAInteractionTarget& Target : Interaction->Targets)
        {
            if (Target.Id == Id) Target.Prompt = FText::FromString(bOn ? TEXT("关闭台灯") : TEXT("打开台灯"));
        }
    }
    else if (Id == InteractionLab::Answer || Id == InteractionLab::Read ||
             Id == InteractionLab::Sign || Id == InteractionLab::Stand)
    {
        UseFocusedTarget();
    }
    UE_LOG(LogTemp, Display, TEXT("I01 accepted=%s lamp=%d"), *Id.ToString(), LampChanges);
}

void AWAInteractionLabPlayer::ReleaseUse()
{
    Interaction->Release();
}

void AWAInteractionLabPlayer::UpdateUI()
{
    Evaluate(false);
    using EState = EWAInteractionStatus;
    const FWAInteractionFocus& Focus = Interaction->Focus;
    const bool bClose = IsInspecting();
    FString Line, Cue;
    if (Focus.Status == EState::Ready)
    {
        Cue = FString::Printf(TEXT("E　%s"), *Focus.Prompt.ToString());
        if (bClose) Cue += TEXT("　　 Q　退开");
    }
    else if (Focus.Status == EState::Held) Line = TEXT("松开 E 后再操作");
    else if (Focus.Status == EState::Obstructed) Line = TEXT("视线被挡住了，移到窗口正面");
    else if (Focus.Status == EState::Unavailable)
    {
        if (Focus.Id == InteractionLab::Read)
            Line = GetStep() == EWAPrologueStep::Signed ? TEXT("已签出") : TEXT("先接听左侧的黑色电话");
        if (Focus.Id == InteractionLab::Answer)
            Line = GetStep() == EWAPrologueStep::Signed ? TEXT("已签出，试试右侧的绿色台灯") : TEXT("已接听，查看桌上的出勤簿");
    }
    else if (Focus.Status == EState::OutOfRange || Focus.Status == EState::NotFacing)
    {
        if (GetStep() == EWAPrologueStep::Call) Line = TEXT("走近前台，瞄准左侧的黑色电话");
        else if (GetStep() == EWAPrologueStep::Report) Line = TEXT("低头查看桌上的出勤簿");
        else Line = TEXT("签出完成，可反复开关绿色台灯");
    }
    ShowMessages(Line, Cue);
    if (!Guide) return;
    const bool bHide = bClose || Focus.Status == EState::Busy;
    Reticle->SetVisibility(bHide ? EVisibility::Collapsed : EVisibility::HitTestInvisible);
    FString Note;
    if (!bClose && Focus.Distance > 0 && Focus.Status != EState::NotFacing)
        Note = FString::Printf(TEXT("  ·  %.2f m"), Focus.Distance * .01f);
    const FString Header = FString::Printf(TEXT("I01   警局前台%s     |     台灯切换 %d 次     |     R  重置"), *Note, LampChanges);
    if (Header != LastStatus)
    {
        LastStatus = Header;
        Status->SetText(FText::FromString(Header));
    }
}

void AWAInteractionLabPlayer::EndPlay(const EEndPlayReason::Type Reason)
{
    if (UGameViewportClient* Screen = GetWorld()->GetGameViewport(); Screen && Guide)
        Screen->RemoveViewportWidgetContent(Guide.ToSharedRef());
    Guide.Reset();
    Reticle.Reset();
    Status.Reset();
    Super::EndPlay(Reason);
}
