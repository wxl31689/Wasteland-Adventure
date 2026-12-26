#include "RainNight/WAArrivalMode.h"
#include "Interaction/WAInteractionHand.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/InputComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Sound/SoundBase.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWaveProcedural.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Text/STextBlock.h"

namespace Arrival
{
    constexpr float Ring[] = { .69f, 1.07f, 1.33f };
    constexpr int32 Rate = 24000;
}

AWAArrivalMode::AWAArrivalMode()
{
    PrimaryActorTick.bCanEverTick = true;
    bPracticeEnabled = false;
}

void AWAArrivalMode::BeginPlay()
{
    Super::BeginPlay();
    Player = GetWorld()->GetFirstPlayerController();
    if (!Player.IsValid() || !Player->GetPawn()) return;
    InputComponent->BindKey(EKeys::E,IE_Pressed,this,&AWAArrivalMode::Interact);
    InputComponent->BindKey(EKeys::F,IE_Pressed,this,&AWAArrivalMode::ToggleLight);
    InputComponent->BindKey(EKeys::F,IE_Released,this,&AWAArrivalMode::ReleaseLight);
    InputComponent->BindKey(EKeys::E,IE_Released,this,&AWAArrivalMode::ReleaseInteract);
    InputComponent->BindKey(EKeys::J,IE_Pressed,this,&AWAArrivalMode::ToggleJournal);
    InputComponent->BindKey(EKeys::J,IE_Released,this,&AWAArrivalMode::ReleaseJournal);
    for (const FKey& Key : {EKeys::One, EKeys::Two, EKeys::Three})
    {
        InputComponent->BindKey(Key,IE_Pressed,this,&AWAArrivalMode::ChooseDirection);
        InputComponent->BindKey(Key,IE_Released,this,&AWAArrivalMode::ReleaseDirection);
    }
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (It->ActorHasTag(TEXT("ArrivalTray"))) { Tray = *It; Rest = It->GetActorLocation(); }
        if (It->ActorHasTag(TEXT("TreatmentDoor"))) { Door = *It; DoorStart = It->GetActorLocation(); }
        if (It->ActorHasTag(TEXT("HallStarter"))) HallLight = It->FindComponentByClass<UPointLightComponent>();
    }

    APawn* Pawn = Player->GetPawn();
    if (auto* Camera = Pawn->FindComponentByClass<UCameraComponent>())
    {
        Light = NewObject<USpotLightComponent>(Pawn);
        Light->SetupAttachment(Camera);
        Light->SetRelativeLocation(FVector(12,10,-9));
        Light->SetIntensity(2300.f);
        Light->SetAttenuationRadius(1380.f);
        Light->SetInnerConeAngle(15);
        Light->SetOuterConeAngle(34);
        Light->SetLightColor(FLinearColor(1.f,.85f,.62f));
        Light->SetCastShadows(true);
        Light->SetVisibility(false);
        Light->RegisterComponent();
    }
    Sound = NewObject<USoundWaveProcedural>(this);
    Sound->SetSampleRate(Arrival::Rate);
    Sound->NumChannels = 2;
    Sound->Duration = INDEFINITELY_LOOPING_DURATION;
    Audio = NewObject<UAudioComponent>(this);
    Audio->bAllowSpatialization = false;
    Audio->bAutoActivate = false;
    Audio->RegisterComponent();
    Audio->SetSound(Sound);
    MixAudio(0.f);
    Audio->Play();
    Screen = GetWorld()->GetGameViewport();
    if (Screen.IsValid())
    {
        const FVector2D Shadow(1.5,1.5);
        SAssignNew(Overlay,SOverlay).Visibility(EVisibility::HitTestInvisible)
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,102)
        [SAssignNew(CaptionBox,SBorder)
            .BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
            .BorderBackgroundColor(FLinearColor(.006f,.009f,.008f,.78f))
            .Padding(FMargin(18,5)).Visibility(EVisibility::Collapsed)
            [SAssignNew(Caption,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",24))
                .Justification(ETextJustify::Center).ColorAndOpacity(FLinearColor(.94f,.91f,.81f)).ShadowOffset(Shadow)]]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,54)
        [SAssignNew(HintBox,SBorder)
            .BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
            .BorderBackgroundColor(FLinearColor(.006f,.009f,.008f,.78f))
            .Padding(FMargin(18,5)).Visibility(EVisibility::Collapsed)
            [SAssignNew(Hint,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",18))
                .ColorAndOpacity(FLinearColor(.85f,.65f,.38f)).ShadowOffset(Shadow)]];
        BuildJournal();
        Screen->AddViewportWidgetContent(Overlay.ToSharedRef(),15);
    }
    Player->SetControlRotation(FRotator(9.f,90.f,0.f));
    Advance(0);
}

void AWAArrivalMode::EndPlay(const EEndPlayReason::Type Reason)
{
    SetJournalOpen(false);
    Journal.Reset();
    Entries.Reset();
    Direction.Reset();
    if (Audio) Audio->Stop();
    if (Overlay && Screen.IsValid()) Screen->RemoveViewportWidgetContent(Overlay.ToSharedRef());
    Overlay.Reset();
    CaptionBox.Reset();
    Caption.Reset();
    HintBox.Reset();
    Hint.Reset();
    Super::EndPlay(Reason);
}

void AWAArrivalMode::Advance(int32 Next)
{
    if (Next == 3 || Next == 5) SetJournalOpen(false);
    Stage = Next;
    Age = 0;
    UE_LOG(LogTemp,Display,TEXT("ARRIVAL stage=%d tray=%s"),Stage,*GetNameSafe(Tray.Get()));
    if (Stage==2 && HallTime<0) HallTime=AudioTime;
    if (Stage==3) PlayLine(TEXT("OpeningCall"),.89f,1.02f);
    if (Stage != 5 || !Player.IsValid()) return;
    Player->SetIgnoreMoveInput(true);
    Player->SetIgnoreLookInput(true);
    if (IsFirstPerson() && Tray.IsValid() && Player->GetPawn())
    {
        const FVector Eye = Rest + FVector(17, 56, 48);
        TrayView = GetWorld()->SpawnActor<ACameraActor>(Eye, (Rest + FVector(0, 6, 1) - Eye).Rotation());
        if (TrayView.IsValid())
        {
            TrayView->GetCameraComponent()->SetConstraintAspectRatio(false);
            TrayView->GetCameraComponent()->SetFieldOfView(67);
            TrayHand = NewObject<UWAInteractionHand>(Player->GetPawn(), TEXT("TrayHand"));
            TrayHand->RegisterComponent();
            Player->SetViewTargetWithBlend(TrayView.Get(), .34f, VTBlend_Cubic);
            return;
        }
    }
    BeginFall();
}

void AWAArrivalMode::BeginFall()
{
    if (TrayHand)
    {
        TrayHand->Stow();
        TrayHand->DestroyComponent();
        TrayHand = nullptr;
    }
    Age = 0.f;
    QueueFallAudio();
    Player->HiddenActors.AddUnique(Player->GetPawn());
    if (Light) Light->SetVisibility(false);
    FallCamera = GetWorld()->SpawnActor<ACameraActor>(FVector(-4360,-432,152),FRotator(-23,-109,0));
    if (FallCamera.IsValid()) Player->SetViewTargetWithBlend(FallCamera.Get(),.24f);
}

bool AWAArrivalMode::InReach() const
{
    if (!Player.IsValid() || !Player->GetPawn()) return false;
    const FVector P = Player->GetPawn()->GetActorLocation();
    if (FMath::Abs(P.Z-92)>90.) return false;
    if (Stage<=1 && !Observations.Contains(EWAArrivalClue::Seal)) return P.Y < -6100 && P.Y > -6500 && FMath::Abs(P.X)<330;
    if (Stage==2) return FMath::Abs(P.X+4360)<183 && P.Y<97 && P.Y>-240;
    if (Stage==4 && Tray.IsValid() && P.Y < -347 && P.Y > -760)
    {
        const FVector ToTray=Rest-P;
        const FVector Facing=Player->GetControlRotation().Vector().GetSafeNormal2D();
        return ToTray.SizeSquared2D()<FMath::Square(280.) &&
               FVector::DotProduct(Facing,ToTray.GetSafeNormal2D())>.45;
    }
    return false;
}

void AWAArrivalMode::Interact()
{
    if (bInteractHeld) return;
    bInteractHeld=true;
    if (bJournalOpen) return;
    if (Stage==6) { UGameplayStatics::OpenLevel(this,TEXT("/Game/Maps/Asylum/L_Asylum_Arrival_01")); return; }
    if (!InReach())
    {
        ExaminePrint();
        return;
    }
    if (Stage<=1)
    {
        RecordClue(EWAArrivalClue::Seal);
        SealTime=AudioTime;
        if (Stage==0) Advance(1);
        UE_LOG(LogTemp,Display,TEXT("ARRIVAL seal examined"));
        return;
    }
    Advance(Stage+1);
}

void AWAArrivalMode::ToggleLight()
{
    if (!Light || Stage>=5 || bLightHeld) return;
    bLightHeld=true;
    if (bJournalOpen) return;
    FocusedPrint=EWAArrivalClue::None;
    FocusSeconds=0.f;
    SwitchTime=AudioTime;
    Light->ToggleVisibility();
    UE_LOG(LogTemp,Display,TEXT("ARRIVAL flashlight=%d stage=%d t=%.3f"),
        Light->IsVisible(),Stage,GetWorld()->GetTimeSeconds());
}

void AWAArrivalMode::SetCaption(const FString& Voice, const FString& Action)
{
    if (Caption && Caption->GetText().ToString()!=Voice)
    {
        Caption->SetText(FText::FromString(Voice));
        CaptionBox->SetVisibility(Voice.IsEmpty()?EVisibility::Collapsed:EVisibility::HitTestInvisible);
    }
    if (Hint && Hint->GetText().ToString()!=Action)
    {
        Hint->SetText(FText::FromString(Action));
        HintBox->SetVisibility(Action.IsEmpty()?EVisibility::Collapsed:EVisibility::HitTestInvisible);
    }
}

void AWAArrivalMode::PlayLine(FName Tag, float Volume, float Pitch)
{
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (!It->ActorHasTag(Tag)) continue;
        auto* Source = It->FindComponentByClass<UAudioComponent>();
        if (!Source || !Source->GetSound()) break;
        UGameplayStatics::PlaySound2D(this,Source->GetSound(),Volume,Pitch);
        UE_LOG(LogTemp,Display,TEXT("ARRIVAL voice=%s t=%.2f"),*Tag.ToString(),StoryTime);
        return;
    }
    UE_LOG(LogTemp,Warning,TEXT("Missing opening line %s"),*Tag.ToString());
}

void AWAArrivalMode::UpdateRoute(const FVector& P, float Dt)
{
    StoryTime+=Dt;
    if (!bReport && StoryTime>=1.7f)
    {
        bReport=true;
        PlayLine(TEXT("OpeningReport"),.71f,1.01f);
    }
    if (Stage==0 && P.Y>-6100) Advance(1);
    if (Stage==1 && !bAtBanyan && P.SizeSquared2D()<FMath::Square(1390.))
    {
        bAtBanyan=true;
        TreeTime=AudioTime;
        UE_LOG(LogTemp,Display,TEXT("ARRIVAL banyan at %s"),*P.ToString());
    }
    if (Stage==1 && P.X < -2390 && FMath::Abs(P.Y)<920) Advance(2);
    if (Stage==3)
    {
        if (!bReply && Age>=3.72f)
        {
            bReply=true;
            RecordClue(EWAArrivalClue::DoorReply);
            PlayLine(TEXT("OpeningAnswer"),.67f,.84f);
        }
        if (Age>=4.84f)
        {
            if (SlideTime<0) SlideTime=AudioTime;
            const float U=FMath::SmoothStep(4.84f,6.48f,Age);
            if (Door.IsValid()) Door->SetActorLocation(DoorStart+FVector(204*U,0,0));
            if (Age>=6.49f) Advance(4);
        }
    }

    const float SinceTree=AudioTime-TreeTime;
    const bool Hush=TreeTime>=0 && SinceTree<3.3f;
    Wind=FMath::FInterpTo(Wind,(Hush || Stage==3) ? .055f : 1.f,Dt,4.5f);
    Outside=FMath::FInterpTo(Outside,P.X < -2390 ? .045f : 1.f,Dt,2.f);
    if (HallLight.IsValid() && HallTime>=0)
    {
        const float A=AudioTime-HallTime;
        const bool Flicker=(A>.46f && A<.57f) || (A>.72f && A<.81f);
        HallPower=Stage>=5 ? 0.f : Flicker ? .04f : Stage==3 ? .16f : .92f+.055f*FMath::Sin(15*A);
        HallLight->SetIntensity(780.f*HallPower);
    }
}

void AWAArrivalMode::Tick(float Dt)
{
    Super::Tick(Dt);
    if (!Player.IsValid() || !Player->GetPawn()) return;
    Age+=Dt;
    const FVector P = Player->GetPawn()->GetActorLocation();
    UpdateRoute(P,Dt);
    FString Line, Cue;
    const float SinceTree=AudioTime-TreeTime;
    if (Stage<=1 && StoryTime<7.45f)
    {
        if (StoryTime<1.7f) Line=TEXT("第一章　　傍晚到院");
        else if (StoryTime<4.55f) Line=TEXT("工務員　「封條被人動過。」");
        else Line=TEXT("「樓裡，有人喊救命。」");
    }
    switch (Stage)
    {
    case 0:
        Cue=InReach()? TEXT("E　查看撕開的封條") : TEXT("民國七十三年　　榕埔療養院　　　F　手電筒　　J　手記");
        break;
    case 1:
        if (InReach()) Cue=TEXT("E　查看撕開的封條");
        else if (SealTime>=0 && AudioTime-SealTime<3.6f) Cue=TEXT("封存十五年，紙的斷口卻是新的。　J　手記");
        else if (P.Y<-6100) Cue=TEXT("走進院門");
        else if (bAtBanyan && SinceTree<3.3f) Cue=TEXT("〔榕樹後又響了兩步〕");
        else if (P.Y<-1500) Cue=TEXT("沿濕鞋印走向榕樹　　F　用手電筒低照鞋印");
        else if (bWestDeduced) Cue=TEXT("鞋印轉向西翼　　穿過門診部");
        else if (bAtBanyan && SinceTree<15.f)
            Cue=Observations.Contains(EWAArrivalClue::CourtyardTurn)
                ? TEXT("J　翻開手記，辨認鞋印的去向") : TEXT("樹池旁的泥印轉了彎　　F　低照鞋印");
        else Cue=TEXT("循鞋印前往西翼　　門診部");
        if (Line.IsEmpty() && Age<11.f && !bAtBanyan && P.Y>-6080)
            Line=TEXT("明川　「泥還沒乾。有人剛走過去。」");
        break;
    case 2:
        if (P.X>-2390 || FMath::Abs(P.Y)>920) Cue=TEXT("回到西翼　　門診部");
        else if (InReach()) Cue=TEXT("E　向門裡喊話");
        else if (P.X>-3370) Cue=TEXT("西翼　　穿過候診區");
        else Cue=TEXT("尋找「舊處置室」門牌");
        if (Age<2.8f) Line=TEXT("〔日光燈嗡嗡作響〕");
        else if (InReach()) Line=TEXT("鞋印在這裡斷了。");
        break;
    case 3:
        if (Age<3.25f) Line=TEXT("明川　「我是派出所的。裡面有人嗎？」");
        else if (Age>=3.72f && Age<5.22f) Line=TEXT("「有。」");
        break;
    case 4:
        if (InReach()) Cue=TEXT("E　俯身查看金屬盤");
        else if (P.Y<-300 && P.X<-3380 && P.X>-5080) Cue=TEXT("查看百葉窗下的金屬盤");
        else Cue=TEXT("進入舊處置室");
        break;
    case 5:
    {
        if (TrayHand)
        {
            if (!IsFirstPerson() || Age >= .73f || !Tray.IsValid()) BeginFall();
            else
            {
                if (Age > .21f)
                {
                    const FVector Lip = Tray->GetActorLocation() + FVector(4, 14.8, 2.58);
                    TrayHand->Reach(TEXT("Paper"), Lip, FRotator(-12, -129, 1), FVector(16.4, -3.4, -2.8),
                        FMath::SmoothStep(.21f, .55f, Age), FMath::SmoothStep(.24f, .51f, Age),
                        FMath::SmoothStep(.62f, .73f, Age), FVector(42, 29, 4));
                }
                break;
            }
        }
        if (Age<.62f) Line=TEXT("〔身後一聲悶響〕");
        const float A=FMath::Clamp((Age-.15f)/.65f,0.f,1.f);
        if (FallCamera.IsValid()) FallCamera->SetActorLocationAndRotation(
            FVector(-4360,-432-50*A,152-131*A*A),FRotator(-23+9*A,-109-26*A,45*A*A));
        while (Impacts<3 && Age>=Arrival::Ring[Impacts])
        {
            ++Impacts;
            UE_LOG(LogTemp,Display,TEXT("ARRIVAL metal=%d"),Impacts);
        }
        if (Tray.IsValid())
        {
            const float T=FMath::Clamp((Age-.25f)/.44f,0.f,1.f);
            const float B=Impacts==1 ? .38f : .26f;
            const float U=Impacts>0 && Impacts<3 ? FMath::Clamp((Age-Arrival::Ring[Impacts-1])/B,0.f,1.f):0.f;
            const float Bounce=4*U*(1-U);
            Tray->SetActorLocationAndRotation(Rest+FVector(39*T,39*FMath::SmoothStep(.09f,.25f,Age)+44*T+26*FMath::Clamp(Age-.69f,0.f,.65f),
                (3-Rest.Z)*T*T + (Impacts==1?17:8)*Bounce),FRotator(12*Bounce,44*T,18*FMath::Sin(T*PI)));
        }
        if (Player->PlayerCameraManager) Player->PlayerCameraManager->SetManualCameraFade(FMath::Clamp((Age-1.38f)*2.8f,0.f,1.f),FLinearColor::Black,false);
        if (Age>3.5f) Advance(6);
        break;
    }
    case 6:
        if (Age<.75f) break;
        Line=TEXT("榕埔派出所　　出勤簿\n周明川　　　回報時間　＿＿：＿＿");
        Cue=TEXT("第一章　完　　　J　回看手記　　　E　重返院門");
        break;
    }
    UpdateInvestigation(Dt,Cue);
    SetCaption(Line,Cue);
    MixAudio(Dt);
}

void AWAArrivalMode::QueueFallAudio()
{
    if (!Sound || !Audio) return;
    // Queue the whole beat before the camera moves. A slow render frame must
    // never insert silence between the three resonances.
    TArray<int16> Samples;
    Samples.Reserve(Arrival::Rate*4);
    float Filter=0.f;
    for (int32 I=0; I<Arrival::Rate*2; ++I)
    {
        const float T=static_cast<float>(I)/Arrival::Rate;
        Filter+=.055f*(Weather.FRandRange(-1.f,1.f)-Filter);
        float X=.6f*FMath::Exp(-T*10.f)*(FMath::Sin(350*T)+Filter);
        for (int32 J=0; J<3; ++J)
        {
            const float S=T-Arrival::Ring[J];
            if (S<0.f) break;
            const float Amplitude=.255f-.041f*J;
            X+=Amplitude*FMath::Exp(-S*8.f)*(FMath::Sin(3971*S)+
                .65f*FMath::Sin(8781*S)+.5f*FMath::Sin(15412*S));
        }
        X*=1.f-FMath::SmoothStep(1.68f,1.85f,T);
        const int16 Center=static_cast<int16>(FMath::Clamp(X,-1.f,1.f)*28000.f);
        Samples.Add(Center);
        Samples.Add(Center);
    }
    Sound->ResetAudio();
    Sound->QueueAudio(reinterpret_cast<const uint8*>(Samples.GetData()),Samples.Num()*sizeof(int16));
    if (!Audio->IsPlaying()) Audio->Play();
}

void AWAArrivalMode::MixAudio(float Dt)
{
    if (Stage==6 && Audio && Audio->IsPlaying()) Audio->Stop();
    if (Stage>=5 || !Sound || !Player.IsValid() || !Player->GetPawn()) return;
    const FVector Pos=Player->GetPawn()->GetActorLocation();
    const bool bInHall=Pos.X<-2390 && FMath::Abs(Pos.Y)<920;
    Foot+=Player->GetPawn()->GetVelocity().Size2D()*Dt;
    if (Foot>143 && Stage<5) { FootAge=0; Foot=0; }
    for (int32 Batch=0; Batch<2 && Sound->GetAvailableAudioByteCount()<9600; ++Batch)
    {
        TArray<int16> Buffer;
        Buffer.Reserve(2400);
        for (int32 I=0; I<1200; ++I)
        {
            const float N=Weather.FRandRange(-1.f,1.f);
            Low+=.055f*(N-Low);
            // Two independent, slowly beating gusts and a diffuse canopy above the path.
            const float Gust=.72f+.24f*FMath::Sin(.81f*AudioTime)+.16f*FMath::Sin(2.04f*AudioTime);
            Breeze+=.024f*(Weather.FRandRange(-1.f,1.f)-Breeze);
            float X=(.19f*Low+.012f*N)*(.22f+Outside)*Gust+.015f*FMath::Sin(AudioTime*282.f);
            float Side=.15f*Breeze*Outside*Gust;
            if (AudioTime>=NextDrop)
            {
                DropStart=AudioTime;
                DropPitch=Weather.FRandRange(3450.f,7210.f);
                DropPan=Weather.FRandRange(-.78f,.78f);
                NextDrop+=Weather.FRand()<.23f ? Weather.FRandRange(.21f,.42f) : Weather.FRandRange(.84f,2.73f);
            }
            const float T=AudioTime-DropStart;
            if (T<.53f)
            {
                const float Tap=FMath::Sin(T*(DropPitch+9200.f*T))+.32f*FMath::Sin(T*DropPitch*1.73f);
                const float Drop=(.097f*Tap*FMath::Exp(-T*24.f)+.068f*N*FMath::Exp(-T*121.f)
                    +.012f*FMath::Sin(T*DropPitch*.64f)*FMath::Exp(-T*10.f))*(.52f+.48f*Outside);
                X+=Drop;
                Side+=Drop*DropPan;
            }
            Side*=Wind;
            X+=(Low+.18f*N)*.75f*FMath::Exp(-FootAge*20.f);
            // Sample clock keeps the delays intact across render stalls.
            X*=Wind;
            const auto Pulse=[&](float Start,float Decay)
            {
                const float S=AudioTime-Start;
                return Start>=0 && S>=0 && S<1.7f ? FMath::Exp(-Decay*S) : 0.f;
            };
            X+=.15f*N*Pulse(SwitchTime,145.f);
            X+=.21f*(Low+.22f*N)*Pulse(SealTime,8.f);
            if (TreeTime>=0)
            {
                const float Steps=Pulse(TreeTime+.96f,13.f)+.77f*Pulse(TreeTime+1.61f,15.f);
                X+=Steps*(.54f*Low+.10f*N+.073f*FMath::Sin(470*AudioTime));
            }
            if (HallTime>=0 && bInHall)
            {
                X+=.018f*HallPower*(FMath::Sin(754*AudioTime)+.46f*FMath::Sin(1508*AudioTime));
                X+=.22f*N*(Pulse(HallTime+.55f,67)+Pulse(HallTime+.8f,82));
            }
            if (SlideTime>=0)
            {
                const float S=AudioTime-SlideTime;
                if (S<1.64f)
                    X+=FMath::Sin(S*1.915f)*(.34f*Low+.028f*FMath::Sin(2284*S+16*FMath::Sin(19*S)));
                X+=.44f*Low*Pulse(SlideTime+1.64f,22.f);
            }
            Buffer.Add(static_cast<int16>(FMath::Clamp(X-Side,-1.f,1.f)*28000.f));
            Buffer.Add(static_cast<int16>(FMath::Clamp(X+Side,-1.f,1.f)*28000.f));
            FootAge+=1.f/Arrival::Rate;
            AudioTime=static_cast<float>(++AudioSamples)/Arrival::Rate;
        }
        Sound->QueueAudio(reinterpret_cast<const uint8*>(Buffer.GetData()),Buffer.Num()*sizeof(int16));
    }
}
