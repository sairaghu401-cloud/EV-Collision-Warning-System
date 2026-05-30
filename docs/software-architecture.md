# Software Architecture Documentation

## Architecture Overview

The software is split into two runtime domains:

- Edge firmware on ESP32 for sensor access and lightweight filtering.
- Main processing stack on Raspberry Pi 5 for fusion, risk analytics, and warning control.

## ESP32 Domain Responsibilities

- Initialize ToF sensor and radar ADC interfaces.
- Apply low-latency filtering to reduce noise and invalid spikes.
- Maintain a fixed sensing loop and stream compact telemetry.
- Output serial frame format: `distance,motion_int`.

## Raspberry Pi 5 Domain Responsibilities

- Acquire and parse serial telemetry from ESP32.
- Execute FFT-based Doppler analysis for relative speed estimation.
- Fuse speed/motion context with ToF distance.
- Compute Time-To-Collision (TTC).
- Run Random Forest classifier to determine risk class.
- Convert risk class into haptic warning behavior.

## Dataflow Summary

1. Sensor data acquisition (ESP32).
2. Pre-filtered telemetry serialization.
3. Ingestion and feature generation (Raspberry Pi 5).
4. TTC + classification.
5. Actuation command generation for vibration alert path.

## Safety-Oriented Design Notes

- Preprocessing at edge node reduces transport of noisy raw signals.
- Risk computation uses both distance and motion-derived features.
- Haptic warning enables non-visual, non-audio feedback suitable for high-attention driving contexts.
