#include "RainNight/WAArrivalMode.h"

#include "Components/SpotLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace ArrivalInvestigation
{
    using EClue = EWAArrivalClue;
    constexpr float FocusDelay = .35f;

    struct FPrint
    {
        FVector Point;
        EClue Clue;
    };

    // The sole meshes are merged, non-colliding batches. Reconstruct the centers
    // from ChapterOne.py::tracks, also used by Approach.py::trail outdoors.
    const TArray<FPrint>& Trail()
    {
        static const TArray<FPrint> Prints = []
        {
            const FVector2D Path[] = {
                {12,-6500}, {-74,-4870}, {-115,-3180}, {-189,-1830}, {-600,-848},
                {-1210,-311}, {-2180,-18}, {-2620,12}, {-3740,3}, {-4360,-91}
            };
            TArray<FPrint> Result;
            for (int32 Segment = 0; Segment < UE_ARRAY_COUNT(Path)-1; ++Segment)
            {
                const FVector2D Step = Path[Segment+1] - Path[Segment];
                const int32 Count = FMath::RoundToInt(Step.Size()/62.);
                const FVector2D Side = FVector2D(Step.Y,-Step.X).GetSafeNormal()*8.;
                for (int32 N = 0; N < Count; ++N)
                {
                    const FVector2D Center = Path[Segment] + Step*(double(N)/Count)
                        + (Result.Num()%2 ? -Side : Side);
                    const EClue Clue = Center.X < -2390 ? EClue::ClinicTrail :
                        Center.Y > -1450 ? EClue::CourtyardTurn : EClue::WetPrints;
                    Result.Add({FVector(Center,.79),Clue});
                }
            }
            return Result;
        }();
        return Prints;
    }

    const TCHAR* Note(EClue Clue)
    {
        switch (Clue)
        {
        case EClue::Seal:          return TEXT("院門　　封紙已經發黃，斷口卻還是白的。");
        case EClue::WetPrints:     return TEXT("前庭　　鞋跟壓出的泥還濕著，一直通往樹池。");
        case EClue::CourtyardTurn: return TEXT("中庭　　從院門往裡看，鞋尖沿樹池向右偏。");
        case EClue::ClinicTrail:   return TEXT("門診　　泥痕越來越淡，最後一枚朝向舊處置室。");
        case EClue::DoorReply:     return TEXT("門後　　我問有沒有人。裡面答了一個「有」。");
        default:                   return TEXT("");
        }
    }
}

EWAArrivalClue AWAArrivalMode::FindLitPrint() const
{
    using namespace ArrivalInvestigation;
    if (bJournalOpen || !Light || !Light->IsVisible() || !Player.IsValid() ||
        !Player->GetPawn() || Stage == 0 || Stage == 3 || Stage >= 5 || InReach())
        return EClue::None;

    const APawn* Pawn = Player->GetPawn();
    const FVector P = Pawn->GetActorLocation();
    if (P.Y <= -6100 || FMath::Abs(P.Z-92.) > 70.) return EClue::None;

    const FVector Origin = Light->GetComponentLocation();
    const FVector Beam = Light->GetForwardVector();
    if (Beam.Z > -.15) return EClue::None;

    // Use the central part of the beam. Bound reach from the player, not the
    // camera boom, so switching to third person cannot inspect a distant trail.
    double Best = FMath::Cos(FMath::DegreesToRadians(10.));
    const FPrint* Target = nullptr;
    for (const FPrint& Print : Trail())
    {
        if (Print.Point.Y < -6100 || FVector::DistSquared2D(P,Print.Point) > FMath::Square(325.)) continue;
        const double Alignment = FVector::DotProduct(Beam,(Print.Point-Origin).GetSafeNormal());
        if (Alignment > Best)
        {
            Best = Alignment;
            Target = &Print;
        }
    }
    if (!Target) return EClue::None;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(ArrivalPrint),false,Pawn);
    const FVector AboveSole = Target->Point + FVector(0,0,2);
    if (GetWorld()->LineTraceTestByChannel(Origin,AboveSole,ECC_Visibility,Query)) return EClue::None;
    return Target->Clue;
}

void AWAArrivalMode::RecordClue(EWAArrivalClue Clue)
{
    if (Clue == EWAArrivalClue::None || Observations.Contains(Clue)) return;
    Observations.Add(Clue);
    ReadUntil = 0.f;
    UE_LOG(LogTemp,Display,TEXT("ARRIVAL record=%s entries=%d"),
        *StaticEnum<EWAArrivalClue>()->GetNameStringByValue(int64(Clue)),Observations.Num());
}

void AWAArrivalMode::ExaminePrint()
{
    // Revalidate on the input frame, even if the previous prompt is still visible.
    if (FocusSeconds < ArrivalInvestigation::FocusDelay || FocusedPrint == EWAArrivalClue::None ||
        FocusedPrint != FindLitPrint() || Observations.Contains(FocusedPrint)) return;
    RecordClue(FocusedPrint);
    ReadUntil = StoryTime + 4.5f;
}

void AWAArrivalMode::UpdateInvestigation(float Dt, FString& Cue)
{
    using namespace ArrivalInvestigation;
    const EClue Current = FindLitPrint();
    if (Current != FocusedPrint || Current == EClue::None) FocusSeconds = 0.f;
    else FocusSeconds += Dt;
    FocusedPrint = Current;

    if (bJournalOpen)
    {
        Cue.Reset();
        return;
    }
    if (Stage == 0 || Stage == 3 || Stage >= 5 || InReach()) return;
    if (StoryTime < ReadUntil && !Observations.IsEmpty())
    {
        Cue = FString(Note(Observations.Last())) + TEXT("　　J　手記");
        return;
    }
    if (Current == EClue::None) return;
    if (Observations.Contains(Current))
    {
        if (Current == EClue::CourtyardTurn && !bWestDeduced)
            Cue = TEXT("J　翻開手記，辨認鞋印的去向");
        else Cue = TEXT("鞋印已記下　　J　回看手記");
    }
    else if (FocusSeconds < FocusDelay) Cue = TEXT("鞋印　　穩住光束…");
    else Cue = TEXT("E　查看鞋印");
}

void AWAArrivalMode::ToggleJournal()
{
    if (bJournalHeld) return;
    bJournalHeld = true;
    if (!Journal || Stage == 3 || Stage == 5 || (Stage == 6 && Age < .75f)) return;
    SetJournalOpen(!bJournalOpen);
}

void AWAArrivalMode::SetJournalOpen(bool bOpen)
{
    if (bJournalOpen == bOpen) return;
    bJournalOpen = bOpen;
    if (Player.IsValid())
    {
        // Balance just our own locks, including when reading after the fall.
        Player->SetIgnoreMoveInput(bOpen);
        Player->SetIgnoreLookInput(bOpen);
    }
    Journal->SetVisibility(bOpen ? EVisibility::HitTestInvisible : EVisibility::Collapsed);
    if (bOpen)
    {
        DirectionFeedback.Reset();
        RefreshJournal();
    }
    UE_LOG(LogTemp,Display,TEXT("ARRIVAL journal=%d entries=%d stage=%d"),bOpen,Observations.Num(),Stage);
}

void AWAArrivalMode::ChooseDirection(FKey Key)
{
    // A key held before the page opens must not answer the question.
    if (HeldDirections.Contains(Key)) return;
    HeldDirections.Add(Key);
    if (!bJournalOpen || bWestDeduced || !Observations.Contains(EWAArrivalClue::CourtyardTurn)) return;
    if (Key == EKeys::Three) bWestDeduced = true;
    else DirectionFeedback = Key == EKeys::One
        ? TEXT("東翼在左邊。再對照鞋尖，不要看鞋跟。")
        : TEXT("直走才是主樓。鞋印在樹池前已經轉了彎。");
    RefreshJournal();
    UE_LOG(LogTemp,Display,TEXT("ARRIVAL bearing=%s west=%d"),*Key.ToString(),bWestDeduced);
}

void AWAArrivalMode::RefreshJournal()
{
    FString Lines;
    for (EWAArrivalClue Clue : Observations)
    {
        if (!Lines.IsEmpty()) Lines += TEXT("\n");
        Lines += ArrivalInvestigation::Note(Clue);
    }
    if (Lines.IsEmpty()) Lines = TEXT("還沒有記錄。接近線索時按 E 查看。");
    Entries->SetText(FText::FromString(Lines));

    FString Detail;
    if (bWestDeduced) Detail = TEXT("去向已確認　／　西翼門診部\n進院後在樹池前右轉，沿著鞋印走。");
    else if (Observations.Contains(EWAArrivalClue::CourtyardTurn))
    {
        Detail = DirectionFeedback.IsEmpty() ? TEXT("站在院外面向院內，鞋印通往哪裡？") : DirectionFeedback;
        Detail += TEXT("\n1　左側東翼　　　　2　正前主樓　　　　3　右側西翼");
    }
    else Detail = TEXT("F　開啟手電筒　　低頭照穩濕鞋印，按 E 查看。\n留意鞋尖和鞋跟的方向。");
    Direction->SetText(FText::FromString(Detail));
}

void AWAArrivalMode::BuildJournal()
{
    const auto* Paper = FCoreStyle::Get().GetBrush("WhiteBrush");
    const FLinearColor Ink(.042f,.047f,.038f);
    const FLinearColor Rust(.23f,.061f,.023f);
    Overlay->AddSlot().Padding(18,14,18,146)
    [
        SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)
        [
            SAssignNew(Journal,SBorder).Visibility(EVisibility::Collapsed)
            .BorderImage(Paper).BorderBackgroundColor(FLinearColor(.72f,.65f,.49f,.98f)).Padding(0)
            [
                SNew(SBox).WidthOverride(650)
                [
                    SNew(SVerticalBox)
                    + SVerticalBox::Slot().AutoHeight().Padding(30,22,30,12)
                    [
                        SNew(SHorizontalBox)
                        + SHorizontalBox::Slot().FillWidth(1)
                        [SNew(STextBlock).Text(FText::FromString(TEXT("現場手記")))
                            .Font(FCoreStyle::GetDefaultFontStyle("Bold",25)).ColorAndOpacity(Ink)]
                        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
                        [SNew(STextBlock).Text(FText::FromString(TEXT("第一章　／　傍晚到院")))
                            .Font(FCoreStyle::GetDefaultFontStyle("Regular",15)).ColorAndOpacity(Rust)]
                    ]
                    + SVerticalBox::Slot().AutoHeight().Padding(30,0)
                    [SNew(SBox).HeightOverride(2)[SNew(SBorder).BorderImage(Paper).BorderBackgroundColor(Rust)]]
                    + SVerticalBox::Slot().AutoHeight().Padding(30,17)
                    [SNew(SBox).MinDesiredHeight(164)
                        [SAssignNew(Entries,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",18))
                            .LineHeightPercentage(1.32f).ColorAndOpacity(Ink).WrapTextAt(590)]]
                    + SVerticalBox::Slot().AutoHeight()
                    [SNew(SBorder).BorderImage(Paper).BorderBackgroundColor(FLinearColor(.54f,.47f,.33f))
                        .Padding(FMargin(30,12))
                        [SAssignNew(Direction,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",17))
                            .LineHeightPercentage(1.2f).ColorAndOpacity(Ink).WrapTextAt(590)]]
                    + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right).Padding(30,10,30,14)
                    [SNew(STextBlock).Text(FText::FromString(TEXT("J　合上手記")))
                        .Font(FCoreStyle::GetDefaultFontStyle("Bold",15)).ColorAndOpacity(Rust)]
                ]
            ]
        ]
    ];
}
