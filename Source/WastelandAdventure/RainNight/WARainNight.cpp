#include "RainNight/WARainNight.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/ConfigCacheIni.h"
#include "Sound/SoundWaveProcedural.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Text/STextBlock.h"

namespace RainNight
{
struct FCue
{
    const TCHAR* Name;
    const TCHAR* Voice;
    const TCHAR* Trace;
    FVector Start;
    float Yaw;
    FVector Focus;
    bool bCut;
};

static const FCue Scenes[] =
{
    {TEXT("序幕    明天是我生日     /     1984  榕埔"),
     TEXT("宜真　「你知道我要許什麼願嗎？」\n明川　「明早我陪妳去拿蛋糕。」"),
     TEXT("靠近圓桌，收起取貨單"), {-7130,0,-5906},0,{-6660,0,-5917},true},
    {TEXT("一    傍晚到院     /     16:40"),
     TEXT("「後門的封條被動過。那家療養院，已經關了十五年了。」"),
     TEXT("走到派出所的木櫃檯，簽出勤務"),{-7130,2100,-5906},0,{-6600,2100,-5913},true},
    {TEXT("一    雨停之後     /     17:56"),
     TEXT("地面有一排新鞋印。只有進去的，沒有出來的。"),
     TEXT("穿過鐵門，循鞋印走到左側第一扇門"),{182,25,98},0,{1400,-944,82},true},
    {TEXT("一    處置室"),
     TEXT("明川　「我是派出所的。裡面有人嗎？」\n門後　「有。」"),
     TEXT("進門右轉，沿長椅走到處置室，查看推車上的金屬盤"),{},0,{2610,-1767,111},false},
    {TEXT("二    凌晨三點的末班車     /     03:00"),
     TEXT("阿生　「走送餐窗那邊。不要讓他聽到盤子的聲音。」"),
     TEXT("繞過送餐車，讀取隔柵後的轉送單"),{8160,0,-6405},0,{9780,0,-6417},true},
    {TEXT("三    地圖上沒有的第七層     /     03:00"),
     TEXT("「十二人已送出。」　樓層牌到六為止。你又回到了第七層。"),
     TEXT("沿走廊向前，留意右邊第十二張椅子"),{8130,2500,-2906},0,{10142,2720,-2950},true},
    {TEXT("四    有人在替你關門"),
     TEXT("吳春枝　「同一個人，同一天。你看看他們改了哪個字。」"),
     TEXT("靠近護理站桌面，比對兩份紙"),{3890,-616,165},-37,{4470,-1034,153},true},
    {TEXT("五    白晝裡的巨影"),
     TEXT("手抄單寫著「本人要求停止」。表格寫著「本人在場」。\n院子裡有個人，在用你的聲音叫你。"),
     TEXT("從大門走下台階，回到老樹旁的長椅"),{3800,-100,169},180,{1590,517,67},true},
    {TEXT("六    夜班交接"),
     TEXT("廣播　「有人嗎？」\n另一端傳來自己的聲音。　「有。」"),
     TEXT("從左側繞過隔柵，到地下廣播台切斷回授"),{8160,-2400,-6405},0,{9820,-2400,-6410},true},
    {TEXT("七    等候室"),
     TEXT("阿生　「你女兒會告訴你，她許了什麼願嗎？」\n明川　「她說，說出來就不算了。」"),
     TEXT("到探視室窗邊，查看那張斜放的空椅"),{5110,897,165},38,{5517,1255,119},true},
    {TEXT("八    手術台上的人     /     04:56"),
     TEXT("「周警員，沈院長在二樓。你答應過會回來。」\n三聲金屬撞擊。這一次，聲音從腳邊傳來。"),
     TEXT("回看手術台，讀完被壓住的字條"),{2400,-1650,112},-90,{2400,-1922,116},true},
    {TEXT("八    值班室"),
     TEXT("兩張表格，十二個名字。司機的記錄只有八個字。\n「候至三時，無人上車。」"),
     TEXT("沿樓梯上二樓，左轉穿過值班室，讀取檔案桌上的卷宗"),{4500,-82,165},0,{6121,-1089,441},true},
    {TEXT("九    請本人回答     /     05:41"),
     TEXT("謝文生　「借我走到門口。到了就還你。你女兒今天生日。」"),
     TEXT("走到病床前。替周明川作答"),{5920,-956,165},-106,{5820,-1317,141},true},
    {TEXT("九    餐桌上多了一樣東西"),
     TEXT("蠟燭是八根。蛋糕卻已經拆了盒。\n你還沒有去取。"),
     TEXT("走近從未發生的生日早餐"),{-7130,0,-5906},0,{-6660,0,-5899},true},
    {TEXT("日出    05:49"),TEXT("窗外有人敲了三下。"),TEXT(""),{2380,-1643,112},-86,{},true},
    {TEXT("尾聲"),TEXT(""),TEXT(""),{},0,{},true}
};
constexpr int32 Last = UE_ARRAY_COUNT(Scenes)-1;
constexpr int32 Dawn = Last-1;
struct FEndingView
{
    FVector Start;
    FRotator Rotation;
};
static const FEndingView Epilogue[] = {
    {{-6820,0,-5906},{-19,0,0}},
    {{-6850,6090,-5906},{-17,0,0}},
    {{-6934,4079,-5906},{-18,-22,0}}
};
}

AWARainMode::AWARainMode()
{
    DefaultPawnClass = AWARainWitness::StaticClass();
    PlayerControllerClass = APlayerController::StaticClass();
}

namespace RainNight
{
// Scope to these offline maps. A tagged override can be removed at PIE shutdown.
static void SetClarity(bool bEnable, const UWorld* World)
{
    const FName Tag(TEXT("RainNight.Clarity"));
    const auto Set = [bEnable, Tag](const TCHAR* Name, const TCHAR* Value)
    {
        if (IConsoleVariable* Setting = IConsoleManager::Get().FindConsoleVariable(Name))
        {
            if (bEnable) Setting->Set(Value, ECVF_SetByCode, Tag);
            else Setting->Unset(ECVF_SetByCode, Tag);
        }
    };
#if WITH_EDITOR
    Set(TEXT("r.Editor.Viewport.OverridePIEScreenPercentage"), TEXT("0"));
#endif
    Set(TEXT("r.ScreenPercentage"), TEXT("100"));
    Set(TEXT("r.AntiAliasingMethod"), TEXT("2"));
    Set(TEXT("r.TemporalAA.Quality"), TEXT("2"));
    Set(TEXT("r.Tonemapper.Sharpen"), TEXT("0.4"));
    Set(TEXT("r.MaxAnisotropy"), TEXT("8"));
    Set(TEXT("r.Streaming.MipBias"), TEXT("0"));
    // The lowest texture preset requests only 30% of the on-screen texel density.
    // Keep the streaming budget and higher quality choices intact.
    const FString Map = World->GetMapName();
    if (Map.EndsWith(TEXT("L_PR02_MercerHome")) || Map.EndsWith(TEXT("L_PR02_CedarHollowPD"))
        || Map.EndsWith(TEXT("L_Asylum_Arrival_01")))
    {
        const TCHAR* Key = TEXT("r.Streaming.Boost");
        IConsoleVariable* Density = IConsoleManager::Get().FindConsoleVariable(Key);
        if (Density && (!bEnable || (Density->GetFloat() < 1.f
            && (Density->GetFlags() & ECVF_SetByMask) <= ECVF_SetByScalability)))
        {
            Set(Key, TEXT("1"));
        }
    }
}
}

void AWARainMode::BeginPlay()
{
    Super::BeginPlay();
    RainNight::SetClarity(true, GetWorld());
}

void AWARainMode::EndPlay(const EEndPlayReason::Type Reason)
{
    RainNight::SetClarity(false, GetWorld());
    Super::EndPlay(Reason);
}

AWACampusMode::AWACampusMode()
{
    static ConstructorHelpers::FClassFinder<APawn> CharacterBP(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"));
    static ConstructorHelpers::FClassFinder<APlayerController> ControllerBP(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController"));
    DefaultPawnClass = CharacterBP.Class;
    PlayerControllerClass = ControllerBP.Class;
}

void AWACampusMode::BeginPlay()
{
    Super::BeginPlay();
    if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
    {
        EnableInput(PC);
        InputComponent->BindKey(EKeys::V, IE_Pressed, this, &AWACampusMode::ToggleView);
        InputComponent->BindKey(EKeys::V, IE_Released, this, &AWACampusMode::ReleaseView);
        if (bPracticeEnabled) InputComponent->BindKey(EKeys::T, IE_Pressed, this, &AWACampusMode::ResetPractice);
        ApplyView();
    }
    if (!bPracticeEnabled) return;
    // The training class is optional on migration copies without the combat module.
    if (UClass* Target = FindObject<UClass>(nullptr, TEXT("/Script/WastelandAdventure.WATrainingTarget")))
    {
        Practice = GetWorld()->SpawnActor<AActor>(Target, FVector(0, 4630, 80), FRotator(0,90,0));
    }
}

void AWACampusMode::ResetPractice()
{
    if (Practice.IsValid())
    {
        if (UFunction* Reset = Practice->FindFunction(TEXT("ResetTarget")))
        {
            Practice->ProcessEvent(Reset, nullptr);
        }
    }
}

void AWACampusMode::RestartPlayer(AController* NewPlayer)
{
    Super::RestartPlayer(NewPlayer);
    if (ACharacter* Character = NewPlayer ? NewPlayer->GetCharacter() : nullptr)
    {
        if (USpringArmComponent* Arm = Character->FindComponentByClass<USpringArmComponent>())
        {
            OriginalArmLength = Arm->TargetArmLength;
            OriginalOffset = Arm->TargetOffset;
            bCameraLag = Arm->bEnableCameraLag;
            ApplyView();
        }
    }
}

void AWACampusMode::ToggleView()
{
    if (bViewHeld) return;
    bViewHeld = true;
    bFirstPerson = !bFirstPerson;
    ApplyView();
}

void AWACampusMode::ApplyView()
{
    APlayerController* PC = GetWorld()->GetFirstPlayerController();
    ACharacter* Character = PC ? PC->GetCharacter() : nullptr;
    if (!Character) return;
    if (USpringArmComponent* Arm = Character->FindComponentByClass<USpringArmComponent>())
    {
        Arm->TargetArmLength = bFirstPerson ? 0.f : OriginalArmLength;
        Arm->TargetOffset = bFirstPerson ? FVector(0,0,66) : OriginalOffset;
        Arm->bEnableCameraLag = !bFirstPerson && bCameraLag;
        Character->bUseControllerRotationYaw = bFirstPerson;
        Character->GetCharacterMovement()->bOrientRotationToMovement = !bFirstPerson;
        Character->GetMesh()->SetOwnerNoSee(bFirstPerson);
        Character->GetMesh()->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    }
}

AWARainWitness::AWARainWitness()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(32.f,89.f);
    Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("WitnessEye"));
    Eye->SetupAttachment(GetCapsuleComponent());
    Eye->SetRelativeLocation(FVector(0,0,73));
    Eye->SetFieldOfView(86.f);
    Eye->bUsePawnControlRotation = true;
    bUseControllerRotationYaw = true;
    GetCharacterMovement()->MaxWalkSpeed = 282;
    GetCharacterMovement()->MaxStepHeight = 36;
    GetCharacterMovement()->BrakingDecelerationWalking = 1900;
    Torch = CreateDefaultSubobject<USpotLightComponent>(TEXT("PocketTorch"));
    Torch->SetupAttachment(Eye);
    Torch->SetRelativeLocation(FVector(6,7,-7));
    Torch->SetInnerConeAngle(10);
    Torch->SetOuterConeAngle(27);
    Torch->SetAttenuationRadius(1300);
    Torch->SetLightColor(FLinearColor(1.f,.86f,.63f));
    Torch->SetCastShadows(true);
    Speaker = CreateDefaultSubobject<UAudioComponent>(TEXT("Rain"));
    Speaker->SetupAttachment(Eye);
    Speaker->bAutoActivate = false;
    Speaker->bAllowSpatialization = false;
}

void AWARainWitness::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    Input->BindKey(EKeys::Equals,IE_Pressed,this,&AWARainWitness::FasterLook);
    Input->BindKey(EKeys::Add,IE_Pressed,this,&AWARainWitness::FasterLook);
    Input->BindKey(EKeys::Hyphen,IE_Pressed,this,&AWARainWitness::SlowerLook);
    Input->BindKey(EKeys::Subtract,IE_Pressed,this,&AWARainWitness::SlowerLook);
    Input->BindKey(EKeys::Q,IE_Pressed,this,&AWARainWitness::CloseEvidence);
    Input->BindKey(EKeys::E,IE_Pressed,this,&AWARainWitness::Interact);
    Input->BindKey(EKeys::F,IE_Pressed,this,&AWARainWitness::ToggleLamp);
    Input->BindKey(EKeys::H,IE_Pressed,this,&AWARainWitness::Help);
    Input->BindKey(EKeys::One,IE_Pressed,this,&AWARainWitness::First);
    Input->BindKey(EKeys::Two,IE_Pressed,this,&AWARainWitness::Second);
    Input->BindKey(EKeys::Three,IE_Pressed,this,&AWARainWitness::Third);
    Input->BindKey(EKeys::R,IE_Pressed,this,&AWARainWitness::ResetStory);
}

void AWARainWitness::BeginPlay()
{
    Super::BeginPlay();
    GConfig->GetInt(TEXT("RainNight.Input"),TEXT("SensitivityPercent"),LookSensitivity,GGameUserSettingsIni);
    LookSensitivity=FMath::Clamp(LookSensitivity,10,300);
    Ambience = NewObject<USoundWaveProcedural>(this);
    Ambience->NumChannels = 1;
    Ambience->SetSampleRate(24000);
    Ambience->Duration = INDEFINITELY_LOOPING_DURATION;
    QueueSound();
    Speaker->SetSound(Ambience);
    Speaker->Play();
    Enter(0);
}

void AWARainWitness::EndPlay(const EEndPlayReason::Type Reason)
{
    if (Layer && Viewport.IsValid()) Viewport->RemoveViewportWidgetContent(Layer.ToSharedRef());
    Layer.Reset();
    Speaker->Stop();
    Super::EndPlay(Reason);
}

void AWARainWitness::QueueSound()
{
    // Filtered rain and drifting electrical hum. A struck tray rings three times.
    if (!Ambience || Ambience->GetAvailableAudioByteCount()>7200) return;
    TArray<int16> PCM;
    PCM.Reserve(2880);
    for (int32 I=0;I<2880;++I)
    {
        const float T = SoundTime;
        float V = .024f*FMath::Sin(345.58f*T)+.017f*FMath::Sin(349.23f*T);
        V += Noise.FRandRange(-.011f,.011f)*(.51f+.25f*FMath::Sin(1.8f*T));
        if (HitTime>=0)
        {
            for (int32 K=0;K<3;++K)
            {
                const float D=T-HitTime-.29f*K;
                if(D>=0 && D<1) V+=.14f*FMath::Exp(-7.f*D)*(FMath::Sin(4230.f*D)+.46f*FMath::Sin(7813.f*D));
            }
        }
        PCM.Add(int16(31000.f*V));
        SoundTime+=1.f/24000.f;
    }
    Ambience->QueueAudio(reinterpret_cast<const uint8*>(PCM.GetData()),PCM.Num()*sizeof(int16));
}

void AWARainWitness::AdjustLookSensitivity(int32 Change)
{
    LookSensitivity=FMath::Clamp(LookSensitivity+Change,10,300);
    GConfig->SetInt(TEXT("RainNight.Input"),TEXT("SensitivityPercent"),LookSensitivity,GGameUserSettingsIni);
    GConfig->Flush(false,GGameUserSettingsIni);
    SensitivityHintTime=2.f;
}

void AWARainWitness::ToggleLamp(){ bLamp=!bLamp; }

bool AWARainWitness::CanReach() const
{
    if (Beat>=RainNight::Dawn || NextBeat!=INDEX_NONE) return false;
    const FVector To=RainNight::Scenes[Beat].Focus-GetActorLocation();
    const float Radius=Beat==2?188.f:184.f;
    return FMath::Abs(To.Z)<120 && To.Size2D()<=Radius &&
        (To.Size2D()<65. || FVector::DotProduct(Eye->GetForwardVector().GetSafeNormal2D(),To.GetSafeNormal2D())>.36);
}

void AWARainWitness::ReadOrAnswer(int32 Answer)
{
    if(EvidencePage)
    {
        if(HandleEvidence(Answer)) return;
    }
    else
    {
        if(!CanReach()) return;
        if(Beat==6 || Beat==11)
        {
            if(Answer==0)
            {
                if(Beat==6) ShowEvidence(bComparedRecords ? 6 : 1);
                else if(bComparedRecords) ShowEvidence(4);
            }
            return;
        }
    }
    if(Beat==12)
    {
        if(Answer<1 || Answer>3) return;
        Ending=Answer;
    }
    else if(Answer!=0) return;
    if(Beat==3 || Beat==9) HitTime=SoundTime;
    NextBeat=Beat+1;
    TimeLeft=Beat==3?1.62f:.72f;
}

void AWARainWitness::CloseEvidence()
{
    EvidencePage=0;
    if(EvidenceCard) EvidenceCard->SetVisibility(EVisibility::Collapsed);
}

void AWARainWitness::ShowEvidence(int32 Page)
{
    static const TCHAR* Pages[] = {
        TEXT(""),
        TEXT("榕埔療養院　｜　夜班手抄單\n民國五十八年　　轉送編號 012\n\n02:47　謝文生敲了兩次床沿。\n　　　 我問他是否繼續，他搖頭。\n　　　 本人要求停止。\n\n值班護理員　吳春枝\n\n[ 2 ] 翻看院方表格　　 [ Q ] 放回"),
        TEXT("榕埔療養院　｜　轉送紀錄副本\n民國五十八年　　轉送編號 012\n\n02:47　謝文生。\n處置意見　本人在場。\n核閱　　　沈　　　　（紅印）\n\n[ 1 ] 回看手抄單　　 [ E ] 比對　　 [ Q ] 放回"),
        TEXT("明川的勤務筆記\n\n兩張紙的編號與時刻相同。\n抄表的人究竟改了哪一項？\n\n[ 1 ] 轉送編號　　 [ 2 ] 本人的意願\n[ Q ] 放回重讀"),
        TEXT("二樓值班室　｜　司機簽認欄\n\n03:00　候至三時，無人上車。\n\n夾頁　周明川手記\n012 號的護理原件寫著「本人要求停止」。\n院方寫了「本人在場」。在場，怎麼能算答應？\n\n[ E ] 合卷，回病房　　 [ Q ] 放回"),
        TEXT("明川將兩張紙對齊。\n\n兩份都是 012 號。換掉的字在下一行。\n\n[ 1 ] 重讀兩張紙　　 [ 2 ] 記下本人的意願\n[ Q ] 放回"),
        TEXT("勤務筆記　｜　已記下\n\n「本人要求停止」被抄成「本人在場」。\n明川將這兩句並排寫下，夾進勤務簿。\n\n[ E ] 收起筆記，回中庭　　 [ Q ] 留在護理站")
    };
    check(Page>0 && Page<UE_ARRAY_COUNT(Pages));
    GetCharacterMovement()->StopMovementImmediately();
    EvidencePage=Page;
    if(Page==1) ReadCopies|=1;
    if(Page==2) ReadCopies|=2;
    if(EvidenceText) EvidenceText->SetText(FText::FromString(Pages[Page]));
    if(EvidenceCard) EvidenceCard->SetVisibility(EVisibility::HitTestInvisible);
}

bool AWARainWitness::HandleEvidence(int32 Answer)
{
    // Return false only when the open document authorizes the normal chapter transition.
    switch(EvidencePage)
    {
    case 1:
        if(Answer==2) ShowEvidence(2);
        break;
    case 2:
        if(Answer==1) ShowEvidence(1);
        if(Answer==0 && ReadCopies==3) ShowEvidence(3);
        break;
    case 3:
    case 5:
        if(Answer==1) ShowEvidence(EvidencePage==3 ? 5 : 1);
        if(Answer==2)
        {
            bComparedRecords=true;
            ShowEvidence(6);
        }
        break;
    case 4:
    case 6:
        if(Answer==0)
        {
            CloseEvidence();
            return false;
        }
        break;
    }
    return true;
}

void AWARainWitness::ResetStory()
{
    if(Beat!=RainNight::Last) return;
    CloseEvidence();
    ReadCopies=0;
    bComparedRecords=false;
    Ending=Echoes=0;
    bLamp=true;
    HitTime=-1;
    Enter(0);
}

void AWARainWitness::Enter(int32 Index)
{
    Beat=Index;
    Age=0;
    NextBeat=INDEX_NONE;
    const auto& Scene=RainNight::Scenes[Beat];
    if(Scene.bCut)
    {
        GetCharacterMovement()->StopMovementImmediately();
        const bool bFinal=Beat==RainNight::Last;
        const FRotator Rot=bFinal ? RainNight::Epilogue[Ending-1].Rotation : FRotator(Beat==RainNight::Dawn?-15:0,Scene.Yaw,0);
        const FVector Start=bFinal ? RainNight::Epilogue[Ending-1].Start : Scene.Start;
        SetActorLocationAndRotation(Start,Rot,false,nullptr,ETeleportType::TeleportPhysics);
        if(Controller) Controller->SetControlRotation(Rot);
    }
    for(TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if(It->ActorHasTag(TEXT("Birthday"))) It->SetActorHiddenInGame(Beat!=13 && !(Beat==RainNight::Last && Ending==1));
        if(It->ActorHasTag(TEXT("Sunrise"))) It->SetActorHiddenInGame(Beat!=RainNight::Dawn);
        if(It->ActorHasTag(TEXT("Borrowed"))) It->SetActorHiddenInGame(Beat!=5 || Echoes>0);
    }
    auto& Post=Eye->PostProcessSettings;
    Post.bOverride_ColorGain=true;
    Post.bOverride_ColorSaturation=true;
    Post.bOverride_VignetteIntensity=true;
    const bool Dream=Beat>=4 && Beat<=9;
    Post.ColorGain=Beat==RainNight::Dawn || (Beat==RainNight::Last && Ending==1)?FVector4(1.12,1,.83,1):Beat==0 || Beat==1 || Beat==13?
        FVector4(1,.88,.72,1): Dream?FVector4(.38,.58,.59,.68):FVector4(.64,.73,.89,.82);
    Post.ColorSaturation=FVector4(1,1,1,Dream?.51:.76);
    Post.VignetteIntensity=Dream?.67f:.44f;
    UE_LOG(LogTemp,Display,TEXT("RAIN_NIGHT beat=%d answer=%d echoes=%d"),Beat,Ending,Echoes);
}

void AWARainWitness::BuildOverlay()
{
    if(Layer || !GetWorld()->GetGameViewport()) return;
    Viewport=GetWorld()->GetGameViewport();
    const auto Ivory=FLinearColor(.91f,.87f,.74f);
    const auto Gold=FLinearColor(1.f,.69f,.32f);
    const FVector2D Offset(1.4,1.4);
    SAssignNew(Layer,SOverlay).Visibility(EVisibility::HitTestInvisible)
    +SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(32,23)
    [SAssignNew(Title,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",17)).ColorAndOpacity(Gold).ShadowOffset(Offset)]
    +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
    [SNew(STextBlock).Text(FText::FromString(TEXT("·"))).Font(FCoreStyle::GetDefaultFontStyle("Bold",23)).ColorAndOpacity(Ivory).ShadowOffset(Offset)]
    +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(12,0,12,117)
    [SAssignNew(Line,STextBlock).Justification(ETextJustify::Center).Font(FCoreStyle::GetDefaultFontStyle("Regular",19)).ColorAndOpacity(Ivory).ShadowOffset(Offset)]
    +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(12,0,12,71)
    [SAssignNew(Prompt,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",17)).ColorAndOpacity(Gold).ShadowOffset(Offset)]
    +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(12,0,12,29)
    [SAssignNew(Guide,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",14)).ColorAndOpacity(Ivory).ShadowOffset(Offset)];
    Layer->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Center)
    [SAssignNew(EvidenceCard,SBorder)
        .BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
        .BorderBackgroundColor(FLinearColor(.80f,.73f,.55f,.99f))
        .Padding(FMargin(32,24)).Visibility(EVisibility::Collapsed)
        [SAssignNew(EvidenceText,STextBlock)
            .Font(FCoreStyle::GetDefaultFontStyle("Regular",17))
            .ColorAndOpacity(FLinearColor(.056f,.042f,.025f))
            .WrapTextAt(540.f)]];
    Viewport->AddViewportWidgetContent(Layer.ToSharedRef(),15);
}

void AWARainWitness::UpdateOverlay()
{
    if(!Layer) return;
    const auto& Scene=RainNight::Scenes[Beat];
    FString Caption=Scene.Voice;
    FString Hint;
    FString Banner=Scene.Name;
    FString Note;
    if(Beat==RainNight::Last)
    {
        static const TCHAR* Final[] = {TEXT(""),TEXT("我回來了"),TEXT("這次也不告訴你"),TEXT("窗這邊有人等")};
        static const TCHAR* After[] = {TEXT(""),
            TEXT("你把身體借給了他。他沒有還。\n宜真放下叉子。門在你手中合上。你醒著，卻救不了她們。"),
            TEXT("你選擇一起留下。清晨，同僚只找到兩具遺體。\n宜真在墓前說：「這次也不告訴你。」"),
            TEXT("你奪回了身體。卷宗能證明舊案，不能證明那一夜。你被判無期。\n探監玻璃後，宜真說：「我許的願，是爸爸早點回來，一起吃蛋糕。」")};
        Banner+=TEXT("    /    ");
        Banner+=Final[Ending];
        Caption=After[Ending];
        Hint=TEXT("[ R ]    重新開始");
    }
    else if(Beat<RainNight::Dawn)
    {
        if(Beat==5 && Echoes>0) Caption=TEXT("身後又響了三下。你剛才明明走過這排椅子。");
        if(Age>10 && Beat!=12) Caption.Empty();
        if(CanReach())
        {
            Hint=Beat==12?TEXT("[ 1 ] 借給他       [ 2 ] 一起留下       [ 3 ] 我自己走"):TEXT("[ E ]    ")+FString(Scene.Trace);
        }
        else if(bHelp)
        {
            const FVector To=Scene.Focus-GetActorLocation();
            const float Angle=FMath::UnwindDegrees(float(To.Rotation().Yaw-Eye->GetComponentRotation().Yaw));
            const TCHAR* Dir=FMath::Abs(Angle)>133?TEXT("身後"):Angle>26?TEXT("右側"):Angle<-26?TEXT("左側"):TEXT("前方");
            Hint=FString::Printf(TEXT("%s     /     %s %.1f m"),Scene.Trace,Dir,To.Size2D()/100.);
        }
        if(bHelp) Note=TEXT("WASD  行走      Shift  快步      F  手電筒      E  查看      − / =  視角靈敏度      H  隱藏引導");
    }
    if(NextBeat!=INDEX_NONE) { Hint.Empty(); Note.Empty(); }
    if(EvidencePage) { Caption.Empty(); Hint.Empty(); Note.Empty(); }
    if(SensitivityHintTime>0.f) Note=FString::Printf(TEXT("視角靈敏度  %d%%     [ − ] 調低     [ = ] 調高"),LookSensitivity);
    Title->SetText(FText::FromString(Banner));
    Line->SetText(FText::FromString(Caption));
    Prompt->SetText(FText::FromString(Hint));
    Guide->SetText(FText::FromString(Note));
}

void AWARainWitness::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* PC=Cast<APlayerController>(Controller);
    if(!PC || !PC->IsLocalController()) return;
    Age+=Dt;
    SensitivityHintTime=FMath::Max(0.f,SensitivityHintTime-Dt);
    BuildOverlay();
    QueueSound();
    if(Beat==RainNight::Dawn && Age>=3.1f && NextBeat==INDEX_NONE)
    {
        NextBeat=RainNight::Last;
        TimeLeft=.72f;
    }
    if(NextBeat!=INDEX_NONE)
    {
        TimeLeft-=Dt;
        if(TimeLeft<=0) Enter(NextBeat);
    }
    if(NextBeat==INDEX_NONE && !EvidencePage)
    {
        float DX=0,DY=0;
        PC->GetInputMouseDelta(DX,DY);
        FRotator R=PC->GetControlRotation().GetNormalized();
        // Mouse delta already represents this frame's travel on the configured axes.
        const double LookScale=1.6*LookSensitivity/100.0;
        R.Yaw+=DX*LookScale;
        R.Pitch=FMath::Clamp(R.Pitch+DY*LookScale,-81.,81.);
        R.Roll=0;
        PC->SetControlRotation(R);
        if(Beat<RainNight::Dawn)
        {
            GetCharacterMovement()->MaxWalkSpeed=PC->IsInputKeyDown(EKeys::LeftShift)?435:273;
            const FRotator Flat(0,R.Yaw,0);
            AddMovementInput(Flat.Vector(),int32(PC->IsInputKeyDown(EKeys::W))-int32(PC->IsInputKeyDown(EKeys::S)));
            AddMovementInput(Flat.RotateVector(FVector::RightVector),int32(PC->IsInputKeyDown(EKeys::D))-int32(PC->IsInputKeyDown(EKeys::A)));
        }
    }
    if(NextBeat==INDEX_NONE && Beat==5 && Echoes==0 && GetActorLocation().X>9190)
    {
        ++Echoes;
        HitTime=SoundTime;
        Enter(5);
    }
    const float Fade=NextBeat!=INDEX_NONE?FMath::Min(1.f,(Beat==3?1.62f:.72f)-TimeLeft)*2.3f:1.f-Age*1.8f;
    if(PC->PlayerCameraManager) PC->PlayerCameraManager->SetManualCameraFade(FMath::Clamp(Fade,0.f,1.f),FLinearColor::Black,false);
    const float Pace=FMath::Min(1.f,float(GetVelocity().Size2D()/280.));
    Stride+=Dt*Pace*10.f;
    Eye->SetRelativeLocation(FVector(0,0,73+.37*FMath::Sin(Age*1.9)+Pace*1.1*FMath::Sin(Stride)));
    const bool Flicker=Beat>=4 && Beat<=9 && FMath::Fmod(Age,11.f)>10.62f;
    Torch->SetIntensity(bLamp && Beat>1 && Beat<13 ? (Flicker?2.f:148.f):0.f);
    UpdateOverlay();
}
