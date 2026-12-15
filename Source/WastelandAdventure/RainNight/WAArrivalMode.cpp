#include "RainNight/WAArrivalMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/InputComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWaveProcedural.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SOverlay.h"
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
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
        if (It->ActorHasTag(TEXT("ArrivalTray"))) { Tray = *It; Rest = It->GetActorLocation(); break; }

    APawn* Pawn = Player->GetPawn();
    if (auto* Camera = Pawn->FindComponentByClass<UCameraComponent>())
    {
        Light = NewObject<USpotLightComponent>(Pawn);
        Light->SetupAttachment(Camera);
        Light->SetRelativeLocation(FVector(12,10,-9));
        Light->SetIntensity(3700.f);
        Light->SetAttenuationRadius(1380.f);
        Light->SetInnerConeAngle(11);
        Light->SetOuterConeAngle(34);
        Light->SetLightColor(FLinearColor(1.f,.85f,.62f));
        Light->SetCastShadows(true);
        Light->SetVisibility(false);
        Light->RegisterComponent();
    }
    Sound = NewObject<USoundWaveProcedural>(this);
    Sound->SetSampleRate(Arrival::Rate);
    Sound->NumChannels = 1;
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
        [SAssignNew(Caption,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",19))
            .Justification(ETextJustify::Center).ColorAndOpacity(FLinearColor(.94f,.91f,.81f)).ShadowOffset(Shadow)]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,54)
        [SAssignNew(Hint,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",14))
            .ColorAndOpacity(FLinearColor(.85f,.65f,.38f)).ShadowOffset(Shadow)];
        Screen->AddViewportWidgetContent(Overlay.ToSharedRef(),15);
    }
    Player->SetControlRotation(FRotator(9.f,90.f,0.f));
    Advance(0);
}

void AWAArrivalMode::EndPlay(const EEndPlayReason::Type Reason)
{
    if (Audio) Audio->Stop();
    if (Overlay && Screen.IsValid()) Screen->RemoveViewportWidgetContent(Overlay.ToSharedRef());
    Overlay.Reset();
    Caption.Reset();
    Hint.Reset();
    Super::EndPlay(Reason);
}

void AWAArrivalMode::Advance(int32 Next)
{
    Stage = Next;
    Age = 0;
    UE_LOG(LogTemp,Display,TEXT("ARRIVAL stage=%d tray=%s"),Stage,*GetNameSafe(Tray.Get()));
    if (Stage != 5 || !Player.IsValid()) return;
    FallStartAudio = AudioTime;
    Player->HiddenActors.AddUnique(Player->GetPawn());
    Player->SetIgnoreMoveInput(true);
    Player->SetIgnoreLookInput(true);
    if (Light) Light->SetVisibility(false);
    FallCamera = GetWorld()->SpawnActor<ACameraActor>(FVector(-4360,-432,152),FRotator(-23,-109,0));
    if (FallCamera.IsValid()) Player->SetViewTargetWithBlend(FallCamera.Get(),.24f);
}

bool AWAArrivalMode::InReach() const
{
    if (!Player.IsValid() || !Player->GetPawn()) return false;
    const FVector P = Player->GetPawn()->GetActorLocation();
    if (FMath::Abs(P.Z-92)>90.) return false;
    if (Stage==0) return P.Y < -6100 && P.Y > -6500 && FMath::Abs(P.X)<330;
    if (Stage==2) return FMath::Abs(P.X+4360)<183 && P.Y<126 && P.Y>-520;
    if (Stage==4) return P.Y < -347 && P.Y > -763 && FMath::Abs(P.X+4459)<215;
    return false;
}

void AWAArrivalMode::Interact()
{
    if (bInteractHeld) return;
    bInteractHeld=true;
    if (Stage==6) { UGameplayStatics::OpenLevel(this,TEXT("/Game/Maps/Asylum/L_Asylum_Arrival_01")); return; }
    if (!InReach()) return;
    if (Stage==0) bReadSeal=true;
    Advance(Stage+1);
}

void AWAArrivalMode::ToggleLight()
{
    if (!Light || Stage>=5 || bLightHeld) return;
    bLightHeld=true;
    Light->ToggleVisibility();
    UE_LOG(LogTemp,Display,TEXT("ARRIVAL flashlight=%d stage=%d t=%.3f"),
        Light->IsVisible(),Stage,GetWorld()->GetTimeSeconds());
}

void AWAArrivalMode::SetCaption(const FString& Voice, const FString& Action)
{
    if (Caption && Caption->GetText().ToString()!=Voice) Caption->SetText(FText::FromString(Voice));
    if (Hint && Hint->GetText().ToString()!=Action) Hint->SetText(FText::FromString(Action));
}

void AWAArrivalMode::Tick(float Dt)
{
    Super::Tick(Dt);
    if (!Player.IsValid() || !Player->GetPawn()) return;
    Age+=Dt;
    const FVector P = Player->GetPawn()->GetActorLocation();
    Outside=FMath::FInterpTo(Outside,P.X < -2390 ? .09f : 1.f,Dt,2.f);
    if (Stage==0 && P.Y>-6100) Advance(1);
    if (Stage==1 && P.X < -2390 && FMath::Abs(P.Y)<920) Advance(2);
    if (Stage==3 && Age>=4.6f) Advance(4);
    FString Line, Cue;
    switch (Stage)
    {
    case 0:
        if (Age<4.8f) Line=TEXT("第一章　　傍晚到院");
        else if (Age<11.f) Line=TEXT("工務員　「封條被人動過。我聽見樓裡有人喊救命。」");
        Cue=InReach()? TEXT("E　查看斷裂的封條") : TEXT("民國七十三年　　榕埔療養院　　　　F　手電筒");
        break;
    case 1:
        if (bReadSeal && Age<3.2f) Line=TEXT("封存十五年，斷口卻是新的。");
        else if (Age<7.f) Line=TEXT("明川　「泥還沒乾。有人剛走過去。」");
        if (P.Y>-3400 && P.X>-2350) Cue=TEXT("沿鞋印前往西翼門診");
        break;
    case 2:
        if (Age<3.3f) Line=TEXT("鞋印在門前停了。");
        Cue=InReach()? TEXT("E　向門裡喊話") : TEXT("西翼　　舊處置室門口");
        break;
    case 3:
        if (Age<2.55f) Line=TEXT("明川　「我是派出所的。裡面有人嗎？」");
        else if (Age>3.25f) Line=TEXT("「有。」");
        break;
    case 4:
        Cue=InReach()? TEXT("E　俯身查看金屬盤") : TEXT("進入舊處置室");
        break;
    case 5:
    {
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
            Tray->SetActorLocationAndRotation(Rest+FVector(39*T,83*T+26*FMath::Clamp(Age-.69f,0.f,.65f),
                (3-Rest.Z)*T*T + (Impacts==1?17:8)*Bounce),FRotator(12*Bounce,44*T,18*FMath::Sin(T*PI)));
        }
        if (Player->PlayerCameraManager) Player->PlayerCameraManager->SetManualCameraFade(FMath::Clamp((Age-1.38f)*2.8f,0.f,1.f),FLinearColor::Black,false);
        if (Age>3.5f) Advance(6);
        break;
    }
    case 6:
        Line=TEXT("榕埔派出所　　出勤簿\n周明川　　　回報時間　＿＿：＿＿");
        Cue=TEXT("第一章　完　　　　E　重返院門");
        break;
    }
    SetCaption(Line,Cue);
    MixAudio(Dt);
}

void AWAArrivalMode::MixAudio(float Dt)
{
    if (!Sound || !Player.IsValid() || !Player->GetPawn()) return;
    Foot+=Player->GetPawn()->GetVelocity().Size2D()*Dt;
    if (Foot>143 && Stage<5) { FootAge=0; Foot=0; }
    for (int32 Batch=0; Batch<2 && Sound->GetAvailableAudioByteCount()<4800; ++Batch)
    {
        TArray<int16> Buffer;
        Buffer.Reserve(1200);
        for (int32 I=0; I<1200; ++I)
        {
            const float T=AudioTime-FallStartAudio;
            const float N=Weather.FRandRange(-1.f,1.f);
            Low+=.055f*(N-Low);
            const float Drip=FMath::Fmod(AudioTime,2.31f);
            float X=.16f*Low*(.3f+Outside)+.016f*N*Outside+.023f*FMath::Sin(AudioTime*282.f);
            X+=.059f*FMath::Exp(-Drip*25.f)*FMath::Sin(Drip*(5150+12000*Drip));
            X+=(Low+.18f*N)*.75f*FMath::Exp(-FootAge*20.f);
            if (Stage==5)
            {
                X+=.6f*FMath::Exp(-T*10.f)*(FMath::Sin(350*T)+Low);
                for (const float Hit : Arrival::Ring)
                {
                    const float S=T-Hit;
                    if (S>=0.f) X+=.21f*FMath::Exp(-S*8.f)*(FMath::Sin(3971*S)+.65f*FMath::Sin(8781*S)+.5f*FMath::Sin(15412*S));
                }
            }
            Buffer.Add(static_cast<int16>(FMath::Clamp(X,-1.f,1.f)*28000.f));
            FootAge+=1.f/Arrival::Rate;
            AudioTime+=1.f/Arrival::Rate;
        }
        Sound->QueueAudio(reinterpret_cast<const uint8*>(Buffer.GetData()),Buffer.Num()*sizeof(int16));
    }
}
