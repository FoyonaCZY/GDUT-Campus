#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "CampusCycle.generated.h"

class ACameraActor;
class ACharacter;
class UProceduralMeshComponent;

UCLASS()
class UCampusCycleWorld : public UWorldSubsystem
{
    GENERATED_BODY()
public:
    virtual void OnWorldBeginPlay(UWorld& World) override;
};

struct FCycleTrack
{
    TArray<FTransform> Keys;
    int32 Frames = 0;
    int32 Count = 0;
    float Radius = 0;
    FString Label;
    FTransform Sample(int32 Index, float Phase, float Blend) const;
};

UCLASS()
class ACampusCycle : public AActor
{
    GENERATED_BODY()
public:
    ACampusCycle();
    virtual void Tick(float Delta) override;

private:
    UPROPERTY() TObjectPtr<ACameraActor> View;
    UPROPERTY() TObjectPtr<ACharacter> Player;
    UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Parts;

    FCycleTrack Walk, Ride;
    bool LoadRig(int32 Model);
    bool CanRide() const;
    void ChangeView(bool Third);
    void ToggleRide();
    void Animate(float Delta);
    void UpdateView(float Delta);
    void Notify(const FString& Text) const;
    void Drive(float Delta);

    bool bViewDown = false, bRideDown = false, bNextDown = false;
    bool bThird = false, bRiding = false, bPreviousView = false;
    float OldSpeed = 168, OldAccel = 0, OldJump = 0, OldStep = 0;
    float Speed = 0, Steer = 0, Phase = 0, Spin = 0, Heading = 0;
    float Arm = 0, Stride = 0, Elapsed = 0;
    FVector LastPosition = FVector::ZeroVector;
    int32 Bike = 0, Test = -1, TestStage = 0;
};
