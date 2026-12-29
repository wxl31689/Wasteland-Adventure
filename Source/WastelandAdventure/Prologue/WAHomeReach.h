#pragma once

#include "Interaction/WAInteractionHand.h"

namespace HomeReach
{
    // Median wrist distances from 20 cup moves, normalized separately on either
    // side of first touch. Reproduce with Hands12/Scripts/Measure.py.
    inline float Progress(float Time, float Start, float End, bool bSeating = false)
    {
        static constexpr float Travel[] =
            {0, .0755f, .18725f, .32977f, .48792f, .63011f, .76031f, .85023f, .91949f, .96968f, 1};
        static constexpr float Seat[] =
            {0, .17189f, .32034f, .43738f, .53789f, .60424f, .67054f, .72275f, .78182f, .87539f, 1};
        const float* Curve = bSeating ? Seat : Travel;
        const float X = 10*FMath::Clamp((Time-Start)/(End-Start),0.f,1.f);
        const int32 I = FMath::Min(9,FMath::FloorToInt(X));
        const float M0 = I == 0 ? 0 : .5f*(Curve[I+1]-Curve[I-1]);
        const float M1 = I == 9 ? 0 : .5f*(Curve[I+2]-Curve[I]);
        return FMath::CubicInterp(Curve[I],M0,Curve[I+1],M1,X-I);
    }

    struct FGrip
    {
        FName Open, Touch, Half, Load, Hold, Release;
    };

    // Touch / Half / Load carry the independent finger spans at 25, 50 and
    // 75 percent of closure. Uncurl through a different, object-specific pose.
    inline void Grasp(UWAInteractionHand& Hand, const FGrip& Pose, float Prepared,
                      float T, float Start, float Closed, float Release, float Open)
    {
        const float Phase = FMath::Clamp((T-Start)/(Closed-Start),0.f,1.f);
        const float A = FMath::SmoothStep(0.f,.34f,Phase);
        const float B = FMath::SmoothStep(.16f,.59f,Phase);
        const float C = FMath::SmoothStep(.41f,.84f,Phase);
        const float D = FMath::SmoothStep(.66f,1.f,Phase);
        const float Free = FMath::SmoothStep(Release,Open,T);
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
