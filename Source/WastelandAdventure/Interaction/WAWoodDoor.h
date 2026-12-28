#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WAWoodDoor.generated.h"

class UStaticMeshComponent;
class UAudioComponent;

enum class EWADoorSound : uint8 { Step, Contact, Latch, Swing, Spring, Stop };

// Origin is at the centre of the threshold. The three FBXs keep their own pivots.
UCLASS()
class AWAWoodDoor : public AActor
{
    GENERATED_BODY()
public:
    AWAWoodDoor();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door")
    TObjectPtr<UStaticMeshComponent> Leaf;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door")
    TObjectPtr<UStaticMeshComponent> Lever;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door")
    TObjectPtr<UStaticMeshComponent> Bolt;

    static constexpr float Travel = 98.f;
    static constexpr float Depression = 29.f;
    static constexpr float SwingSeconds = 1.64f;

    FVector Grip() const;
    bool ArcClear(float From, float To, float LeverAngle) const;
    void Pose(float Angle, float LeverAngle);
    void Cue(EWADoorSound Event);
    void Silence();

private:
    UPROPERTY(Transient)
    TArray<TObjectPtr<UAudioComponent>> Voices;

    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
};
