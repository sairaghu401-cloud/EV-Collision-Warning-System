# Sensor Fusion Documentation

## Fusion Objective

Combine complementary sensor modalities to improve collision context:

- ToF sensor: absolute distance to nearby object.
- Radar path: motion intensity and Doppler-derived relative speed.

## Why Fusion is Needed

- Distance alone cannot explain closure dynamics.
- Motion alone cannot reveal exact separation.
- Fused interpretation supports collision-risk reasoning and meaningful alerts.

## Fusion Inputs

- Distance (mm) from ToF path.
- Motion intensity from ESP32 radar preprocessing.
- Relative speed estimate from FFT analysis on radar signal stream.

## Fusion Workflow

1. Validate incoming serial frame.
2. Associate distance sample with corresponding radar features.
3. Build feature vector for downstream risk logic.
4. Feed features into TTC and Random Forest classification pipeline.

## Fusion Output

A structured collision state used for:

- TTC computation.
- Risk class prediction.
- Risk-dependent haptic alert generation.

## Practical Notes

- Invalid/no-object distance states are explicitly represented by sentinel handling on the ESP32 side.
- Short-window filtering in firmware improves temporal stability before fusion.
