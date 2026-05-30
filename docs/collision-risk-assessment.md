# Collision Risk Assessment Documentation

## Assessment Goal

Estimate whether current driving context is:

- Safe
- Warning
- High Risk

## Inputs to Risk Logic

- Distance from ToF sensing.
- Relative speed and/or radar-derived motion behavior.
- Time-To-Collision (TTC) derived from distance and relative speed.

## Risk Pipeline

1. Ingest fused features from sensor fusion stage.
2. Compute TTC using current distance and relative speed.
3. Apply Random Forest model for class-level collision risk prediction.
4. Map predicted class to warning behavior.

## Alert Mapping

- Safe: monitoring only.
- Warning: moderate haptic signal.
- High Risk: strong/immediate haptic warning.

## Safety Interpretation

This project treats risk assessment as a layered decision process:

- Deterministic physics indicator (TTC).
- Data-driven classifier (Random Forest).
- Human-facing actuator output (vibration).

This structure balances explainability and adaptable classification behavior.
