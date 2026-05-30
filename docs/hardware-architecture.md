# Hardware Architecture Documentation

## Hardware Stack

- HB100 Doppler Radar module for motion and Doppler signal generation.
- LM358 signal conditioning stage for amplification and analog signal preparation.
- ESP32 as ADC and preprocessing node.
- ToF distance sensor (project materials reference VL53L0X and TFLC02-class ToF usage).
- Raspberry Pi 5 as the central processing and decision unit.
- Motor driver and vibration motor for haptic warning output.

## Signal Chain

1. HB100 emits and receives microwave reflections from moving targets.
2. LM358 conditions the low-level radar return signal.
3. ESP32 samples conditioned radar signal through ADC and reads ToF distance over I2C.
4. ESP32 streams structured records over USB serial to Raspberry Pi 5.
5. Raspberry Pi computes risk and drives vibration alert logic.

## Key Engineering Decisions

- Radar is processed through an analog conditioning stage before digital analysis to improve signal usability.
- Distance sensing is separated from radar motion sensing to improve observability under varied motion conditions.
- Computation is partitioned between ESP32 (real-time acquisition/filtering) and Raspberry Pi 5 (signal processing + ML inference).
- Haptic actuation is isolated through a motor driver because GPIO pins cannot safely source motor current directly.

## Interfaces

- HB100 -> LM358: analog radar IF signal.
- LM358 -> ESP32 GPIO34: ADC input.
- VL53L0X/ToF -> ESP32: I2C interface.
- ESP32 -> Raspberry Pi 5: USB serial (`distance,motion_int`).
- Raspberry Pi 5 -> motor driver -> vibration motor: control/PWM path.
