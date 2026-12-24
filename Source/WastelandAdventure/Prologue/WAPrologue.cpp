#include "Prologue/WAPrologue.h"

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
    Minimum(TEXT("r.ShadowQuality"), 3);
    Minimum(TEXT("r.Shadow.MaxResolution"), 1024);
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
    Door = Find(TEXT("PR03_Door"));
    CloseUp = Cast<ACameraActor>(Find(TEXT("PR03_CloseUp")));
    if (bHome)
    {
        Table = Find(TEXT("PR03_Table"));
        Cup = Find(TEXT("PR03_Cup"));
        Slip = Find(TEXT("PR03_Slip"));
        if (Cup.IsValid()) CupRest = Cup->GetActorLocation();
        if (Slip.IsValid()) SlipRest = Slip->GetActorLocation();
    }
    else
    {
        Ledger = Find(TEXT("PR03_Ledger"));
        Phone = Find(TEXT("PR03_Phone"));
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
    if (bInspecting && LockTime <= 0.f && !bTravelling) SetInspect(false);
}

void AWAProloguePlayer::Sign()
{
    if (!Ledger.IsValid() || Ink) return;
    // The fifth line of the right-hand page. Ink lives only in this play world.
    const FTransform Base = Ledger->GetActorTransform();
    const FVector Top = Base.GetLocation() + FRotator(0, 4, 0).RotateVector(FVector(1.45, 14.55, 2.22));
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
    LockTime = .7f;
}

void AWAProloguePlayer::Use()
{
    if (bHeld) return;
    bHeld = true;
    if (bTravelling || LockTime > 0.f) return;
    if (bInspecting)
    {
        if (Step == EWAPrologueStep::Breakfast)
        {
            SetStep(EWAPrologueStep::Eighth);
            LockTime = .8f;
        }
        else if (Step == EWAPrologueStep::Eighth)
        {
            bHasSlip = true;
            SetStep(EWAPrologueStep::Packed);
            LockTime = .8f;
        }
        else if (Step == EWAPrologueStep::Report) Sign();
        else Back();
        return;
    }
    if (!At(TargetActor(), ReadyToLeave() ? 158. : 190.)) return;
    if (ReadyToLeave())
    {
        bTravelling = true;
        LockTime = .55f;
        GetCharacterMovement()->StopMovementImmediately();
        if (auto* PC = Cast<APlayerController>(Controller))
            if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(0, 1, .48f, FLinearColor::Black, false, true);
    }
    else if (Step == EWAPrologueStep::Call)
    {
        SetStep(EWAPrologueStep::Report);
        LockTime = .65f;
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

void AWAProloguePlayer::AnimateProps()
{
    if (!bHome || !Slip.IsValid() || !Cup.IsValid()) return;
    if (bPresented && Step == EWAPrologueStep::Breakfast && InspectTime < 1.3f && !Slip->GetActorLocation().Equals(SlipRest, .001))
    {
        const double T = FMath::SmoothStep(.22, .86, double(InspectTime));
        Slip->SetActorLocation(SlipRest + FVector(17, -15, .12) * (1. - T));
    }
    if (Step == EWAPrologueStep::Eighth && StepTime < 1.25f)
    {
        const double T = FMath::SmoothStep(.0, .65, double(StepTime));
        Cup->SetActorLocation(CupRest + FVector(0, -17*T, 1.1*FMath::Sin(PI*T)));
    }
    if (Step == EWAPrologueStep::Packed && !Slip->IsHidden())
    {
        const double T = FMath::SmoothStep(.0, .6, double(StepTime));
        Slip->SetActorLocation(SlipRest + FVector(-22*T, -5*T, 10*T));
        if (T >= 1.) Slip->SetActorHiddenInGame(true);
    }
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
    if (!bInspecting)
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
    if (LockTime > 0.f) Cue.Reset();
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
    if (Viewport.IsValid() && Overlay) Viewport->RemoveViewportWidgetContent(Overlay.ToSharedRef());
    Overlay.Reset();
    Super::EndPlay(Reason);
}
