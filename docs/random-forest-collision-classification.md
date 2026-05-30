# Random Forest Collision Classification Documentation

## Implemented Component Role

Random Forest classification is implemented in the project logic to convert fused features into collision risk levels.

## Classification Objective

Predict one of the operational risk states:

- Safe
- Warning
- High Risk

## Feature Inputs

- Distance measurement from ToF sensor.
- Radar-derived speed/motion context.
- Time-To-Collision (TTC) value.

## Model Workflow

1. Receive feature vector from fusion and TTC stages.
2. Evaluate across multiple decision trees.
3. Aggregate per-tree outputs through majority voting.
4. Emit final risk class for alert control.

## Why Random Forest for This Use Case

- Handles mixed, noisy real-world features effectively.
- Reduces overfitting risk compared to a single decision tree.
- Supports fast inference suitable for real-time warning pipelines.

## Output Utilization

The predicted class is directly mapped to vibration behavior through motor driver control, enabling practical haptic collision alerts.
