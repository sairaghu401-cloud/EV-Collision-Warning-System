# Raspberry Pi 5 Processing Workflow

## Role of Raspberry Pi 5

Raspberry Pi 5 is the main processing unit for feature engineering, inference, and alert control.

## End-to-End Workflow

1. Open USB serial channel to ESP32 and ingest streamed records.
2. Parse records in `distance,motion_int` format.
3. Run FFT-based Doppler analysis to estimate relative speed.
4. Perform sensor fusion using distance and radar-derived features.
5. Compute Time-To-Collision (TTC).
6. Run Random Forest collision classification.
7. Convert risk class into actuator command for motor driver.

## Implementation Considerations

- Serial parsing should reject malformed records and continue stream processing.
- Processing loop should preserve temporal ordering of frames.
- Risk output should be debounced to avoid alert chattering from transient fluctuations.

## Output Behavior

- Continuous risk state estimation during monitoring.
- Real-time vibration alerts based on computed risk level.
