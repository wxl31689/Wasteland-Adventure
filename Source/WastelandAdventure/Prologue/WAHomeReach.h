#pragma once

#include "Interaction/WAInteractionHand.h"

namespace HomeReach
{
    enum class EProp : uint8 { Cup, Slip, Phone, Door };
    enum class EPart : uint8 { Approach, Seat, Work, Release };

    struct FSample
    {
        float Path, Roll, Pitch, Yaw, Thumb, Index, Middle, Ring, Little;
        float Bend() const { return .32f*Thumb + .24f*Index + .19f*Middle + .15f*Ring + .1f*Little; }
    };
    #include "Prologue/WAHomeSamples.inl"

    // Interpolate the measured paths in action time. All clips are local to
    // the object so the same input is deterministic at different frame rates.
    inline FSample Read(EProp Prop, EPart Part, float T, float A, float B)
    {
        const FSample* Track = Samples[static_cast<uint8>(Prop)][static_cast<uint8>(Part)];
        const float X = 24*FMath::Clamp((T-A)/(B-A),0.f,1.f);
        const int32 I = FMath::Min(23,FMath::FloorToInt(X));
        const auto Channel = [Track, I, X](float FSample::*Field)
        {
            const float U = Track[I].*Field;
            const float V = Track[I+1].*Field;
            const float M0 = I==0 ? 0.f : .5f*(V-Track[I-1].*Field);
            const float M1 = I==23 ? 0.f : .5f*(Track[I+2].*Field-U);
            return FMath::CubicInterp(U,M0,V,M1,X-I);
        };
        return {Channel(&FSample::Path), Channel(&FSample::Roll), Channel(&FSample::Pitch),
                Channel(&FSample::Yaw), Channel(&FSample::Thumb), Channel(&FSample::Index),
                Channel(&FSample::Middle), Channel(&FSample::Ring), Channel(&FSample::Little)};
    }

    inline float Progress(EProp Prop, float T, float A, float B, EPart Part = EPart::Approach)
    {
        const float Path = Read(Prop,Part,T,A,B).Path;
        return FMath::Lerp(FMath::SmoothStep(A,B,T),FMath::Clamp(Path,0.f,1.f),.72f);
    }

    inline FQuat Turn(EProp Prop, EPart Part, float T, float A, float B, float Gain)
    {
        if (T<=A || T>=B) return FQuat::Identity;
        const FSample S = Read(Prop,Part,T,A,B);
        return FRotator(Gain*S.Pitch,Gain*S.Yaw,Gain*S.Roll).Quaternion();
    }

    // Subdivide long opposition arcs so linear morphing cannot collapse the
    // thumb. Preserve the weight sum, even if a third pose is active.
    inline void Arc(UWAInteractionHand& Hand, FName A, FName B, FName P, FName Q, FName R)
    {
        const float From = Hand.GetMorphTarget(A);
        const float To = Hand.GetMorphTarget(B);
        const float Total = From+To;
        const float X = Total>0.f ? 4*To/Total : 0.f;
        const auto Weight = [Total,X](float I) {return Total*FMath::Max(0.f,1-FMath::Abs(X-I));};
        Hand.SetMorphTarget(A,Weight(0));
        Hand.SetMorphTarget(P,Weight(1));
        Hand.SetMorphTarget(Q,Weight(2));
        Hand.SetMorphTarget(R,Weight(3));
        Hand.SetMorphTarget(B,Weight(4));
    }

    struct FGrip
    {
        FName Open, Touch, Half, Load, Hold, Release;
    };

    // Each pose bakes five independent marker paths, including thumb opposition.
    inline void Grasp(UWAInteractionHand& Hand, EProp Prop, const FGrip& Pose, float Prepared,
                      float T, float Start, float Closed, float Release, float Open)
    {
        const float Phase = FMath::Lerp(FMath::Clamp((T-Start)/(Closed-Start),0.f,1.f),
            Read(Prop,EPart::Seat,T,Start,Closed).Bend(),.35f);
        const float A = FMath::SmoothStep(0.f,.34f,Phase);
        const float B = FMath::SmoothStep(.16f,.59f,Phase);
        const float C = FMath::SmoothStep(.41f,.84f,Phase);
        const float D = FMath::SmoothStep(.66f,1.f,Phase);
        const float Free = FMath::Lerp(FMath::SmoothStep(Release,Open,T),
            Read(Prop,EPart::Release,T,Release,Open).Bend(),.6f);
        const float Peel = FMath::SmoothStep(0.f,.69f,Free);
        const float Last = FMath::SmoothStep(.31f,1.f,Free);
        Hand.SetMorphTarget(Pose.Open,Prepared-A+Last);
        Hand.SetMorphTarget(Pose.Touch,A-B);
        Hand.SetMorphTarget(Pose.Half,B-C);
        Hand.SetMorphTarget(Pose.Load,C-D);
        Hand.SetMorphTarget(Pose.Hold,D-Peel);
        Hand.SetMorphTarget(Pose.Release,Peel-Last);
    }
}
