# Architecture Diagram

This project architecture combines analog radar sensing, embedded edge acquisition, and Raspberry Pi 5 collision intelligence.

## System-Level Diagram

![System Architecture](../assets/diagrams/system-architecture.svg)

## Processing Workflow Diagram

![Processing Pipeline](../assets/diagrams/processing-pipeline.svg)

## Design Interpretation

- The HB100 radar path is analog-first, so LM358 conditioning is used before ADC conversion on the ESP32.
- The ToF path provides direct distance context that complements radar motion data.
- The ESP32 is intentionally kept as a deterministic acquisition and preprocessing node.
- Raspberry Pi 5 hosts the heavier logic: FFT-based speed estimation, TTC, Random Forest classification, and risk-to-alert mapping.
- USB serial is used as the bridge between edge sensing and high-level decision logic.
