# FFT-Based Relative Speed Estimation Documentation

## Implemented Component Role

FFT-based Doppler analysis is part of the implemented Raspberry Pi 5 processing stack for estimating relative speed from radar-derived signals.

## Why FFT in This Project

- HB100 outputs motion-related Doppler information.
- Frequency-domain analysis helps identify dominant Doppler components.
- Relative speed estimation improves TTC quality and risk classification context.

## Processing Steps

1. Acquire radar-related time-series input from the sensing stream.
2. Apply windowed segmentation suitable for spectral analysis.
3. Compute FFT to transform signal to frequency domain.
4. Identify dominant frequency region associated with target motion.
5. Convert Doppler frequency interpretation into relative speed estimate.
6. Pass speed estimate into TTC and Random Forest stages.

## Integration with Safety Logic

- FFT speed estimate is not standalone; it is fused with ToF distance.
- Combined state is used for TTC and collision class inference.
- This creates a practical bridge between signal processing and ADAS-style risk decisions.

## Engineering Notes

- FFT stage is implemented as a processing component, not just a conceptual placeholder.
- Runtime tuning (window, sampling alignment, smoothing) is part of deployment refinement.
- Documentation intentionally avoids unsupported numeric claims.
