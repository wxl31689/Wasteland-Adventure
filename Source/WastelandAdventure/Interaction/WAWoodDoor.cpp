#include "Interaction/WAWoodDoor.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Sound/SoundWaveProcedural.h"
#include "TimerManager.h"

namespace Door
{
    const FVector Hinge(9.6, -54.65, 0);
    const FVector Spindle = FVector(4, 43, 104) - Hinge;
    const FVector Latch = FVector(6.3, 54.5, 104) - Hinge;
    const FVector Handle(-8.4, -10, 0);
}

AWAWoodDoor::AWAWoodDoor()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Threshold")));
    Leaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Leaf"));
    Lever = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Lever"));
    Bolt = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Bolt"));
    Leaf->SetupAttachment(RootComponent);
    Lever->SetupAttachment(Leaf);
    Bolt->SetupAttachment(Leaf);
    for (UStaticMeshComponent* Part : {Leaf.Get(), Lever.Get(), Bolt.Get()})
    {
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCanEverAffectNavigation(false);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCollisionProfileName(TEXT("BlockAllDynamic"));
    }
    // The tongue retracts entirely into the leaf. Its housing is part of the solid door.
    Bolt->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Leaf->SetRelativeLocation(Door::Hinge);
    Lever->SetRelativeLocation(Door::Spindle);
    Bolt->SetRelativeLocation(Door::Latch);
}

FVector AWAWoodDoor::Grip() const
{
    return Lever->GetComponentTransform().TransformPosition(Door::Handle);
}

void AWAWoodDoor::Pose(float Angle, float LeverAngle)
{
    const float Fraction = FMath::Clamp((LeverAngle - 3.f) / 24.f, 0.f, 1.f);
    Bolt->SetRelativeLocation(Door::Latch - FVector(0, 2.4 * Fraction, 0));
    Lever->SetRelativeRotation(FRotator(0, 0, -LeverAngle));
    Leaf->SetRelativeRotation(FRotator(0, -Angle, 0));
}

bool AWAWoodDoor::ArcClear(float From, float To, float LeverAngle) const
{
    // Sample the swept volumes of the slab and both handles. At 109 cm radius,
    // 1.5 degrees advances the outer edge 2.86 cm, less than the slab thickness.
    FCollisionQueryParams Query(SCENE_QUERY_STAT(WoodDoor), false, this);
    const FQuat Press = FRotator(0, 0, -LeverAngle).Quaternion();
    const int32 Steps = FMath::Max(1, FMath::CeilToInt(FMath::Abs(To - From) / 1.5f));
    const FVector Pivot = Leaf->GetComponentLocation();
    for (int32 I = 0; I <= Steps; ++I)
    {
        const float Angle = FMath::Lerp(From, To, float(I) / Steps);
        const FQuat Swing = GetActorQuat() * FRotator(0, -Angle, 0).Quaternion();
        auto Blocked = [&](FVector Point, FQuat Q, FVector HalfSize)
        {
            return GetWorld()->OverlapBlockingTestByChannel(Pivot + Swing.RotateVector(Point), Q,
                ECC_Pawn, FCollisionShape::MakeBox(HalfSize), Query);
        };
        if (Blocked(FVector(-3.3, 54.65, 109.5), Swing, FVector(2.55, 54.6, 108.6))) return false;
        for (double Side : {-8.4, 13.0})
        {
            const FVector GripBox = Door::Spindle + Press.RotateVector(FVector(Side, -9, 0));
            if (Blocked(GripBox, Swing * Press, FVector(2.0, 8.9, 2.0))) return false;
        }
    }
    return true;
}

// Reuse the individual step, seal, switch, hall and sliding-door effects from
// AWAArrivalMode::MixAudio. Do not run the chapter's story, ambience or timers.
// Each onset is fired by the mechanical phase that actually happened.
void AWAWoodDoor::Cue(EWADoorSound Event)
{
    using E = EWADoorSound;
    constexpr int32 Rate = 24000;
    const float Length = Event == E::Swing ? SwingSeconds : .36f;
    TArray<int16> Samples;
    Samples.Reserve(FMath::RoundToInt(Length * Rate));
    FRandomStream Weather(2091 + int32(Event));
    float Low = 0.f;
    for (int32 I = 0; I < FMath::RoundToInt(Length * Rate); ++I)
    {
        const float S = float(I) / Rate;
        const float N = Weather.FRandRange(-1.f, 1.f);
        Low += .055f * (N - Low);
        auto Pulse = [S](float Start, float Decay)
        {
            return S >= Start ? FMath::Exp(-Decay * (S - Start)) : 0.f;
        };
        float X = 0.f;
        switch (Event)
        {
        case E::Step:
            X = .66f * Pulse(0, 13) * (.54f * Low + .10f * N + .073f * FMath::Sin(470 * S));
            break;
        case E::Contact:
            X = .70f * .21f * (Low + .22f * N) * Pulse(0, 8);
            break;
        case E::Latch:
            X = .22f * N * (Pulse(0, 67) + .69f * Pulse(.043f, 82)) + .44f * Low * Pulse(.043f, 22);
            break;
        case E::Swing:
            X = .65f * FMath::Sin(S * 1.915f) * (.34f * Low + .028f * FMath::Sin(2284 * S + 16 * FMath::Sin(19 * S)));
            break;
        case E::Spring:
            X = .15f * N * Pulse(0, 145) + .21f * (Low + .22f * N) * Pulse(0, 22);
            break;
        case E::Stop:
            X = .44f * Low * Pulse(0, 22) + Pulse(0, 13) * (.54f * Low + .10f * N + .073f * FMath::Sin(470 * S));
            break;
        }
        Samples.Add(int16(FMath::Clamp(X, -1.f, 1.f) * 28000.f * FMath::Min(1.f, (Length - S) * 100.f)));
    }

    USoundWaveProcedural* Wave = NewObject<USoundWaveProcedural>(this);
    Wave->SetSampleRate(Rate);
    Wave->NumChannels = 1;
    Wave->Duration = INDEFINITELY_LOOPING_DURATION;
    Wave->QueueAudio(reinterpret_cast<const uint8*>(Samples.GetData()), Samples.Num() * sizeof(int16));
    UAudioComponent* Voice = NewObject<UAudioComponent>(this);
    Voice->bAllowSpatialization = false;
    Voice->bAutoActivate = false;
    Voice->RegisterComponent();
    Voice->SetSound(Wave);
    Voices.Add(Voice);
    Voice->Play();
    UE_LOG(LogTemp, Display, TEXT("I02 cue=%d world=%.4f playing=%d"), int32(Event),
        GetWorld()->GetTimeSeconds(), Voice->IsPlaying());
    // Procedural waves do not stop by themselves when their buffer runs dry.
    FTimerHandle Timer;
    GetWorldTimerManager().SetTimer(Timer, FTimerDelegate::CreateWeakLambda(this,
        [this, Weak = TWeakObjectPtr<UAudioComponent>(Voice)]()
        {
            if (UAudioComponent* Finished = Weak.Get())
            {
                Voices.RemoveSingleSwap(Finished);
                Finished->Stop();
                Finished->DestroyComponent();
            }
        }), Length + .15f, false);
}

void AWAWoodDoor::Silence()
{
    for (UAudioComponent* Voice : Voices)
    {
        if (IsValid(Voice))
        {
            Voice->Stop();
            Voice->DestroyComponent();
        }
    }
    Voices.Reset();
}

void AWAWoodDoor::EndPlay(const EEndPlayReason::Type Reason)
{
    Silence();
    Super::EndPlay(Reason);
}
