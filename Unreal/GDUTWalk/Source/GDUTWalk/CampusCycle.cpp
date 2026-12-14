#include "CampusCycle.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/MemoryReader.h"

namespace
{
    constexpr int32 ModelCount = 12;
    constexpr float Tau = 2.f * PI;

    // Little-endian float streams written by tools/bake_cycles.mjs.
    struct FStream : FMemoryReader
    {
        explicit FStream(const TArray<uint8>& Data) : FMemoryReader(Data, true) {}
        float Value()
        {
            float Number = 0;
            *this << Number;
            if (!FMath::IsFinite(Number)) { SetError(); return 0; }
            return Number;
        }
        int32 Size(int32 Limit)
        {
            float N = Value();
            if (N < 0 || N > Limit) { SetError(); return 0; }
            return int32(N);
        }
        FVector Vector()
        {
            const double X = Value(), Y = Value(), Z = Value();
            return FVector(X,Y,Z);
        }
    };
}

void UCampusCycleWorld::OnWorldBeginPlay(UWorld& World)
{
    Super::OnWorldBeginPlay(World);
    if (World.IsGameWorld() && World.GetNetMode() != NM_DedicatedServer)
        World.SpawnActor<ACampusCycle>();
}

ACampusCycle::ACampusCycle()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PrePhysics;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Rig")));
}

FTransform FCycleTrack::Sample(int32 Index, float Phase, float Blend) const
{
    const float Time = FMath::Frac(Phase / Tau) * Frames;
    const int32 A = FMath::Min(int32(Time),Frames-1);
    auto At = [&](int32 Track)
    {
        int32 Start = Track*Frames*Count+Index;
        FTransform Out;
        Out.Blend(Keys[Start+A*Count], Keys[Start+((A+1)%Frames)*Count], Time-A);
        return Out;
    };
    FTransform Result;
    Result.Blend(At(1), At(Blend > 0 ? 2 : 0), FMath::Clamp(FMath::Abs(Blend),0.f,1.f));
    return Result;
}

bool ACampusCycle::LoadRig(int32 Model)
{
    const bool IsBike = Model >= 0;
    FString File = IsBike ? FString::FromInt(Model) : TEXT("walk");
    TArray<uint8> Raw;
    if (!FFileHelper::LoadFileToArray(Raw, *(FPaths::ProjectContentDir()/TEXT("Cycles")/(File+TEXT(".bin")))))
        return false;
    UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/GDUT/Surfaces/M_Cycle.M_Cycle"));
    if (!Paint) return false;

    FStream R(Raw);
    const float Version = R.Value();
    if (Version != 7412 && Version != 7413) return false;
    if (IsBike && Version == 7413)
    {
        if (auto* Surface = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/GDUT/Surfaces/M_StreetDetail.M_StreetDetail")))
            Paint = Surface;
    }
    const int32 Num = R.Size(32), Len = R.Size(128);
    if (Num != (IsBike ? 7 : 15) || R.IsError()) return false;
    FCycleTrack Track;
    Track.Count = Num + (IsBike ? Walk.Count : 0);
    Track.Radius = R.Value();
    if (IsBike && Track.Radius < .2f) return false;
    char Text[129] = {};
    R.Serialize(Text,Len);
    Track.Label = UTF8_TO_TCHAR(Text);
    const int32 Start = IsBike ? Walk.Count : 0;
    for (int32 I=0; I<Num; ++I)
    {
        const int32 N = R.Size(300000), K = R.Size(600000);
        if (N < 3 || K < 3 || K%3 || R.IsError()) return false;
        TArray<FVector> Points,Normals;
        TArray<FVector2D> Finish;
        Finish.Reserve(N);
        TArray<FLinearColor> Colors;
        TArray<int32> Indices;
        Points.Reserve(N); Normals.Reserve(N); Colors.Reserve(N);
        for (int32 J=0; J<N; ++J)
        {
            Points.Add(R.Vector());
            Normals.Add(R.Vector());
            FVector RGB = R.Vector();
            const float Roughness = R.Value();
            Finish.Emplace(Roughness, Version == 7413 ? R.Value() : .105f);
            Colors.Emplace(RGB.X, RGB.Y, RGB.Z, Roughness);
        }
        Indices.SetNumUninitialized(K);
        R.Serialize(Indices.GetData(),K*sizeof(int32));
        if (R.IsError()) return false;
        for (int32 Id : Indices) if (Id < 0 || Id >= N) return false;
        if (Parts.Num() <= Start+I)
        {
            auto* Mesh = NewObject<UProceduralMeshComponent>(this);
            Mesh->SetupAttachment(GetRootComponent());
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Mesh->SetCanEverAffectNavigation(false);
            Mesh->RegisterComponent();
            Parts.Add(Mesh);
        }
        auto* Mesh = Parts[Start+I].Get();
        Mesh->SetMaterial(0,Paint);
        Mesh->CreateMeshSection_LinearColor(0,Points,Indices,Normals,Finish,Colors,{},false,false);
    }
    Track.Frames = R.Size(256);
    if (!Track.Frames || R.IsError()) return false;
    for (int32 I=0; I<Track.Frames*Track.Count*3; ++I)
    {
        FVector P = R.Vector(), Axis = R.Vector();
        FQuat Rotation(Axis.X,Axis.Y,Axis.Z,R.Value());
        Rotation.Normalize();
        Track.Keys.Emplace(Rotation,P,R.Vector());
    }
    if (R.IsError() || R.Tell()!=R.TotalSize()) return false;
    (IsBike ? Ride : Walk) = MoveTemp(Track);
    return true;
}

void ACampusCycle::Notify(const FString& Text) const
{
    if (GEngine) GEngine->AddOnScreenDebugMessage(82111,3.5f,FColor(230,255,246),Text);
    UE_LOG(LogTemp,Display,TEXT("CampusCycle %s"),*Text);
}

void ACampusCycle::ChangeView(bool Third)
{
    if (Third && !Walk.Count && !LoadRig(-1))
    {
        Notify(TEXT("缺少人物资源，请重新生成 Cycles"));
        return;
    }
    bThird = Third;
    SetActorHiddenInGame(!Third);
    Player->SetActorHiddenInGame(Third);
    auto* PC = GetWorld()->GetFirstPlayerController();
    if (Third)
    {
        if (!View)
        {
            View = GetWorld()->SpawnActor<ACameraActor>();
            View->GetCameraComponent()->SetFieldOfView(81);
        }
        Arm = 0;
        UpdateView(0);
        PC->SetViewTarget(View);
    }
    else PC->SetViewTarget(Player);
}

bool ACampusCycle::CanRide() const
{
    if (!Player->GetCharacterMovement()->IsMovingOnGround()) return false;
    const FVector Base = Player->GetActorLocation() - FVector(0,0,Player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    FCollisionQueryParams Q(SCENE_QUERY_STAT(CampusWheels),false,Player);
    for (int S : {-1,1})
    {
        const FVector P = Base + FRotator(0,Heading,0).Vector() * (56*S);
        FHitResult Hit;
        if (!GetWorld()->LineTraceSingleByChannel(Hit,P+FVector(0,0,18),P-FVector(0,0,21),ECC_Visibility,Q)
            || Hit.ImpactNormal.Z < .74 || FMath::Abs(Hit.ImpactPoint.Z-Base.Z)>14) return false;
        if (GetWorld()->SweepSingleByChannel(Hit,Base+FVector(0,0,64),P+FVector(0,0,64),
            FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(22),Q)) return false;
    }
    return true;
}

void ACampusCycle::ToggleRide()
{
    auto* Move = Player->GetCharacterMovement();
    if (!bRiding)
    {
        Heading = GetWorld()->GetFirstPlayerController()->GetControlRotation().Yaw;
        if (!CanRide()) { Notify(TEXT("请到平坦空地取车")); return; }
        bPreviousView = bThird;
        ChangeView(true);
        if (!bThird) return;
        if (!LoadRig(Bike))
        {
            ChangeView(bPreviousView);
            Notify(TEXT("单车加载失败"));
            return;
        }
        OldSpeed = Move->MaxWalkSpeed;
        OldAccel = Move->MaxAcceleration;
        OldJump = Move->JumpZVelocity;
        OldStep = Move->MaxStepHeight;
        Move->JumpZVelocity = 0;
        Move->MaxStepHeight = 12;
        Move->MaxAcceleration = 2500;
        bRiding = true;
        Notify(Ride.Label+TEXT("   W 骑行   A/D 转向   S 刹车   B 换车   F 下车"));
    }
    else
    {
        // A Shift release during a ride must not persist as a sprint.
        Move->MaxWalkSpeed = GetWorld()->GetFirstPlayerController()->IsInputKeyDown(EKeys::LeftShift) ? 453.f :
            (FMath::IsNearlyEqual(OldSpeed,453.f) ? 168.f : OldSpeed);
        Move->MaxAcceleration = OldAccel;
        Move->JumpZVelocity = OldJump;
        Move->MaxStepHeight = OldStep;
        bRiding = false;
        for (int32 I=Parts.Num()-1; I>=Walk.Count; --I) Parts[I]->DestroyComponent();
        Parts.SetNum(Walk.Count);
        Ride = FCycleTrack();
        ChangeView(bPreviousView);
        Notify(TEXT("步行   V 切换视角   F 骑车"));
    }
    Move->StopMovementImmediately();
    Steer = Speed = Phase = Spin = 0;
}

// The template still owns the capsule, floor detection and swept movement.
// Replace only its accumulated directions before CharacterMovement consumes them.
void ACampusCycle::Drive(float Delta)
{
    auto* PC = GetWorld()->GetFirstPlayerController();
    auto* Move = Player->GetCharacterMovement();
    Player->ConsumeMovementInputVector();
    const bool Brake = PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::SpaceBar);
    const bool Pedal = PC->IsInputKeyDown(EKeys::W) || (Test>=0 && Elapsed<5);
    const float Turn = (Test>=0 && Elapsed>2.8f && Elapsed<3.4f) ? .42f :
        float(PC->IsInputKeyDown(EKeys::D))-float(PC->IsInputKeyDown(EKeys::A));
    const float Max = PC->IsInputKeyDown(EKeys::LeftShift) ? 860.f : 590.f;
    Speed = FMath::FInterpConstantTo(Speed,Brake||!Pedal?0.f:Max,Delta,Brake?630.f:Pedal?218.f:62.f);
    Steer = FMath::FInterpTo(Steer,Turn,Delta,7);
    const float Yaw = Steer*FMath::Min(86.f,Speed*.205f)*Delta;
    Heading = FRotator::NormalizeAxis(Heading+Yaw);
    FRotator Look = PC->GetControlRotation();
    Look.Yaw += Yaw;
    PC->SetControlRotation(Look);
    const FVector Forward = FRotator(0,Heading,0).Vector();
    FHitResult Hit;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(CycleTrace),false,Player);
    const FVector Position = Player->GetActorLocation()-FVector(0,0,36);
    if (Speed>0 && GetWorld()->SweepSingleByChannel(Hit,Position,Position+Forward*(66+Delta*Speed),
        FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(21),Query) && Hit.ImpactNormal.Z < .65)
    {
        Speed = 0;
        Move->StopMovementImmediately();
    }
    Move->MaxWalkSpeed = Speed;
    if (Speed>0) Player->AddMovementInput(Forward,1,true);
}

void ACampusCycle::Animate(float Delta)
{
    auto* PC = GetWorld()->GetFirstPlayerController();
    const FVector Position = Player->GetActorLocation();
    const FVector Travel = Position-LastPosition;
    const float Distance = FMath::Min(float(Travel.Size2D()),1000*Delta);
    LastPosition = Position;
    Stride = FMath::FInterpTo(Stride,FMath::Min(1.f,Distance/(Delta*147.f)),Delta,15);
    if (!bRiding)
    {
        Heading = PC->GetControlRotation().Yaw;
        if (Distance>.05) Heading=Travel.Rotation().Yaw;
    }
    const bool Freewheel = bRiding && Test<0 && !PC->IsInputKeyDown(EKeys::W);
    if (!Freewheel) Phase = FMath::Fmod(Phase + Distance*Tau/(bRiding?485.f:159.f),Tau);
    if (bRiding) Spin = FMath::Fmod(Spin+Distance/(Ride.Radius*100),Tau);
    auto& Track = bRiding?Ride:Walk;
    const double Foot = Player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2;
    SetActorLocationAndRotation(Position-FVector(0,0,Foot),FRotator(0,Heading,bRiding?Steer*Speed*.012:0));
    for (int I=0; I<Parts.Num(); ++I)
    {
        FTransform Pose = Track.Sample(I,Phase,bRiding?-Steer:Stride-1);
        if (bRiding && (I==Walk.Count || I==Walk.Count+1))
            Pose.SetRotation(Pose.GetRotation()*FQuat(FVector::RightVector,-Spin));
        // The standing and seated pleats follow different silhouettes.
        if (I==3 || I==4) Parts[I]->SetVisibility((I==4)==bRiding);
        Parts[I]->SetRelativeTransform(Pose);
    }
}

void ACampusCycle::UpdateView(float Delta)
{
    const auto* PC = GetWorld()->GetFirstPlayerController();
    FRotator Look = PC->GetControlRotation();
    Look.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch)-12.,-68.,35.);
    const FVector Aim = Player->GetActorLocation()+FVector(0,0,31);
    float Range = bRiding?365:308;
    FHitResult Hit;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(CycleBoom),false,Player);
    Query.AddIgnoredActor(this);
    if (GetWorld()->SweepSingleByChannel(Hit,Aim,Aim-Look.Vector()*Range,FQuat::Identity,
        ECC_Visibility,FCollisionShape::MakeSphere(16),Query))
        Range = FMath::Max(0.f,Hit.Distance-3);
    Arm = Arm==0 || Range<Arm ? Range : FMath::FInterpTo(Arm,Range,Delta,10);
    SetActorHiddenInGame(Arm<53);
    View->SetActorLocationAndRotation(Aim-Look.Vector()*Arm,Look);
}

void ACampusCycle::Tick(float Delta)
{
    Super::Tick(Delta);
    auto* PC = GetWorld()->GetFirstPlayerController();
    if (!PC || !PC->GetCharacter() || Delta<=0) return;
    if (!Player)
    {
        Player = PC->GetCharacter();
        AddTickPrerequisiteActor(PC);
        Player->GetCharacterMovement()->AddTickPrerequisiteActor(this);
        LastPosition = Player->GetActorLocation();
        FParse::Value(FCommandLine::Get(),TEXT("CycleTest="),Test);
        Notify(TEXT("V 切换视角   F 骑车   B 换车"));
    }
    Delta = FMath::Min(Delta,.1f);
    Elapsed += Delta;
    if (Test>=0 && TestStage==0 && Elapsed>1.2f)
    {
        Bike = Test%ModelCount;
        ToggleRide();
        ++TestStage;
    }
    if (Test>=0 && TestStage==1 && Elapsed>3.9f)
    {
        UE_LOG(LogTemp,Display,TEXT("Cycle test travel %s speed %.2f parts %d"),*Player->GetActorLocation().ToString(), Speed,Parts.Num());
        PC->SetControlRotation(FRotator(0,Heading+78,0));
        ++TestStage;
    }
    if (Test>=0 && TestStage==2 && Elapsed>7)
    {
        if (bRiding) ToggleRide();
        ChangeView(true);
        ++TestStage;
    }
    // Enhanced input and the console can send repeated presses while a
    // physical key stays down. Toggle once until the corresponding release.
    auto Pressed = [PC](const FKey& Key, bool& Held)
    {
        const bool Down = PC->IsInputKeyDown(Key);
        const bool Trigger = !Held && (Down || PC->WasInputKeyJustPressed(Key));
        Held = Down || PC->WasInputKeyJustPressed(Key);
        return Trigger;
    };
    const bool Change = Pressed(EKeys::B,bNextDown);
    if (Pressed(EKeys::V,bViewDown))
    {
        if (bRiding) ToggleRide();
        else ChangeView(!bThird);
    }
    if (Pressed(EKeys::F,bRideDown)) ToggleRide();
    if (bRiding && Change)
    {
        Bike = (Bike+1)%ModelCount;
        if (LoadRig(Bike)) Notify(Ride.Label);
        else ToggleRide();
    }
    if (bRiding) Drive(Delta);
    if (bThird)
    {
        Animate(Delta);
        UpdateView(Delta);
    }
}
